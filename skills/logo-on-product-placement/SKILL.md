---
name: logo-on-product-placement
description: >-
  Use when a real logo must be placed on a container, bottle, tin, label or
  surface in a photo-style image, so it reads as printed product rather than a
  pasted sticker.
---
# Logo on product placement

Goal: a real logo, from the brand's own files and never redrawn, that looks printed on the product. Tool: `tools/logo_on_product/logo_on_product.py` (in this repo). Full how-to: `tools/logo_on_product/HOWTO.md`. 

## Before starting
1. Confirm the owner actually asked for logos on the product, and check any standing brand rule that forbids it. Quote their words and the time, name the method, and state the cost ($0 for the code path).
2. Use only the real logo file. Record its path and sha12. Look for a true vector (SVG, AI or PDF). Many website "SVGs" just wrap a small PNG. With no vector, keep the on-image logo at or below its native width, and never enlarge it.
3. Never use an AI image edit or inpainting for the logo itself. AI tools re-letter or rearrange marks and shift the whole scene. AI may only make the blank background plate.

## Measure the product (on a clean, logo-free plate)
4. Work on a 2x to 3x grid crop. For each container, measure:
   - its left and right edges row by row, its centre line and its radius
   - any objects in front that should hide part of the logo
   - for lids and rims, an ellipse fitted from 5 or more rim points
   - the camera height, read from how open the rim and seam ellipses are
5. Pick the surface model: a cylinder (bottles, tubes), the fitted ellipse or homography (lids, tilted discs) or a four-corner fit (flat panels).

## Choose a print method that suits the material
6.
   - Ink on opaque plastic or tin (screen or pad print): the ink takes the photo's shading and grain, and the highlights go back on top.
   - White or colored ink on glass: about 90% opacity, lit by a light-direction model, with the glass highlights passing over the ink.
   - Paper label: a matte band with paper grain and a slight edge lip. It can look like a sticker on plain plastic, so check it hard.
   - Deboss or emboss: relief built from the logo's own shape. It only reads at large sizes.
7. Size it like a real product: about 50 to 65% of the visible face width, centred on the front of the container (the centre line, not the edge). On steep lids, consider using the mark alone, but that's the owner's brand call, so ask.

## Build
8. Write a config and run the tool to a NEW filename. Never overwrite.
9. Warp once from the native logo with 4x supersampling. Fade the ink and darken it slightly near the cylinder edges. Hide it behind anything in front. Match the photo's softness: a blur sigma of about 0.4 to 0.45 at 1200 px. Higher smears the logo.
10. Pull the ink saturation and contrast toward the scene's light. Pure flat brand colors read as stickers.

## QA
11. Unwarp each placement and compare it with the master logo. It needs:
    - a correlation of at least 0.75
    - a clear gap over the mirror-image version
    - at least 0.5 overlap
    - no enlarging
    Then eye-check the unwarped crops.
12. Make before and after crops at 2x against the clean plate and any earlier attempt. Judge them honestly at feed size and at 2x: would this pass as a real product photo?
13. Run the project's QA gate on the full frame. A logo misread by text recognition (for example a mark read as "$") is not a pass. Re-run on a copy with only that real logo masked, and report both runs.
14. If it still isn't believable, say so plainly and recommend real product photos or a 3D render with the label mapped onto the bottle, instead of shipping it.
15. Log the job and hand it off marked as not approved. Nothing posts without the owner's yes.

## Common failures
- The logo sits on the bottle's edge instead of its front.
- A fixed bend angle instead of one measured from the real container.
- The logo laid flat on a tilted lid.
- Ink that doesn't react to the light.
- A logo that's too sharp or too saturated for a soft render.
- A bare website lockup with no print logic behind it.
- A QA score that can't actually fail.
