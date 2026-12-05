#!/usr/bin/env python3
"""logo_on_product.py - place a REAL logo master onto a product surface in a photo.

Built from the owner request: "Learn how to do logo placement".

Rules baked in:
  * The logo file is never redrawn or regenerated. It is pasted at native size into a
    label texture, then remapped once with supersampling. sha12 is recorded.
  * Never overwrites an existing output file.

Pipeline per placement (all in linear light):
  1. Surface fit  -> per-pixel label coordinates
        cylinder : axis x, radius, front-y of band, ellipse rise b (camera elevation), taper
        plane    : 4-point homography, or 'disk' built from a fitted ellipse (lids)
  2. Label texture -> optional panel (paper / printed band) + logo at NATIVE resolution
  3. Supersampled remap (S x), area-downsample -> anti-aliased warp
  4. Print model:
        ink        multiplicative albedo swap: out = base * ink / surface_albedo (keeps
                   shading, grain, wrap darkening), gloss re-adds base highlights on top
        ink_glass  opaque ink on tinted glass: ink * lighting model (cos falloff toward
                   the shaded side), partial opacity, glass highlights re-applied on top
        paper      opaque paper panel lit by base shading, paper grain, edge lip, ink
                   multiplied onto paper, specular removed (paper is matte)
        deboss     height map from logo alpha -> directional relief shading + AO, metal
                   highlights preserved; deboss_ink = relief + ink
  5. Optional luminance displacement, edge falloff near the silhouette, occlusion polygons
  6. Match softness: blur the DELTA (result - base) by the scene's blur sigma, add grain
  7. QA: unwarp the logo-only delta back to logo space and correlate with the master
        (IoU + Pearson). Also reports resolution headroom (native px per on-image px).

Usage:
  python3 logo_on_product.py --base base.png --config placements.json --out out.png \
      [--qa-json qa.json] [--qa-dir dir]
  python3 logo_on_product.py --find-vector /path/to/search [--name brand]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw


# ---------------------------------------------------------------- utils
def sha12(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:12]


def srgb_to_lin(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def lum(x):
    return 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]


def gblur(x, s):
    if s <= 0:
        return x
    return cv2.GaussianBlur(x, (0, 0), s)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- vector sourcing
def find_vector(root: str, name: str = "") -> list[dict]:
    """Find SVG/PDF/AI/EPS logo candidates. Flags SVGs that only wrap a raster."""
    out = []
    pat = re.compile(name, re.I) if name else None
    for p in Path(root).rglob("*"):
        if p.suffix.lower() not in {".svg", ".pdf", ".ai", ".eps"}:
            continue
        if pat and not pat.search(str(p)):
            continue
        info = {"path": str(p), "type": p.suffix.lower()}
        if p.suffix.lower() == ".svg":
            t = p.read_text(errors="ignore")
            info["paths"] = len(re.findall(r"<path", t))
            info["embedded_raster"] = bool(re.search(r"<image[^>]+data:image", t))
            info["true_vector"] = info["paths"] > 0 and not info["embedded_raster"]
        out.append(info)
    return out


# ---------------------------------------------------------------- surfaces
class Cylinder:
    """Vertical-ish cylinder. y_top/y_bot are the label band edges at the FRONT (theta=0).
    b_top/b_bot = how many px the band edge rises at the silhouette vs the front
    (camera above the label -> positive). r/cx may taper between top and bottom."""

    def __init__(self, cx_top, cx_bot, r_top, r_bot, y_top, y_bot, b_top, b_bot, theta0=0.0):
        self.__dict__.update(locals())
        del self.__dict__["self"]
        self.r_mean = 0.5 * (r_top + r_bot)

    def _lerp(self, a, b, v):
        return a + (b - a) * v

    def inverse(self, X, Y):
        """image px -> (lx, ly) label px measured from label centre-top, theta, valid."""
        v = (Y - self.y_top) / (self.y_bot - self.y_top)
        for _ in range(4):
            vc = np.clip(v, -0.5, 1.5)
            cx = self._lerp(self.cx_top, self.cx_bot, vc)
            r = self._lerp(self.r_top, self.r_bot, vc)
            s = (X - cx) / r
            valid = np.abs(s) < 0.999
            th = np.arcsin(np.clip(s, -0.999, 0.999))
            b = self._lerp(self.b_top, self.b_bot, vc)
            yf = Y + b * (1 - np.cos(th))
            v = (yf - self.y_top) / (self.y_bot - self.y_top)
        lx = self.r_mean * (th - self.theta0)
        ly = v * (self.y_bot - self.y_top)
        return lx, ly, th, valid

    def forward(self, lx, ly):
        v = ly / (self.y_bot - self.y_top)
        th = lx / self.r_mean + self.theta0
        cx = self._lerp(self.cx_top, self.cx_bot, v)
        r = self._lerp(self.r_top, self.r_bot, v)
        b = self._lerp(self.b_top, self.b_bot, v)
        x = cx + r * np.sin(th)
        y = self.y_top + v * (self.y_bot - self.y_top) - b * (1 - np.cos(th))
        return x, y, np.abs(th) < math.pi / 2


class Plane:
    """Homography from label px (centred: lx in [-W/2,W/2], ly in [0,H]) to image."""

    def __init__(self, quad, W, H):
        src = np.float32([[-W / 2, 0], [W / 2, 0], [W / 2, H], [-W / 2, H]])
        self.H = cv2.getPerspectiveTransform(src, np.float32(quad))
        self.Hi = np.linalg.inv(self.H)

    @staticmethod
    def from_disk(center, semi_major, semi_minor, major_angle_deg, label_w, label_h,
                  phi_deg=0.0, offset=(0.0, 0.0)):
        """Lid / round flat face from a fitted ellipse. Label px are measured along the
        major axis (unforeshortened). phi rotates the art inside the lid plane."""
        a = math.radians(major_angle_deg)
        Rm = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        S = np.diag([1.0, semi_minor / semi_major])
        p = math.radians(phi_deg)
        Rp = np.array([[math.cos(p), -math.sin(p)], [math.sin(p), math.cos(p)]])
        M = Rm @ S @ Rp
        c = np.array(center, float)
        ox, oy = offset
        corners = [(-label_w / 2 + ox, -label_h / 2 + oy), (label_w / 2 + ox, -label_h / 2 + oy),
                   (label_w / 2 + ox, label_h / 2 + oy), (-label_w / 2 + ox, label_h / 2 + oy)]
        quad = [tuple(c + M @ np.array(q)) for q in corners]
        return Plane(quad, label_w, label_h)

    def inverse(self, X, Y):
        pts = np.stack([X, Y, np.ones_like(X)], -1) @ self.Hi.T
        lx, ly = pts[..., 0] / pts[..., 2], pts[..., 1] / pts[..., 2]
        return lx, ly, np.zeros_like(X), np.ones_like(X, bool)

    def forward(self, lx, ly):
        pts = np.stack([lx, ly, np.ones_like(lx)], -1) @ self.H.T
        return pts[..., 0] / pts[..., 2], pts[..., 1] / pts[..., 2], np.ones_like(lx, bool)


def make_surface(cfg):
    t = cfg["type"]
    if t == "cylinder":
        return Cylinder(cfg["cx_top"], cfg.get("cx_bot", cfg["cx_top"]), cfg["r_top"],
                        cfg.get("r_bot", cfg["r_top"]), cfg["y_top"], cfg["y_bot"],
                        cfg.get("b_top", 0.0), cfg.get("b_bot", cfg.get("b_top", 0.0)),
                        math.radians(cfg.get("theta0_deg", 0.0)))
    if t == "plane":
        return Plane(cfg["quad"], cfg["label_w"], cfg["label_h"])
    if t == "disk":
        return Plane.from_disk(cfg["center"], cfg["semi_major"], cfg["semi_minor"],
                               cfg["major_angle_deg"], cfg["label_w"], cfg["label_h"],
                               cfg.get("phi_deg", 0.0), tuple(cfg.get("offset", (0, 0))))
    raise ValueError(t)


# ---------------------------------------------------------------- label texture
def build_texture(logo_rgba, label_w, label_h, logo_w, logo_cxy, panel):
    """Return texture arrays at scale k (texels per label px) with logo at NATIVE size."""
    lh, lw = logo_rgba.shape[:2]
    k = lw / float(logo_w)  # texels per label px
    TW, TH = int(math.ceil(label_w * k)), int(math.ceil(label_h * k))
    logo_a = np.zeros((TH, TW), np.float32)
    logo_c = np.zeros((TH, TW, 3), np.float32)
    x0 = int(round((logo_cxy[0] + label_w / 2) * k - lw / 2))
    y0 = int(round(logo_cxy[1] * k - lh / 2))
    xs0, ys0 = max(0, -x0), max(0, -y0)
    xs1, ys1 = min(lw, TW - x0), min(lh, TH - y0)
    logo_a[y0 + ys0:y0 + ys1, x0 + xs0:x0 + xs1] = logo_rgba[ys0:ys1, xs0:xs1, 3] / 255.0
    # premultiplied colour, so resampling never drags in dark fringes
    logo_c[y0 + ys0:y0 + ys1, x0 + xs0:x0 + xs1] = (logo_rgba[ys0:ys1, xs0:xs1, :3] / 255.0) * (
        logo_rgba[ys0:ys1, xs0:xs1, 3:4] / 255.0)
    panel_a = np.zeros((TH, TW), np.float32)
    if panel:
        pim = Image.new("L", (TW * 2, TH * 2), 0)
        rad = int(panel.get("corner_px", 0) * k * 2)
        inset = panel.get("inset_px", 0) * k * 2
        ImageDraw.Draw(pim).rounded_rectangle([inset, inset, TW * 2 - 1 - inset, TH * 2 - 1 - inset],
                                              radius=rad, fill=255)
        panel_a = np.asarray(pim.resize((TW, TH), Image.LANCZOS), np.float32) / 255.0
    return k, logo_a, logo_c, panel_a


# ---------------------------------------------------------------- render one placement
def render(base_lin, logo_rgba, pc, return_layers=False):
    H, W = base_lin.shape[:2]
    surf = make_surface(pc["surface"])
    x0, y0, x1, y1 = pc["bbox"]
    S = int(pc.get("supersample", 4))
    label_w, label_h = pc["label_w"], pc["label_h"]
    k, la, lc, pa = build_texture(logo_rgba, label_w, label_h, pc["logo_w"],
                                  pc.get("logo_center", (0.0, label_h / 2)), pc.get("panel"))
    # prefilter texture if a supersample texel step > 1
    on_px = pc["logo_w"] / logo_rgba.shape[1]
    step = k / S
    if step > 1:
        sig = 0.5 * step
        la, pa = gblur(la, sig), gblur(pa, sig)
        lc = gblur(lc, sig)
    ys = (np.arange((y1 - y0) * S) + 0.5) / S + y0
    xs = (np.arange((x1 - x0) * S) + 0.5) / S + x0
    X, Y = np.meshgrid(xs, ys)
    lx, ly, th, valid = surf.inverse(X, Y)
    # optional displacement from luminance (fine surface wobble)
    disp = pc.get("displace_px", 0.0)
    if disp:
        Lb = lum(base_lin[y0:y1, x0:x1])
        Lb = cv2.resize(gblur(Lb.astype(np.float32), 1.5), (X.shape[1], X.shape[0]))
        d = (Lb - Lb.mean()) / (Lb.std() + 1e-6)
        ly = ly + disp * d
    mx = ((lx + label_w / 2) * k).astype(np.float32)
    my = (ly * k).astype(np.float32)

    def samp(t, border=0):
        return cv2.remap(t, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=border)

    A_logo = samp(la) * valid
    C_logo = samp(lc)
    A_pan = samp(pa) * valid
    # facing falloff near silhouette (ink and labels fade/compress at grazing angles)
    cos_t = np.cos(th)
    fall = smoothstep(0.0, pc.get("edge_falloff_cos", 0.25), cos_t)
    A_logo *= fall
    A_pan *= fall
    # occlusion polygons (objects in front)
    occ = pc.get("occluders", [])
    if occ:
        m = Image.new("L", (X.shape[1], X.shape[0]), 255)
        dr = ImageDraw.Draw(m)
        for poly in occ:
            dr.polygon([((px - x0) * S, (py - y0) * S) for px, py in poly], fill=0)
        mm = np.asarray(m, np.float32) / 255.0
        A_logo *= mm
        A_pan *= mm

    def down(a):
        return cv2.resize(a, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)

    A_raw = down(samp(la) * valid)
    A_logo, A_pan, cos_d, th_d = down(A_logo), down(A_pan), down(cos_t.astype(np.float32)), down(th.astype(np.float32))
    C_logo = down(C_logo) / np.maximum(A_raw, 1e-4)[..., None]
    C_logo = np.clip(C_logo, 0, 1)
    # height map (pre-downsample derivative at 1x is fine)
    B = base_lin[y0:y1, x0:x1].astype(np.float32)
    Bs = gblur(B, 1.0)
    low = gblur(B, pc.get("shade_sigma", 2.0))
    region = (A_logo + A_pan) > 0.02
    mask_d = cv2.dilate(region.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    albedo = np.percentile(low[mask_d], pc.get("albedo_pct", 92), axis=0) if mask_d.any() else np.ones(3)
    albedo = np.maximum(albedo, 1e-4)
    if "surface_albedo" in pc:
        albedo = srgb_to_lin(np.array(pc["surface_albedo"], np.float32) / 255.0)
    spec = np.clip(lum(Bs) - lum(gblur(B, pc.get("spec_sigma", 6.0))) - pc.get("spec_thresh", 0.01), 0, None)[..., None]
    grain = B - Bs
    ink = srgb_to_lin(np.array(pc["ink_rgb"], np.float32) / 255.0) if "ink_rgb" in pc else srgb_to_lin(C_logo)
    mode = pc.get("mode", "ink")
    op = pc.get("opacity", 1.0)
    shade = low / albedo  # per channel illumination incl. light colour
    out = B.copy()
    out_nologo = B.copy()
    if mode == "paper":
        pr = srgb_to_lin(np.array(pc["panel"].get("rgb", (242, 238, 228)), np.float32) / 255.0)
        rng = np.random.default_rng(7)
        pg = gblur(rng.normal(0, 1, A_pan.shape).astype(np.float32), 0.6)[..., None] * pc["panel"].get("paper_grain", 0.012)
        Bd = B - spec * 0.9  # paper is matte: strip the plastic sheen
        paper = np.clip(Bd / albedo * pr + pg, 0, 1)
        # lip: bottom edge shadow, top edge catch light (label thickness)
        ap = A_pan
        gy = np.gradient(gblur(ap, 0.6), axis=0)
        lip = pc["panel"].get("lip", 0.25)
        paper = paper * (1 + lip * np.clip(gy, None, 0)[..., None] * 1.0) + lip * 0.3 * np.clip(gy, 0, None)[..., None] * shade
        lay = B * (1 - ap[..., None]) + paper * ap[..., None]
        out_nologo = lay.copy()
        a = (A_logo * op)[..., None]
        printed = paper * (ink / pr)
        out = lay * (1 - a) + printed * a
        out = out * 1.0  # matte: no spec re-add
    elif mode in ("ink", "deboss", "deboss_ink"):
        gloss = pc.get("gloss", 0.6)
        if mode in ("deboss", "deboss_ink"):
            h = gblur(A_logo, pc.get("relief_sigma", 0.6))
            gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8
            gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
            lxv, lyv = pc.get("light_dir", (-0.9, -0.4))
            depth = -1.0 if pc.get("relief", "deboss") == "deboss" else 1.0
            rel = depth * (-(lxv * gx + lyv * gy)) * pc.get("relief_strength", 3.0)
            ao = 1 - pc.get("ao", 0.06) * h
            out = B * np.clip(1 + rel, 0.4, 1.8)[..., None] * ao[..., None]
            out_nologo = B.copy()
            if mode == "deboss_ink":
                a = (A_logo * op)[..., None]
                out = out * (1 - a) + (out * ink / albedo) * a + spec * gloss * a
        else:
            a = (A_logo * op)[..., None]
            printed = (B - spec) * ink / albedo + spec * gloss
            out = B * (1 - a) + printed * a
    elif mode == "ink_glass":
        Ld = pc.get("light_theta_deg", -50.0)
        amb, dif = pc.get("ambient", 0.35), pc.get("diffuse", 0.65)
        illum = amb + dif * np.clip(np.cos(th_d - math.radians(Ld)), 0, None)
        light = srgb_to_lin(np.array(pc.get("light_rgb", (238, 226, 206)), np.float32) / 255.0)
        inkc = ink * light * illum[..., None]
        a = (A_logo * op)[..., None]
        out = B * (1 - a) + inkc * a + spec * pc.get("gloss", 1.0) * a + grain * pc.get("grain", 1.0) * a
    else:
        raise ValueError(mode)
    # match scene softness: blur the delta only
    sig = pc.get("blur_sigma", 0.7)
    delta = gblur((out - B).astype(np.float32), sig)
    res = np.clip(B + delta, 0, 1)
    delta0 = gblur((out_nologo - B).astype(np.float32), sig)
    res0 = np.clip(B + delta0, 0, 1)
    full = base_lin.copy()
    full[y0:y1, x0:x1] = res
    info = {"bbox": [x0, y0, x1, y1], "mode": mode, "supersample": S,
            "logo_native_px": [int(logo_rgba.shape[1]), int(logo_rgba.shape[0])],
            "logo_on_image_w_px": pc["logo_w"],
            "native_px_per_image_px": round(1 / on_px, 2),
            "upsampled": bool(on_px > 1.0),
            "albedo_srgb": [int(v) for v in (lin_to_srgb(albedo) * 255)]}
    # ---- QA: unwarp logo-only delta to logo space and compare with master
    lw_on = pc["logo_w"]
    lh_on = lw_on * logo_rgba.shape[0] / logo_rgba.shape[1]
    gw, gh = int(round(lw_on * 2)), int(round(lh_on * 2))
    cx_, cy_ = pc.get("logo_center", (0.0, label_h / 2))
    gx_ = cx_ - lw_on / 2 + (np.arange(gw) + 0.5) / gw * lw_on
    gy_ = cy_ - lh_on / 2 + (np.arange(gh) + 0.5) / gh * lh_on
    GX, GY = np.meshgrid(gx_, gy_)
    fx, fy, fv = surf.forward(GX, GY)
    D = np.abs(lum(lin_to_srgb(res)) - lum(lin_to_srgb(res0))).astype(np.float32)
    Dun = cv2.remap(D, (fx - x0).astype(np.float32), (fy - y0).astype(np.float32), cv2.INTER_LINEAR)
    master = cv2.resize(cv2.resize(logo_rgba[..., 3].astype(np.float32) / 255, (int(round(lw_on)), int(round(lh_on))),
                                   interpolation=cv2.INTER_AREA), (gw, gh), interpolation=cv2.INTER_LINEAR)
    vis = fv.astype(bool)
    Dn = Dun / (np.percentile(Dun[vis], 99) + 1e-6) if vis.any() else Dun
    Dn = np.clip(Dn, 0, 1)
    if vis.sum() > 20 and Dn[vis].std() > 1e-6:
        corr = float(np.corrcoef(Dn[vis].ravel(), master[vis].ravel())[0, 1])
    else:
        corr = float("nan")
    iou_a, iou_b = Dn > 0.35, master > 0.5
    iou = float((iou_a & iou_b & vis).sum() / max(1, ((iou_a | iou_b) & vis).sum()))
    mf = master[:, ::-1]
    corr_m = float(np.corrcoef(Dn[vis].ravel(), mf[vis].ravel())[0, 1]) if vis.sum() > 20 else float("nan")
    info["qa"] = {"unwarp_corr": round(corr, 3), "unwarp_iou": round(iou, 3),
                  "mirror_corr": round(corr_m, 3),
                  "visible_frac": round(float(vis.mean()), 3)}
    layers = {"unwarp": Dn, "master": master} if return_layers else None
    return full, info, layers


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("--config")
    ap.add_argument("--out")
    ap.add_argument("--qa-json")
    ap.add_argument("--qa-dir")
    ap.add_argument("--find-vector")
    ap.add_argument("--name", default="")
    a = ap.parse_args()
    if a.find_vector:
        print(json.dumps(find_vector(a.find_vector, a.name), indent=2))
        return
    out = Path(a.out)
    if out.exists():
        sys.exit(f"refusing to overwrite {out}")
    cfg = json.loads(Path(a.config).read_text())
    base = np.asarray(Image.open(a.base).convert("RGB"), np.float32) / 255.0
    cur = srgb_to_lin(base)
    report = {"base": a.base, "base_sha12": sha12(a.base), "placements": []}
    for pc in cfg["placements"]:
        lp = pc["logo"]
        got = sha12(lp)
        if pc.get("logo_sha12") and got != pc["logo_sha12"]:
            sys.exit(f"logo sha mismatch {lp}: {got} != {pc['logo_sha12']}")
        logo = np.asarray(Image.open(lp).convert("RGBA"))
        cur, info, layers = render(cur, logo, pc, return_layers=bool(a.qa_dir))
        info.update({"name": pc.get("name"), "logo": lp, "logo_sha12": got})
        th = {"ink": 0.75, "paper": 0.75, "ink_glass": 0.75, "deboss": 0.3, "deboss_ink": 0.65}[info["mode"]]
        q = info["qa"]
        # pass = shape matches the master, clearly better than its mirror image, and no upsampling
        q["pass"] = bool(q["unwarp_corr"] >= th and q["unwarp_corr"] - q["mirror_corr"] >= 0.2
                         and q["unwarp_iou"] >= (0.5 if th > 0.5 else 0.25) and not info["upsampled"])
        info["qa"]["corr_threshold"] = th
        report["placements"].append(info)
        if a.qa_dir:
            qd = Path(a.qa_dir); qd.mkdir(parents=True, exist_ok=True)
            u = (np.concatenate([layers["master"], np.ones((4, layers["master"].shape[1])), layers["unwarp"]], 0) * 255)
            Image.fromarray(u.astype(np.uint8)).resize((u.shape[1] * 2, u.shape[0] * 2), Image.NEAREST).save(
                qd / f"qa_unwarp_{pc.get('name','p')}.png")
    img = Image.fromarray((lin_to_srgb(cur) * 255 + 0.5).astype(np.uint8))
    img.save(out)
    report["out"] = str(out)
    report["out_sha12"] = sha12(out)
    s = json.dumps(report, indent=2)
    if a.qa_json:
        Path(a.qa_json).write_text(s)
    print(s)


if __name__ == "__main__":
    main()
