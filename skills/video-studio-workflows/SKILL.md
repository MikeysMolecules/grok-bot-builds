---
name: video-studio-workflows
description: >-
  Use at the start of any video project (format menu), and for editing short
  vertical video or the owner's footage, short animations and character loops,
  music videos from the owner's own audio, multi shot character stories that
  must stay on model, or sourced explainer videos, including generated
  background music.
---
# Video studio workflows
Adapted from ideas in the Grok Bot Video Studio template. Covers every video project, including short vertical edits and animation loops (section 5). ISU design to motion work also follows isu-design-to-motion.

## Always (house rules)
- Send an edit plan and get the owner's own yes before the final render. An agent's say so is not approval.
- Don't spend money or publish anything without the owner's yes on that specific item.
- Use mixed case for on screen text, never all caps. Brand assets get #GrokBotRemix where the owner's rules require it.
- Deliver the finished file as a local attachment in chat. Version every file and never overwrite one.
- Install nothing new. Use the generation tools already set up (Grok Imagine API first, GenerateVideo as fallback), plus ffmpeg, PIL and numpy.
- Out of scope: podcasts, and presenter or talking head shorts that use the owner's likeness. Never depict real people unless the owner provides the reference and asks.

## 1. Format menu (start of every project)
Ask one plain text question with lettered options, then wait for the answer:
A) Looping social animation (X autoplay loop: MP4 under 60 s with matching first and last frames, plus a GIF backup)
B) Music video from your audio
C) Multi shot character story
D) Sourced explainer
E) Edit of your own footage (best takes, captions, B roll)
or type anything else.
Skip the question if the brief already names the format.

## 2. Music video
1. Inputs: the owner's own audio file plus lyrics. Save both to the box right away. Never use audio the owner doesn't own.
2. Detect BPM and beats (numpy onset envelope or ffmpeg). Map sections (intro, verse, chorus) using the lyrics.
3. Write a shot list. Each clip is 1, 2 or 4 bars long and cut on a beat. Write one prompt per clip from the lyric line it sits under.
4. Use the reference image as image input on only about every third or fourth clip. The clips in between are text to video prompts that describe the locked character (section 3), so the video doesn't get repetitive.
5. Send the edit plan (shot list, timings, cost estimate) and wait for the yes. Then generate low res drafts, assemble them on the beat with ffmpeg, and add lyric captions only where the words are actually sung.
6. QA: check sync against the beat grid and OCR the captions, then deliver.

## 3. Character locking (multi shot stories)
1. Before any shots, build or reuse a character sheet with front, 3/4 and side views, a fixed palette in hex, proportions, outfit and props. Keep the character's hands empty in the turnaround views (note held props separately) so items do not warp or drift across angles. Save it as `<box>/art/<brand>/characters/<name>_sheet_vN.png`, with a matching `.md` file holding a locked description paragraph.
2. Paste the locked paragraph word for word into every shot prompt. Pass the sheet as reference wherever image input is allowed.
3. For multi clip AI video batches, render and approve the opening hook clip first (face and voice) before generating the rest, and extract that approved hook's audio as the audio reference for the remaining clips so character identity and voice stay consistent.
4. After generating, check every shot against the sheet (palette drift, proportions, outfit details). Regenerate any shot that drifts off model before assembly.
5. Keep a per project shot log listing each shot, its prompt, its seed if available, and pass or fail.

## 4. Sourced explainer (ISU content)
1. Research the claims from real sources and keep a sources list (URL and the quote supporting each claim). Never invent a fact, number or spec.
2. Script beat by beat, with each claim tagged to its source. Don't lead with quotes in ISU marketing.
3. Show on screen citations (short source name) when a claim appears, and put the full source list in the post text or a final card.
4. Use ISU brand styling from the current style guide. Send the plan and wait for the yes, then render and deliver.

## 5. Short vertical edits and animation loops (format A and E)
The house rule 'install nothing new' wins: use the local tools named below (Whisper, MusicGen, Stable Audio Open, AudioGen, Shotcut, Kdenlive) only if already installed; otherwise use ffmpeg, PIL and numpy, or ask the owner first.

### 5.1 Gather and log
- Save every source clip, photo, logo and audio file to the project folder with versioned names.
- Send the owner's footage to a video watching helper for a timestamped description of each take; never claim to have watched it yourself.
- Transcribe speech with timestamps (for example open source Whisper).

### 5.2 Edit plan (needs the owner's yes)
Write a short plan before rendering:
- Format: 9:16 vertical, 1080x1920, target length (usually 15 to 45 s), and the platform.
- Hook in the first 2 seconds, then the beats in order, with the source take and in/out times for each.
- Best takes chosen for clarity, energy and focus; cut dead air, filler and false starts.
- B roll or generated shots: list each one, where it goes and what it shows. Use the brand style guide; never depict real people without the owner's reference and ask.
- Motion graphics: titles, lower thirds, logo sting, using brand fonts and hex colors.
- Background audio: the mood, tempo (BPM), instruments and length for each section.
- Captions: the actual words spoken, word for word, never paraphrased.
Send the plan and wait for a yes.

### 5.3 Background audio
- Prefer free, open source generation run locally: MusicGen for music beds, and Stable Audio Open or AudioGen for ambience and sound effects. Prompt with the mood, genre, BPM, instruments and 'no vocals'.
- Make 2 to 3 short drafts and let the owner pick before generating the full length. Loop or crossfade to fit the cut.
- Paid music or sound APIs only with a key the owner stored as an environment variable, and only after they OK the spend. Owner supplied or royalty free tracks are fine too.
- Check each model's license for commercial use and note it with the file. Never imitate a named artist or copyrighted song.

### 5.4 Build
- Cut with ffmpeg or an open source editor. Render titles and captions with real fonts afterward, never inside AI generated frames.
- Captions: large and phone readable, inside the safe zone (keep clear of the top 250 px and bottom 400 px of a 1920 tall frame), high contrast, 1 to 3 short lines.
- Animation and loops: generate from the approved character reference, keep proportions and palette on model, and make loops seamless (matching first and last frame; a forward then backward loop hides the seam).
- Audio mix: normalize to about -14 LUFS, with music 12 to 18 dB under voice and ducked during speech.

### 5.5 QA before showing
- Have a video review helper check the render for real motion, sync, caption accuracy against the transcript, legibility at phone size, brand colors, audio levels and any glitches such as ghosting, then fix what it finds.
- Check every name, link and claim on screen; invent no facts, prices or specs.

### 5.6 Deliver
- Show a low res preview first, then render the final as a new version (never overwrite).
- Deliver the file path, length, resolution, the audio source and its license, and short alt text. Nothing is posted or sent without the owner's yes.
