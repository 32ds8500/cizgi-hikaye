---
name: cizgi-hikaye
description: Make a vertical animated cartoon short, talking to the user in Turkish. Offers 10 ideas in Turkish, writes the Turkish script, then turns the user's voiceover into a finished MP4 with music and SFX at half the voice level. Use for any cartoon short or animated story video request.
---

# Cartoon short: idea → script → voiceover → finished MP4

The look: flat 2D bean-head cartoon characters (canvas-drawn "cards" with plum outlines) in a colourful 3D world with black ink outlines, painted textures, depth-of-field and gliding cameras. The output is 1080x1920, 30 fps, exactly as long as the voiceover. The user's voice is unchanged. The music bed and SFX are synthesized and sit at **50 % of the voice level**. Proven on "The Soldier Who Never Left" (19.7 s, 8 shots).

## Completed free pipeline (read first)
The kit now works end-to-end with **free resources only**. Alongside the 3D engine above
(`tools/setup.sh`), there is a fast **2D engine** and a one-command build:
- `tools/setup2d.sh <dir>` copies `engine/comic.js`, `scenes.js`, `cast_ext.js`, builds
  `toon.js` from the vendored/fetched `toon.ts`, and installs the demo project.
- `tools/tts.py` creates Turkish voiceover for free with edge-tts (neural voices
  `tr-TR-AhmetNeural` / `tr-TR-EmelNeural`) and writes word/sentence timings.
- `tools/scale_storyboard.py` fits the shot plan to the measured narration length.
- `tools/mix.py` locks music/SFX to 50 % of the voice gated RMS. `tools/finish.sh` encodes.
- `tools/build.sh "Title" script.txt` runs everything: TTS → timing → frames → stems →
  mix → MP4 + QA sheet. See `KULLANIM.md` (Turkish) for exact commands.
- 2D scene names: `field, forest, town, sea, desert, room, bridge, sky`; grades:
  `day, day2, golden, dusk, night, fa`; extra outfits: `adam, adam2, adam3, kadin,
  kadin2, nine, dede, cocuk`. `bob` in the storyboard is a fraction of head height.
- Android/Termux: `render.mjs` uses the system Chromium when Playwright browsers are
  unavailable (`PLAYWRIGHT_CHROMIUM=<path>`); CDP screenshots avoid blank first frames.

## Language: Turkish
This file is written in English, but the user is a Turkish speaker.
- Everything the user reads is in Turkish: questions, option labels, the 10 ideas, the script, the visual plan, recording tips, task-list items, progress notes, the contact-sheet summary and the delivery message. Use the exact Turkish wording given in quotes in this file.
- Use natural, friendly spoken Turkish with the "siz" form. Do not translate word for word from English, and do not mix English words into sentences when a common Turkish word exists.
- The narration script is always Turkish, with correct Turkish characters (ç, ğ, ı, İ, ö, ş, ü).
- Diegetic text in the picture (signs, carved messages, banners) is Turkish too. Check on the stills that the font draws ç, ğ, ı, İ, ö, ş, ü correctly.
- If the user writes in another language, answer in that language instead and write the script in it.
- File names, folder slugs, code, commands and code comments stay in English/ASCII (a slug such as `eyfel-kulesi`, never `eyfel-kulesı`).

## Rules
- Stories, characters and shots are always original. Never recreate another creator's video shot for shot. Offer an original take on the same idea instead.
- No real, named living people as characters, and no brand mascots or logos.
- No captions unless the user asks. Diegetic text (a carved message, a sign) is fine, and it must read correctly (not mirrored).
- Never edit or re-time the voice. The picture is timed to it, and every visual reaction lands 0-3 frames before its word.
- **Audio levels:** the music bed sits at 50 % of the voice level (−6 dB, gated RMS). SFX sit at 50 % or slightly less, with peaks capped so no hit pokes out over the narration. Always mix with `mix.py`, never by hand. Use no ducking or compression that would change this ratio; only one linear gain plus a peak limiter goes on the whole mix.
- Keep the user informed with a task list (items in Turkish). Send a stills contact sheet before the long render.

