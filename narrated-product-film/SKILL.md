# narrated-product-film

Build professional Persian (RTL) product-intro films: narration-driven storyboard, HTML/CSS design system rendered with Playwright, ffmpeg composition, synthesized music and SFX, loudness-correct mix. Use when the user wants a product video, promo film, explainer video, or «ویدیوی معرفی محصول» from screenshots, screen recordings and a voiceover.

## When to use

- The user has (or wants) a mastered voiceover and wants a finished 1080p MP4 that follows it scene by scene.
- Deliverable is a cinematic product film, not a slide deck (that is `cinematic-deck`) and not a diagram (that is `persian-archify`).

## Pipeline (proven end to end)

1. **Transcribe the VO** with whisper (`small` is enough) to JSON segments. Segment boundaries become scene cuts. Never regenerate or re-record a mastered VO; master it once (`loudnorm I=-16 TP=-1.5`, 48 kHz stereo s16 WAV) and keep that file as the audio source of truth.
2. **Storyboard spec** (`vspec.py`): a list of scene dicts with `id, ch, t0, t1, layout, visual, url, kicker, head, sub, pills, chips, zoom`. A `timeline()` function recomputes frame boundaries as `round(t*30)` and checks continuity: neighbouring scenes must share boundaries and the total frame count must equal `round(vo_duration*30)` exactly. This prevents drift.
3. **Captures**: hi-res app screenshots (2400x1350) via Playwright for static scenes, and real UI screen recordings (1920x1080 webm, transcoded to 30 fps mp4) for clip scenes. Seed demo data only with user approval, record created IDs in a JSON state file for cleanup, and clean up at the end.
4. **Design kit** (`design_kit.py`): one module with fonts (Vazirmatn woff2 via `file://` @font-face), line-style SVG icons, and CSS for the shared look. Every scene reuses it. See «Film look» below.
5. **Asset renderer** (`render_assets.py`, Playwright, headless Chrome):
   - static scene bases at `device_scale_factor=1.2` (2304x1296, extra pixels for zoom/crop),
   - clip-scene backgrounds and transparent card frames at dsf 1,
   - every overlay text element screenshotted **individually** (`locator.screenshot(omit_background=True)`) with its bbox, cue time, fade, slide and hot flag exported to `manifest.json`.
   - auto-fit: measure the text column scrollHeight vs clientHeight and shrink via `zoom` until it fits; warn if it cannot fit.
6. **Scene renderer** (`render_scenes.py`, ffmpeg, ThreadPoolExecutor): one MP4 per scene with exact frame counts (`-frames:v N`), Ken-Burns zoom via `scale=w='trunc(1920*Z(t)/2)*2':h=-2:eval=frame` + centered `crop`, overlay fade+slide via `fade=alpha=1` + `overlay enable='gte(t,T)'`, chapter top bar and vignette overlays, fades at chapter boundaries. libx264 CRF 15-16, `-g 60`, no audio.
7. **Audio**: synthesized music bed (numpy script, section energy map matched to chapters), sidechain ducking keyed by the VO, SFX stem (whooshes at cuts, ticks at overlay cues, chimes on hot pills), two-pass `loudnorm I=-14 TP=-1.0` then `aresample=48000`.
8. **Assembly**: concat scene clips (`-c copy` via concat demuxer), mux the mix (`aac 192k`), `-movflags +faststart`, then verify duration/fps/frames and loudness (ebur128) and spot-check frames with a contact sheet.

## Interactive full-screen mode (live-site film)

When the user rejects the screenshot+text style and wants the real app shown full screen,
clicks and highlights synced to the narration, with no browser chrome and no visible URL,
use this variant instead of the scene renderer above.

1. **One continuous take per chapter** (`record_takes.py`), Playwright `page.screencast`
   API, system chrome (`executable_path=/usr/bin/google-chrome`). Record at viewport
   1920x1080, `device_scale_factor=1`, `screencast.start(size={"width":1920,"height":1080},
   fps=60)`. The screencast captures at CSS-pixel size and ignores dsf headroom, so do not
   expect a larger source for zoom. A 2400x1350 viewport fills the frame but crops the RTL
   sidebar when trimmed to 1080p, so record at the exact output size and keep motion static.
2. **Pacing to the narration**: `film_spec.py` holds per-chapter `t0/t1` (absolute VO seconds)
   and an action list `(kind, t, ...)`. The recorder sleeps between actions so each lands on
   its VO beat. Actions: `goto`, `scroll`, `ring` (focus ring with dim), `click`, `type`,
   `click_text`, `wait_stream` (assistant textarea enabled and send disabled), `open_file`,
   `portal` (splice a local customer-portal page mid-take), `cancel_*`.
3. **Cursor and highlight**: `show_actions(cursor="pointer", style={point,highlight,title})`
   draws the animated pointer; decorations are `pointer-events:none`. The focus ring is a
   fixed div with a `box-shadow` glow plus a `0 0 0 6000px rgba(...)` dim outside it.
