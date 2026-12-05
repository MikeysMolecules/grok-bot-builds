---
name: print-ready-upscale
description: >-
  Use when turning an IDU (Intergalactic Design Unlimited) shirt or merch design
  into a print-ready file (for example 4500x5400 px at 300 dpi, transparent PNG)
  without losing quality.
---
# Print-ready upscale
The idea is borrowed from the Mural bot by @SuddenlyJon (https://grokbotshelf.com/bot/mural), which makes images that hold up when you zoom in and checks files for print. This is our own CPU-only version for IDU shirt prints.

## Rules
- Don't spend money without the owner's OK first (follow spend-guard). That covers any paid generation or re-render, and the owner gets the estimate first. Install nothing without approval.
- Never AI-upscale text, logos or wordmarks. Composite them from the real source files at final size.
- Version every file (`<design>_print_vN.png`) and never overwrite. Nothing goes to the store or printer without the owner's yes.
- Printer specs are assumptions until checked against the print provider's spec page. Record what was checked and when.

## Steps
1. **Spec.** Confirm the target for the product. The default assumption for a DTG tee is 4500x5400 px (15x18 in) at 300 dpi, transparent PNG, sRGB. Check the provider's current spec before relying on it.
2. **Pick the best source,** in this order: a vector master (render it straight to target size), then the largest raster, then an earlier upscale, then a re-render with a locked prompt and reference (a style lock, which needs the owner's OK if it costs money). Log which source was used.
3. **Upscale** with whatever CPU upscaler is already on the box (for example an existing Real-ESRGAN script), in overlapping tiles so large files don't run out of memory. Then resize to the exact target with a high-quality filter. Composite the real text and logos last.
4. **Finish.** Keep transparent edges clean with no halo or haze, convert to sRGB, set the DPI metadata to exactly the target, and save versioned.
5. **QA** (script plus visual check): exact dimensions and DPI, colour profile, alpha edge haze and stray semi-transparent pixels, sharpness and ringing or halos, halftone and moire, and lines thinner than the printer minimum. Make a contact sheet on light and dark shirt colours, plus three crops at 100% zoom.
6. **Report** the paths, source used, spec assumptions, QA results and anything unverified. Wait for the owner's yes before any upload.

## Limits
Without a GPU, aim for print sizes rather than 8K to 16K output. Treat CPU time estimates as guesses until measured on a real file.

Credit: concept inspired by @SuddenlyJon's Mural bot. #GrokBotRemix