## Stage 1: Intake (always first)
If an audio file is already attached, skip to Stage 4. If a script was also given, use it for the timing.
Otherwise ask one AskUserQuestion (or plain text if that tool is missing): **"Nereden başlıyoruz?"** with exactly these option labels:
- **"Seslendirmem hazır"**: ask them to upload it, plus the script text if they have it (the script makes the timing exact). Go to Stage 4 when it arrives.
- **"Metnim var, ses lazım"**: tighten the script per Stage 3 if needed, give it back with recording tips, ask for the upload, then go to Stage 4.
- **"Fikir ve metin lazım"**: go to Stage 2.
Also ask the target length if they haven't said: **"Video ne kadar uzun olsun?"** with the options **"20-30 saniye"** (default) and **"45-60 saniye"**.

## Stage 2: 10 video ideas
Give exactly 10 ideas in one reply, in Turkish, numbered, and end with: **"Hangisini yapalım? Numarasını yazın. Yeni fikirler için 'daha fazla' yazın."** Each idea gets these Turkish labels:
- **Başlık** (4-7 words, curiosity-driven, e.g. "Eyfel Kulesi'ni Satan Adam").
- **Giriş cümlesi**: the first spoken sentence, a paradox stated as fact ("Bir adam Eyfel Kulesi'ni sattı.").
- **Final** in one line (the ironic payoff that ends the video).
- **Neden iyi animasyon olur**: the 2-3 big visual moments (a collapse, a reveal, a chase).
- **Gerçek mi, efsane mi**: say plainly whether it is documented history ("belgeli tarih"), a disputed account ("tartışmalı") or folklore ("efsane").

What makes an idea "perfect" for this format:
- One surprising story with a physical cause and effect you can show.
- A clear everyman character, stakes that escalate, and a twist in the last line.
- A setting that can be built from simple 3D shapes plus cartoon cards (towns, bridges, ships, castles, deserts, labs, palaces).
- Mix the 10 across eras and themes: ancient, medieval, 1800s, modern, science, animals, inventions, disasters, weird laws, lucky accidents. Include two or three stories from Turkish, Ottoman or Anatolian history when good ones exist; the rest can be from anywhere.
- For anything presented as true, verify the key facts with a web search before offering it. Don't present a viral legend as fact. If the user wants it anyway, frame it as "rivayete göre".
- No real living people as the butt of a joke, nothing graphic and nothing political.

## Stage 3: Script (after they pick)
Write the narration only, in Turkish (no stage directions in the spoken text). Turkish words are longer than English ones, so size it at about 2.4 words/s: 20 s ≈ 50 words, 30 s ≈ 70, 60 s ≈ 145. Formula:
1. **Hook** (sentence 1, no setup): the absurd fact.
2. **Setting** in 1-2 lines: when, where, who, a concrete detail.
3. **Escalation**, 2-4 beats, each bigger. Others doubt or mock. Use one exaggeration joke.
4. **Mystery or pivot**: "Ama..." / "Meğer..." / "İşin aslı şu:" introduces the real mechanism, often with an everyday analogy.
5. **Twist / payoff**: short, ironic, and the last words of the video.
Use plain spoken Turkish, short sentences of around 6-12 words, and numbers written as words ("bin dokuz yüz yirmi beş", not "1925"). Put the verb where a storyteller would say it aloud; avoid bookish forms such as "-mektedir". Never describe what the viewer already sees.