4. **Text on screen**: only an intro card (~4 s) and outro card (~5 s) rendered from the
   design kit at `device_scale_factor=1` (dsf 1.5 inflates the PNG and the concat to 2880x1620).
   No mid-film text panels. Never show the site URL anywhere, including the cards.
5. **Post** (`post_film.py`): keep the take static (scale to 1920x1080, no crop) so the whole
   RTL UI stays in frame, soft 0.35 s fades bridge chapter joins. `assemble_film.py` concats
   intro + chapters + outro with `-c copy`. Audio: delay the VO by the intro length, extend
   and duck the music, whoosh at chapter boundaries, two-pass `loudnorm I=-14 TP=-1`, mux `aac 192k`.

Gotchas found the hard way:

- Tuple layout `(kind, t, arg0, ...)`: read args from index 2, never index 1, or `goto` gets a float and `type` gets a selector.
- `page.screencast` size is fixed at `start()`; changing viewport later does not resize it.
- Dataset file lists are hidden behind the `بارگذاری فایل` toggle; the preview opens from the row's first action button (the last is delete).
- Assistant send button stays disabled until the textarea has content; `wait_stream` must poll `textarea enabled && send disabled`.
- Run all takes inside tmux; daemon restarts kill background shells. Re-record a chapter by deleting its webm and rerunning `record_takes.py <ch>`.

## Film look (dark navy cinematic)

- Stage: `#060C1A` gradient with blue/cyan radial glows and a faint masked grid.
- Card: rounded 22 px browser window with chrome bar (traffic dots left, LTR bar, centered URL pill with lock, brand dot right), heavy drop shadow plus accent glow.
- Top bar: logo tile + product name/subtitle on the right, chapter chip (Persian numeral, divider, title) on the left.
- Overlay column: glass pill kicker with glowing dot, bold headline (`<em>` for accent words, gradient `.brandname` for the product name), muted sub, icon pills (hot variant for emphasis), icon chips.
- Per-chapter accent color; Persian numerals everywhere; Vazirmatn for all text.
- Hard cuts within a chapter, fade through black 0.45 s at chapter boundaries, longer fade at the end.

## Persian/RTL rules

- All text direction RTL; URL bars LTR inside the RTL page.
- Persian yeh `ی` (U+06CC) and Persian kaf `ک`, never Arabic variants.
- Zero-width non-joiner (`\u200c`) inside compound words (`می‌شود`, `دیتاست‌ها`).
- No em dash, no arrow glyphs, no semicolons (incl. `؛`) in any on-screen or spoken copy.
- Check generated copy for banned characters before rendering (grep the spec).

## ffmpeg recipes

- Exact frames per scene: `-frames:v N -r 30`.
- Ken Burns: `scale=w='trunc(1920*(z0+(z1-z0)*t/D)/2)*2':h=-2:eval=frame,crop=1920:1080:x='clip((cx*iw-960),0,iw-1920)':y='clip((cy*ih-540),0,ih-1080)'` where `D` is scene duration; base image is 2304x1296 so zooming never upscales.
- Rounded window content: render a black/white mask PNG, `format=gray`, `alphamerge` onto the clip, then `overlay`.
- Overlay cue: `[i:v]format=rgba,fade=t=in:st=T:d=F:alpha=1[o]` then `overlay=x=..:y='y+S*max(0,1-(t-T)/0.55)':enable='gte(t,T)'`.
- Two-pass loudnorm: pass 1 `-filter_complex ...:print_format=json -f null -`, parse the JSON, pass 2 with `measured_*` and `linear=true`, always finish with `aresample=48000`.
- Sidechain duck: split VO, `sidechaincompress=threshold=0.045:ratio=2.6:attack=20:release=380:makeup=1` on the music.

## Verification checklist

- Total video frames == `round(vo_seconds*30)`, duration matches VO to <0.1 s.
- 1920x1080, 30 fps, yuv420p, AAC 192 kHz 48 kHz stereo.
- Loudness I ≈ -14 LUFS, TP ≤ -1.0 dBFS.
- Contact sheets from each chapter: check overlay legibility, no clipped text, card framing, clip scenes show live content.
- Persian copy: no banned characters, no raw secrets (API keys, tokens) anywhere in frames or logs.

## Pitfalls

- f-strings with CSS braces: keep CSS in plain strings and `.replace()` tokens, or double every brace.
- ffmpeg filter label outputs must be mapped (`-map [out]`) or ffmpeg errors with "unconnected output".
- `ffprobe` on some webm returns empty duration; transcode to mp4 first or read `-show_entries format=duration` on the mp4.
- Parallel scene renders are memory hungry; cap workers at 4 on 15 GB machines.
- Run long renders inside tmux sessions so daemon restarts do not kill them.
- Screenshots of overlays need `omit_background=True` and a tight clip, else edges bleed.