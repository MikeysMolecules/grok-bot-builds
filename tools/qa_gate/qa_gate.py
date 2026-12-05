#!/usr/bin/env python3
"""qa_gate.py: local, $0 QA gate an art bot must pass before saying done.

Usage:
  python3 qa_gate.py --asset PATH [--asset PATH ...] \\
      --requirements FILE [--expected-text FILE] [--banned-text FILE] \\
      [--answers FILE] [--out DIR] [--motion-floor 0.8]

Exit 0 only when every automatic check passes and every requirement
has a yes with evidence (auto or via --answers). Exit 1 otherwise.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp", ".gif"}
VIDEO_EXT = {".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v"}
# gif is both; treat animated gif as video if it has more than one frame

# Default floor: a vector proof with a 10 pixel bob (mean MAD 0.299)
# fails; a CSS bounce (0.993) and a radar loop (1.185) pass.
DEFAULT_MOTION_FLOOR = 0.8


def die(msg: str, code: int = 2) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    raise SystemExit(code)


def read_lines(path: Path | None) -> list[str]:
    if path is None:
        return []
    text = path.read_text(encoding="utf-8")
    return [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]


def which_tesseract() -> str:
    exe = shutil.which("tesseract")
    if not exe:
        die("tesseract is not on PATH. Install the free package: apt-get install tesseract-ocr tesseract-ocr-eng")
    return exe


def rasterize(asset: Path, out_dir: Path) -> Path:
    """Return a PNG path for an image or the first page of a PDF."""
    suf = asset.suffix.lower()
    if suf == ".pdf":
        if not shutil.which("pdftoppm"):
            die("pdftoppm is required for PDFs (poppler-utils)")
        dest = out_dir / f"{asset.stem}_page1.png"
        subprocess.run(
            ["pdftoppm", "-png", "-singlefile", "-r", "150", str(asset), str(dest.with_suffix(""))],
            check=True,
            capture_output=True,
        )
        return dest
    if suf in IMAGE_EXT:
        im = Image.open(asset)
        # Still image, or first frame of a gif if we decide later
        if suf == ".gif":
            n = getattr(im, "n_frames", 1) or 1
            if n > 1:
                raise _TreatAsVideo()
        rgb = im.convert("RGB")
        dest = out_dir / f"{asset.stem}_still.png"
        rgb.save(dest)
        return dest
    die(f"Unsupported still format: {asset}")


class _TreatAsVideo(Exception):
    pass


def ocr_image(png: Path, tess: str) -> tuple[str, list[dict]]:
    """Return (plain text, word boxes from TSV)."""
    plain = subprocess.run(
        [tess, str(png), "stdout", "--psm", "6", "-l", "eng"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    tsv = subprocess.run(
        [tess, str(png), "stdout", "tsv", "--psm", "6", "-l", "eng"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    boxes = []
    lines = tsv.splitlines()
    if not lines:
        return plain, boxes
    headers = lines[0].split("\t")
    for row in lines[1:]:
        cols = row.split("\t")
        if len(cols) < len(headers):
            continue
        rec = dict(zip(headers, cols))
        try:
            conf = float(rec.get("conf", "-1"))
            left, top = int(rec["left"]), int(rec["top"])
            w, h = int(rec["width"]), int(rec["height"])
        except (ValueError, KeyError):
            continue
        text = rec.get("text", "").strip()
        if not text or conf < 40 or w < 2 or h < 2:
            continue
        boxes.append({"text": text, "conf": conf, "box": (left, top, left + w, top + h)})
    return plain, boxes


def token_present(haystack: str, needle: str) -> bool:
    """Case-insensitive search. Pure numbers use digit boundaries so 30 does not match 305."""
    n = needle.strip()
    if not n:
        return False
    if re.fullmatch(r"\d+", n):
        return re.search(rf"(?<!\d){re.escape(n)}(?!\d)", haystack) is not None
    return re.search(re.escape(n), haystack, flags=re.IGNORECASE) is not None


def write_crops(png: Path, boxes: list[dict], out_dir: Path, stem: str) -> list[Path]:
    im = Image.open(png).convert("RGB")
    w, h = im.size
    crop_dir = out_dir / "crops"
    crop_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []

    # Grid tiles at 2x for a visual pass
    cols, rows = (2, 3) if h >= w else (3, 2)
    tw, th = w // cols, h // rows
    for r in range(rows):
        for c in range(cols):
            box = (c * tw, r * th, w if c == cols - 1 else (c + 1) * tw, h if r == rows - 1 else (r + 1) * th)
            tile = im.crop(box)
            tile2 = tile.resize((tile.width * 2, tile.height * 2), Image.Resampling.LANCZOS)
            p = crop_dir / f"{stem}_grid_r{r}c{c}_2x.png"
            tile2.save(p)
            saved.append(p)

    # 200% crops of each OCR text box, padded
    for i, rec in enumerate(boxes):
        l, t, rgt, b = rec["box"]
        pad = 12
        box = (max(0, l - pad), max(0, t - pad), min(w, rgt + pad), min(h, b + pad))
        tile = im.crop(box)
        if tile.width < 4 or tile.height < 4:
            continue
        tile2 = tile.resize((tile.width * 2, tile.height * 2), Image.Resampling.LANCZOS)
        safe = re.sub(r"[^A-Za-z0-9]+", "_", rec["text"])[:24].strip("_") or "txt"
        p = crop_dir / f"{stem}_text_{i:03d}_{safe}_2x.png"
        tile2.save(p)
        saved.append(p)

    # Contact sheet of the grid tiles
    sheet = Image.new("RGB", (tw * 2 * cols, th * 2 * rows), (255, 255, 255))
    for r in range(rows):
        for c in range(cols):
            p = crop_dir / f"{stem}_grid_r{r}c{c}_2x.png"
            if p.exists():
                sheet.paste(Image.open(p), (c * tw * 2, r * th * 2))
    sheet_path = crop_dir / f"{stem}_grid_contact_2x.png"
    sheet.save(sheet_path)
    saved.append(sheet_path)
    return saved


def measure_motion(asset: Path) -> dict:
    import cv2
    import numpy as np

    cap = cv2.VideoCapture(str(asset))
    if not cap.isOpened():
        die(f"Could not open video: {asset}")
    prev = None
    mads = []
    n = 0
    first = mid = last = None
    frames_for_mid = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype("float32")
        if prev is not None:
            mads.append(float((abs(gray - prev)).mean()))
        if n == 0:
            first = frame
        last = frame
        frames_for_mid.append(frame)
        prev = gray
        n += 1
    cap.release()
    if n == 0:
        die(f"No frames in video: {asset}")
    mid = frames_for_mid[n // 2]
    if mads:
        mean_mad = sum(mads) / len(mads)
        min_mad = min(mads)
        max_mad = max(mads)
    else:
        mean_mad = min_mad = max_mad = 0.0
    return {
        "frames": n,
        "pairs": len(mads),
        "mean_mad": mean_mad,
        "min_mad": min_mad,
        "max_mad": max_mad,
        "first": first,
        "mid": mid,
        "last": last,
    }


def save_bgr(path: Path, frame) -> None:
    import cv2

    cv2.imwrite(str(path), frame)


def parse_answers(path: Path | None, requirements: list[str]) -> dict[str, tuple[str, str]]:
    """Map requirement text -> (yes|no, evidence)."""
    out: dict[str, tuple[str, str]] = {}
    if path is None:
        return out
    for ln in read_lines(path):
        # Formats: "N. yes | evidence" or "requirement text | yes | evidence"
        m = re.match(r"^(\d+)\.\s*(yes|no)\s*\|\s*(.*)$", ln, re.I)
        if m:
            idx = int(m.group(1)) - 1
            if 0 <= idx < len(requirements):
                out[requirements[idx]] = (m.group(2).lower(), m.group(3).strip())
            continue
        m = re.match(r"^(.*?)\s*\|\s*(yes|no)\s*\|\s*(.*)$", ln, re.I)
        if m:
            out[m.group(1).strip()] = (m.group(2).lower(), m.group(3).strip())
    return out


def auto_answer(req: str, ocr_text: str) -> tuple[str, str] | None:
    """Return (yes, evidence) if the requirement is a text claim we can verify."""
    if token_present(ocr_text, req):
        return "yes", f"OCR contains the requirement text: {req!r}"
    # A short numeric claim like "30 count" — require the number as a token.
    nums = re.findall(r"\d+", req)
    if nums and all(token_present(ocr_text, n) for n in nums) and re.search(r"\bcount\b|\bchews?\b|\blabeled\b", req, re.I):
        # Only auto-yes if every number appears AND no conflicting smaller count
        # is also present as "N or M". '20 or 30' should not satisfy '30 count'.
        if re.search(r"(?<!\d)20\s+or\s+30(?!\d)", ocr_text, re.I) and "20" not in nums:
            return "no", "OCR still says '20 or 30', which does not meet a 30-only count"
        return "yes", f"OCR contains number token(s) {nums} for requirement {req!r}"
    return None


def is_video(path: Path) -> bool:
    suf = path.suffix.lower()
    if suf in VIDEO_EXT:
        return True
    if suf == ".gif":
        im = Image.open(path)
        return (getattr(im, "n_frames", 1) or 1) > 1
    return False


def run(args: argparse.Namespace) -> int:
    tess = which_tesseract()
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "crops").mkdir(exist_ok=True)

    requirements = read_lines(Path(args.requirements))
    if not requirements:
        die("requirements file is empty")
    expected = read_lines(Path(args.expected_text) if args.expected_text else None)
    banned = read_lines(Path(args.banned_text) if args.banned_text else None)
    answers = parse_answers(Path(args.answers) if args.answers else None, requirements)
    motion_floor = float(args.motion_floor)

    failures: list[str] = []
    ocr_blobs: list[str] = []
    report: list[str] = []
    report.append("qa_gate.py report")
    report.append(f"out: {out_dir}")
    report.append("")

    assets = [Path(a).resolve() for a in args.asset]
    for a in assets:
        if not a.exists():
            die(f"asset not found: {a}")

        report.append(f"## asset: {a}")
        if is_video(a) or a.suffix.lower() in VIDEO_EXT:
            mot = measure_motion(a)
            report.append(
                f"motion: frames={mot['frames']} mean_mad={mot['mean_mad']:.3f} "
                f"min={mot['min_mad']:.3f} max={mot['max_mad']:.3f} floor={motion_floor}"
            )
            stem = a.stem
            if mot["first"] is not None:
                save_bgr(out_dir / "crops" / f"{stem}_frame_first.png", mot["first"])
                save_bgr(out_dir / "crops" / f"{stem}_frame_mid.png", mot["mid"])
                save_bgr(out_dir / "crops" / f"{stem}_frame_last.png", mot["last"])
            if mot["mean_mad"] < motion_floor:
                msg = (
                    f"FAIL motion: mean frame MAD {mot['mean_mad']:.3f} is below floor {motion_floor} "
                    f"(a 10-pixel bob scores about 0.30; real motion should clear {motion_floor})"
                )
                failures.append(msg)
                report.append(msg)
            else:
                report.append(f"PASS motion: mean MAD {mot['mean_mad']:.3f} >= {motion_floor}")
            # OCR the mid frame as well, in case there is title text
            mid_png = out_dir / "crops" / f"{stem}_frame_mid.png"
            if mid_png.exists():
                text, boxes = ocr_image(mid_png, tess)
                ocr_blobs.append(text)
                (out_dir / f"{stem}_ocr.txt").write_text(text, encoding="utf-8")
                write_crops(mid_png, boxes, out_dir, stem)
                report.append("OCR (mid frame):")
                report.append(text.strip() or "(empty)")
        else:
            try:
                png = rasterize(a, out_dir)
            except _TreatAsVideo:
                # animated gif fell through
                mot = measure_motion(a)
                report.append(
                    f"motion: frames={mot['frames']} mean_mad={mot['mean_mad']:.3f} floor={motion_floor}"
                )
                if mot["mean_mad"] < motion_floor:
                    msg = f"FAIL motion: mean frame MAD {mot['mean_mad']:.3f} is below floor {motion_floor}"
                    failures.append(msg)
                    report.append(msg)
                continue
            text, boxes = ocr_image(png, tess)
            ocr_blobs.append(text)
            (out_dir / f"{a.stem}_ocr.txt").write_text(text, encoding="utf-8")
            crops = write_crops(png, boxes, out_dir, a.stem)
            report.append(f"crops: {len(crops)} files in {out_dir / 'crops'}")
            report.append("OCR:")
            report.append(text.strip() or "(empty)")
        report.append("")

    haystack = "\n".join(ocr_blobs)

    report.append("## expected text")
    for s in expected:
        if token_present(haystack, s):
            report.append(f"PASS expected: {s!r}")
        else:
            msg = f"FAIL expected text not found: {s!r}"
            failures.append(msg)
            report.append(msg)
    if not expected:
        report.append("(none given)")

    report.append("")
    report.append("## banned text")
    for s in banned:
        if token_present(haystack, s):
            msg = f"FAIL banned text found: {s!r}"
            failures.append(msg)
            report.append(msg)
        else:
            report.append(f"PASS banned absent: {s!r}")
    if not banned:
        report.append("(none given)")

    report.append("")
    report.append("## requirements checklist")
    report.append("Each line must be yes, with evidence, before the work can be marked done.")
    unanswered = 0
    for i, req in enumerate(requirements, 1):
        ans = answers.get(req)
        auto = auto_answer(req, haystack)
        if ans:
            status, ev = ans
            source = "answers file"
        elif auto:
            status, ev = auto
            source = "auto"
        else:
            status, ev, source = "unchecked", "no evidence yet; inspect the crops and fill --answers", "none"
        line = f"{i}. {status.upper()} | {req} | {ev} [{source}]"
        report.append(line)
        if status == "no":
            failures.append(f"FAIL requirement {i}: {req} ({ev})")
        elif status == "unchecked":
            unanswered += 1
            failures.append(f"FAIL requirement {i} unanswered: {req}")

    report.append("")
    if failures:
        report.append("RESULT: FAIL")
        report.append("Do not say done or QA pass.")
        for f in failures:
            report.append(f" - {f}")
        code = 1
    else:
        report.append("RESULT: PASS")
        report.append("All automatic checks passed and every requirement has a yes with evidence.")
        code = 0

    report_text = "\n".join(report) + "\n"
    (out_dir / "report.txt").write_text(report_text, encoding="utf-8")
    sys.stdout.write(report_text)
    return code


def main() -> None:
    p = argparse.ArgumentParser(description="QA gate for Art Bot deliverables. $0, local only.")
    p.add_argument("--asset", action="append", required=True, help="Image, PDF, or video path. Repeatable.")
    p.add_argument("--requirements", required=True, help="One literal requirement per line, copied from the owner's words.")
    p.add_argument("--expected-text", help="Strings that must appear in OCR, one per line.")
    p.add_argument("--banned-text", help="Strings that must not appear in OCR, one per line.")
    p.add_argument("--answers", help="Optional answers: 'N. yes | evidence' or 'requirement | yes | evidence'.")
    p.add_argument("--out", default="qa_gate_out", help="Folder for crops, OCR text and report.txt.")
    p.add_argument("--motion-floor", type=float, default=DEFAULT_MOTION_FLOOR, help="Min mean frame MAD (0-255). Default 0.8.")
    args = p.parse_args()
    raise SystemExit(run(args))


if __name__ == "__main__":
    main()