Then reply in Turkish with:
- The script in a copyable block, with the word count and estimated length ("Kelime sayısı", "Tahmini süre").
- A one-paragraph visual plan ("Görsel plan": the shots you'll animate).
- Recording tips ("Seslendirme ipuçları"): one steady, warm narrator voice; ElevenLabs works well with a model that supports Turkish (Eleven v3 or Multilingual v2), a deep narrator voice that reads Turkish naturally, speed about 1.05-1.1, stability about 45-55 %. Mp3 or wav is fine. Leave natural pauses at sentence ends. Export without music.
- The ask: **"Seslendirme hazır olunca dosyayı buraya yükleyin, videonun tamamını ben yapayım."**
Keep the final script text. It drives the timing in Stage 4, so no speech recognition is needed. If they recorded a changed version, ask for the final text.

## Stage 4: Build the video (after the voiceover is uploaded)
Do everything from here without stopping. Ask only if the timing cannot be resolved. When the audio arrives, tell the user in Turkish that the build has started and that it can take around half an hour ("Ses geldi, videoyu yapmaya başlıyorum. Bu yaklaşık yarım saat sürebilir.").

### 4.0 Get the kit
The code kit ships **inside this skill folder** at `kit/` (engine, tools, worked example). `setup.sh` fetches three.js r160 and the `toon.ts` Pen library from github.com/mromidev/claude-animated-shorts (both MIT) when they are not vendored. Locate the folder with `find / -name SKILL.md -path "*cizgi-hikaye*" 2>/dev/null` and treat its `kit/` as read-only.

Then run `bash <skill>/kit/tools/setup.sh ~/shorts/<slug>`. It copies the engine and tools into the project, installs the vendored three.js, strips the types from `toon.ts` with Node 22 `module.stripTypeScriptTypes`, and links Playwright. No network is needed. If the vendored files are missing, it falls back to npm or a git clone.
- Requirements: Node 22.6+, Python 3 with numpy + Pillow, ffmpeg, and Playwright with Chromium (`npm i -g playwright && npx playwright install chromium` if missing).
- If package registries are blocked, git over GitHub usually works. Never disable TLS or route around the proxy.
- Chromium: use the pre-installed Playwright browser with `--use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist`. That gives CPU WebGL at about 3-10 s per frame.

### 4.1 Timing
Save the script as UTF-8, then run `python3 timing.py voice.mp3 script.txt --out work`.
- With whisper or faster-whisper installed, it uses word timestamps. Set the language to Turkish (`tr`) if the tool takes a language option.
- Otherwise it aligns script phrases (split at punctuation) to silence-detected speech segments, with a DP that matches syllables to duration and penalises sentence ends inside a segment and long gaps inside a phrase.
- The `timing.py` in this kit is already set up for Turkish: it counts one syllable per Turkish vowel (a, e, ı, i, o, ö, u, ü, plus â, î, û), lower-cases with `İ → i` and `I → ı`, and runs whisper with the multilingual `base` model and `language="tr"`. If the user's script is in another language, patch the project copy (never the read-only kit).
- With no ASR and no script, ask for the script in Turkish. Claude cannot hear audio.
- Check `work/phrases.json`: pauses should fall at sentence ends. Total frames = round(duration × 30).

### 4.2 Shot plan (`work/PLAN.md` before code)
Make one row per shot: frames, words, setting, light, camera move, characters/poses/expressions, effects and SFX cue.
- Frame 0 is already the hook image.
- Usually one shot per phrase. Merge tiny phrases into the next shot.
- Illustrate every sentence literally. Props carry the jokes.
- Turkish puts the verb and often the punchline word at the end of the sentence. Time each reveal to the Turkish word that carries it, not to where it would fall in an English sentence.
- Vary shot sizes: hook MCU → wide reveal → two-shot → insert close-up on the key object → reaction close-up → environment move for the payoff.
- Use light for beats: day for normal, golden for decline or drama, night-blue for explanation. A time jump gets a 6-frame white flash.
- The twist line gets a sting (music stops, low hit, push-in with roll). The last shot's physical payoff lands on the final word.

### 4.3 World (`web/main.js`)
Keep the engine sections: toon materials, ink contract, `add`/`tbox`, sky, lights, cards, render targets/post, `applyLight`, `drawActors`, `swapForNd`, `renderFrame`. Replace the example world between `// ---------- world ----------` and `// ---------- cards ----------`, plus the story parts of `worldState()`.
- Build from primitives with painted canvas textures (`paint.js`: planks, beams, rotten wood, stone, moss/ivy, grass, dirt, plaster, roof tiles, marble, banners, carved text). Write new painters in the same flat-with-dark-seams style.
- Use `tbox` for constant texel density, a 2-step toon gradient, and fog = horizon colour.
- Background: hills (half-buried spheres), mountains (cones + snow caps), cypress/pine trees, distant houses, painted cloud billboards.
- Set pieces (collapses, falls, doors) are pivoted groups driven by 0..1 progress from `worldAt(f)`, with eased and staggered parts.
- Curved diegetic text uses planar UVs. Check it isn't mirrored, and that Turkish letters (ç, ğ, ı, İ, ö, ş, ü) are drawn, not replaced by boxes or plain letters.

### 4.4 Cast (`web/roman.js` → `web/toon.js`)
- `romanFront(p, outfitKey, opts)` draws on a 600x1000 design canvas with soles at y=975. The card is 2.25 m tall, so 1 unit = 0.00225 m.
- Add outfits to `OUTFITS` (tunic/cape/armor/helmet/hair/cap/beard/apron/dress/toga) and new headgear and props in the same style.
- Arm poses: hang, spear, point, up, wave, hip, belly, temple (+swirl), lift, reach (+lift), cheek, shield, cross, thumb.
- Expressions: the toon.ts FACE set plus snore, stubborn, squint. Extend FACE for more.
- Rebuild after edits with `cat web/toonbase.js web/roman.js > web/toon.js`. Render a character test sheet before using new designs.
- Billboards turn on yaw only, get a contact blob and an alpha-tested shadow, and are never inked by the world pass.
- Build card keys from `q()`-rounded values (so the canvas redraws only on visible change).
- A detached part (e.g. a lifted helmet) is its own card, aligned with `headCenter(seed)`: y = DECK + (partY − hc) × 0.00225.

### 4.5 Motion: smooth and alive (`web/motion.js`)
- **Cameras**: `camFromKeys(keys, f, {kicks})`. Use smootherstep glides (18-45 f), `easeOut` for reveals and whips, and `path` via-points (Catmull-Rom) for curved moves. Every hold creeps and nothing is static for 4+ frames. Use 3-5° rolls on drama and 7-frame flip-shakes on impacts.
- **Continuity**: prefer continuous moves (pull back from a close-up into the wide, rack focus, crane through the deck, push into an object). Hard cut only on place or time jumps, with a flash.
- **Characters never freeze**: apply `idle(f, seed)` to every card, `blinkAt` blinks, and head bobs on stressed words.
- **Actions**: anticipation → `back` overshoot → `spring` settle. A stamp is a 2-frame dip + dust puff + kick. Laughs are an alternating tilt + bob.
- **Secondary motion**: banner cloth waves, leaves/dust/drips/Zzz effect cards, flowing water. Something always moves.
- **Walks**: `walk()` gives distance + step phase. Feet planted, bob 3-7 %.
- **Lens**: DOF on close-ups and mediums (cInf 8-14 px), focus on the eyes. Wides are sharp. Racks take ~14 f.

### 4.6 Look check (before the full render)
Render stills at each shot's middle plus the transitions and key actions: `node render.mjs stills/a "5,40,..."` then `python3 sheet.py stills/a stills/sheet_a.jpg`. Look at the sheet and fix these traps:
- **Narrow vertical frame**: horizontal half-width = d·tan(hfov/2), with hfov = 2·atan(tan(vfov/2)·0.5625). At 4 m and fov 40 that is ±0.8 m, so stage characters in depth.
- Railings or posts across faces (camera inside the rail or ~2.5 m up). The camera path through houses, roofs or bushes. Foreground props under ~2 m away. The hero hidden behind a pillar.
- Mirrored text. Turkish letters missing or wrong. A detached-part card offset the wrong way.
- Extrude material groups: 0 = caps, 1 = sides+top.
- Missing ink: debug the edge-only output. Ink radius ~2.5 px at 1080. The sky counts as far depth, not a card.
Send the sheet to the user with a one-line shot summary in Turkish ("Sahnelerin ön izlemesi hazır: ..."), then start the full render.

### 4.7 Sound (`audio.py` → stems → `mix.py`)
Rewrite the cue table for the story; the synths stay. `audio.py` writes only stems (`music.wav`, `sfx.wav`).
- Music: a short march-like loop (kick/snare, plucked bass, brass pad). It stops at the twist line, then a low drone continues.
- SFX on events (in frames/30): whooshes on big moves, thunk on stamps, rumble+crash on collapses, scrape on metal, ting on reveals, sting on the twist, creaks, snap, splash, snore, leaves, water ambience.
- Mix with `python3 mix.py voice.mp3 music.wav sfx.wav`. It sets music to exactly 50 % of the voice's gated RMS (−6 dB) and SFX to 50 % with peaks capped at 0.7× the voice peak. It prints the measured levels: confirm music shows −6.0 dB vs voice and SFX is at or below that.
- Lock picture timing before making sound. Any timing change means re-running audio.py and mix.py.

### 4.8 Render + finish
- Run `node render.mjs frames "0-<N-1>"` with Bash `run_in_background`, watched by a Monitor loop that reports progress and catches errors or process exit. `RESUME=1` continues after an interruption. Don't run heavy Python at the same time on small machines. Progress notes to the user are in Turkish ("1.000 karenin 400'ü çizildi").
- Run `bash finish.sh "Title"` with the Turkish video title. It applies one linear gain to about −14 LUFS plus a −1 dBFS peak limiter, encodes H.264 CRF 17 + AAC, runs freeze/black and loudness QA, and writes `out/qa_sheet.jpg`. Look at the sheet. Frozen spans ≥0.4 s or black frames need a fix. If the script uses the title as a file name and Turkish letters break it, pass an ASCII title and rename the MP4 afterwards.
- Deliver the MP4 with SendUserFile and a few lines in Turkish on what each shot shows. Then offer, in Turkish, captions ("altyazı"), tweaks ("düzeltme") or the next idea from the list ("listeden sıradaki fikir").

## Engine gotchas (kept in the kit; keep them if rebuilding)
- `#include <fog_vertex>` / `<fog_fragment>` go on their own lines.
- The final pass writes `linearToOutputTexel(...)` (render targets are linear HalfFloat).
- The normal+depth pass swaps materials per mesh: world → normal/depth, cards → alpha-tested mask (rgb 0, a = depth), blobs/clouds/sky hidden, water → flat normal. Fog and shadows are off during it.
- Ink goes on the near side of depth jumps only. Creases come from the normal dot. Card neighbours are skipped. Ink fades at ~140-520 m.
- DOF: 48 taps with a per-sample CoC test (no foreground bleed).
- The sun comes from az/el per light preset. The shadow camera is centred on each shot's action.

## Architecture (reference for editing the kit)
- `web/index.html` loads `main.js` (ES module) over a local HTTP server.
- `main.js`: renderer, toon materials, world, cards (1200x2000 CanvasTexture planes, origin at soles), passes colour (RT samples 4) → normal/depth → ink+grade (saturation, gain/lift, vignette, flash) → DOF to screen. It exposes `window.renderFrame(f)` and `window.ready`.
- `story.js` exports SHOTS, `shotAt`, `camAt`, `dofAt`, LIGHTS/`lightFor`, `worldAt`, `actorsAt(f, T)`, `fxAt(f, T)`. All are pure functions of the frame.
- `render.mjs`: Playwright → `renderFrame(f)` → `toDataURL('image/jpeg', .95)` → `frames/f0000.jpg`.
- `mix.py`: gated-RMS level lock (music and SFX at 50 % of the voice). `finish.sh`: linear loudness gain, limiter, encode, QA.
- Characters: the Pen API from mromidev/claude-animated-shorts `templates/bridge/toon.ts`, extended in the same module scope by the cast file.
