# Logo on product: how-to

Place a real logo master on a product photo so it looks printed on the surface, using code only. Cost: $0. Tool: `logo_on_product.py`.

Standing rule: no logos on containers in delivered art unless the owner asks for them.

## Why this exists
A first attempt at code placed logos looked pasted on. The failure modes were: the print was off the product's axis, the warp used a fixed arc instead of the measured radius, the lid ignored its own perspective, the blend had no real lighting response, the edges were crisper and more saturated than the base photo, there was no print method logic, and the QA check measured the wrong thing (an unwarp correlation near zero still passed). The tool below fixes each one, and the QA list has hard thresholds.

Source limit: many website "vector" logos are a small PNG in an SVG wrapper. Keep the on image logo at or below its native width.

## Method (what pros do, in code)
Pros use a Photoshop smart object with a Cylinder warp and a displacement map, then layer the shading on top with Multiply/Overlay and Blend-If. Some use a Blender UV-mapped label instead. This tool does the same thing:
1. **Measure the product.** Don't guess.
   - Cylinder: find the left and right silhouette edges per row with a Sobel row profile, then axis = mid and r = half-width.
   - Occluders: trace the edges of anything in front of the bottle.
   - Lid or flat round face: click 10-15 rim points on a 3x grid crop, then run `cv2.fitEllipse` to get the centre, semi-axes and major-axis angle.
   - Camera elevation: the ellipse rise b on a band edge is about `(minor/major) * r`. Estimate it from the cap seam and the base curve (typical b/r values run from about 0.06 to 0.22 depending on height).
2. **Fit the surface.**
   - `cylinder`: axis, radius (taper is allowed), front-y of the band, and rise b.
   - `disk`: from the fitted ellipse. `phi_deg` rotates the art within the lid plane. At phi=-45 on a lid like the test one, both axes squash to 0.75, which keeps the lockup the most legible.
   - `plane`: 4-point homography for flat panels.
3. **Build the label texture.** Paste the logo at its native resolution, with optional label panel shapes. Warp once with 4x supersampling, then area-downsample. The colour is premultiplied so the edges don't get dark fringes.
4. **Print model (`mode`).**
   - `ink` (screen or pad print on opaque plastic or a printed tin): `out = (base - spec) * ink / surface_albedo + spec*gloss`. Wrap darkening, light colour and grain all come from the photo itself.
   - `ink_glass` (white screen print on tinted glass): `ink * light_rgb * (ambient + diffuse*cos(theta - light_theta))`, at about 90% opacity. The glass highlights are re-applied on top, plus grain.
   - `paper`: a matte paper band lit by the base shading, with the sheen removed, paper grain and a thickness lip. The ink is multiplied onto the paper.
   - `deboss` / `deboss_ink`: a height map from the logo alpha, then directional relief and AO, with the metal highlights kept.
5. **Final touches.** Edge falloff near the silhouette (`edge_falloff_cos`), occlusion polygons, and optional luminance displacement (`displace_px`, keep it at or below 0.3).
6. **Match softness.** Blur only the delta (result minus base). Measure the plate's 10-90% edge width first. A sigma of 0.4 to 0.45 matched in tests, and 0.7 looked smeared.
7. **QA.** Unwarp the logo-only delta back to logo space and compare it with the master. The report gives correlation, IoU, mirror correlation and native-px-per-image-px.

Run: `python3 logo_on_product.py --base plate.png --config cfg.json --out new_name.png --qa-json qa.json --qa-dir qa/`

## Checklist
- [ ] The owner asked for logos on containers, in his own words, for this piece. Record the quote and time.
- [ ] Use only logo files from the brand's real assets. Check the sha12 right before use and record the path.
- [ ] Look for a true vector first (an SVG with `<path>` and no embedded `<image>`). If there isn't one, keep the on-image width at or below the native width.
- [ ] Measure the silhouette, axis, radius, occluders and ellipse on a grid crop. No eyeballing.
- [ ] Centre the print on the axis (theta=0) unless it's a deliberate wrap.
- [ ] Choose the print method to suit the material: ink on plastic, white ink on amber, paper band, printed or debossed tin.
- [ ] Size it like a real product: about 50-65% of the face width, at a believable height on the body.
- [ ] Match the plate's softness, and don't over-blur.
- [ ] Never overwrite. Every output gets a new name.

## Pitfalls
- Off-axis placement and "decal" colour that ignores shading are the two biggest tells.
- On a steep lid, the full lockup gets heavily foreshortened, and text slants with phi. That's physically correct but can look odd. Try phi -15 to -45, or ask whether the mark alone is acceptable, which is a brand call for the owner.
- Deboss becomes illegible when the lettering is under about 6 px tall . Only use it when the logo is large on the image.
- A paper band on a cream bottle reads as a sticker unless its colour, lip and matte finish are right. Direct screen print looked cleaner in tests.
- An AI edit (an image generation tool with the logo as a reference, tested at $0) re-rendered the whole scene: 10% of pixels moved by more than 20 levels. It also rearranged the logo lockup into a stacked layout, which counts as a redraw. Don't use it for the logo. At most, use it to make a blank plate, then apply the logo in code.
- Don't let the QA check pass with a correlation near 0. That's what happened before.

## QA list (all must pass)
1. The logo sha12 matches the master. The report records the path.
2. The tool QA passes for each placement:
   - Unwarp correlation is at least 0.75 for ink, paper or glass, and at least 0.3 for deboss.
   - Correlation minus mirror correlation is at least 0.2.
   - IoU is at least 0.5.
   - `upsampled` is false.
   Also look at the `qa_unwarp_*.png` images by eye: every glyph present, no cropping, no warping beyond the curve fit.
3. Eye check at 2x zoom and at feed size. The print should be centred, follow the curve, take the shading (darker on the shaded side), have highlights passing over it, sit under any occluder, and match the softness of the plate.
4. Run a before and after comparison against the clean plate and the previous attempt.
5. Run `tools/qa_gate/qa_gate.py` on the full frame.
6. Spend is $0, nothing posts, and the result goes to the project manager bot and the owner marked as not approved.
