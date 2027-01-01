---
name: zack-history-short
description: Step-by-step pipeline for a realistic Zack D Films-style 3D HISTORY short (~30 s, vertical) made fully in code with Blender 5.2 - free MPFB2 humans (where to get them and how to build new faces, skin, hair, beards, period clothes), real CMU motion capture for walk/run/yawn/wave, ARKit facial expressions with wrinkles and tears, Poly Haven sets (bedroom, kitchen, town square, study), lighting and colour-contrast rules, a MOVING camera with few cuts, Gemini Fenrir voice, real recorded sound effects, Cycles render on Modal L40S GPUs, frame checks, captions and final cut. Proven on "The 10 Days That Never Happened" (1582, 32 s, Dec 2026) - example video inside. Use when the user asks for another Zack-style history short, "like the 1582 / lost 10 days video", new realistic characters with mocap, or says "use the zack history skill".
---

# Zack-style 3D history short (Blender + MPFB2 + mocap)

Finished example: **`example/final_lost10days.mp4`**. Watch it before starting.
- `example/frames/`: stills from every shot, plus contact sheets of every 3rd frame (`c00`-`c06`).
- `example/vo.txt`, `words.json`, `shots.json`: the script, word times and shot table.

Everything is free. There is no AI video and no paid 3D software. Modal GPU time is about $6 per 30 s video.

Older, simpler sister skill: **zack-3d-short** (the onion/kitchen short). This skill is the newer, better version: new faces, mocap, hair strands, period clothes and Modal rendering.

---

## STEP 0: the 3 questions (ALWAYS first, before any other work)

When this skill starts, ask these 3 questions in ONE message and wait for the answers. Use the AskUserQuestion tool if it is available. Do not set anything up, search or write anything before you have the answers.

1. **Niche:** what is the video or channel about? Options: odd history facts / science facts / "what if" / true crime & mysteries / other.
2. **Length:** 15 s / 30 s (recommended) / 60 s / other. The script needs about 2.7 words per second (30 s ≈ 80 words).
3. **Script:** do you already have a script?
   - **Yes, I'll paste it:** use it word for word. Only add "!" and CAPS for voice stress, and say what you changed.
   - **No, find ideas:** search the niche for 5 strange true facts, each told through ONE ordinary person (e.g. "a kid whose birthday got deleted"). Let them pick one, write the script in our own words to fit the length, show it, and wait for approval.

Only after the answers: run **SETUP** (next section), then plan the characters, sets and shots for that niche and length.

## SETUP: make the project folder and check the PC (every new video)

```
python <skill>/scripts/new_project.py <project folder>      # copies scripts, mocap, sounds, textures; downloads Poly Haven props (~90 MB)
cd <project folder>
python check_setup.py --render                               # checks everything, renders one test face
```

`check_setup.py` prints PASS / FAIL per item, and a fix for every FAIL. It checks:
- **Tools:** Blender 5.x, ffmpeg, the Python packages (numpy, pillow, soundfile, faster-whisper).
- **Optional extras:** modal (cloud render) and GEMINI_API_KEY (voice).
- **Project files:** the mocap clips, the sounds (and that each one decodes), eye textures, Poly Haven assets, all scripts.
- **Characters:**
  - the MPFB extension is installed
  - it really **builds a human** with skin, hair and eyes
  - ARKit face keys work
  - a Cycles test render succeeds (`renders/setup_test.png`).

**Do not build anything until it says `RESULT: READY`.** On a new PC the usual fixes are:
1. Install MPFB from Blender → Edit → Preferences → Get Extensions.
2. Load the 2 free asset packs with `mpfb_loadpack.py` (links in section 3a).
3. `pip install faster-whisper soundfile pillow numpy`.

Tested 2026-12-08 on a clean project folder: check READY, then characters → sets → shots → sound mix all ran.

## Other kinds of videos (not only history)

The pipeline works for **any realistic 3D story short with people in it**. The niche question in STEP 0 decides which kind. What changes per niche:

| Niche | Example idea | What to change |
|---|---|---|
| Odd history (default) | the 10 lost days of 1582 | nothing; use as is |
| Science facts | "what your body does in the first minute underwater" | modern clothes (MPFB's own suits/shoes from the asset pack, no `costume.py` needed), a modern room from Poly Haven (sofa, kitchen, bathroom props) |
| What if | "what if you never slept" | same as science; one main character, many sets/times of day |
| True crime / mysteries | an unsolved disappearance | night lighting, rain/fog, a street set; keep it non-graphic |
| Life lessons / emotional | a kid saving for a gift | home sets, close-ups, crying/happy expressions |
| Horror (light) | the thing behind the door | dark sets, a flicker light, slow push-ins; scares from sound and the camera, no gore |

**How to adapt:**
- **People:** change `CAST` in `chars1582.py`.
  - Any age, body and face.
  - MPFB's base clothes cover modern people.
  - `costume.py` is only needed for old-time outfits.
- **Places:** download other Poly Haven props with `fetch_polyhaven.py <models> <textures>`. Search polyhaven.com/models for sofa, desk, car, tree…
  - Build the rooms with `room()` and `box()` from `set1582.py`.
  - Delete the 1582 rooms you don't need.
- **Movement:** search the CMU index for the action you need: "run", "fall", "dance", "climb", "fight", "sit"…
  - Download it from https://raw.githubusercontent.com/meshula/cmu-mocap/master/data/<subject>/<take>.bvh into `mocap/`.
- **Sound:** find real recordings on Wikimedia Commons (CC0 / public domain only), or use the kit accents.

**Not a fit for this skill:**
- cartoon or 2D styles
- animals as main characters
- space or planet shots with no people
- Roblox-style videos

Use the user's other skills for those: cartoon-3d-short, toon-street-story, myth-cube-short, roblox-town-shorts.

## 1. Script rules (what makes it Zack-style)

- **The first sentence is the hook, with a person in it:** "This kid went to bed on October fourth… and woke up on October FIFTEENTH."
- **Then:** the fact ("It's 1582.") → the cause (the Pope, the calendar drift) → the scale ("millions of people") → back to the one person ("his birthday… never came").
- Short sentences, present-tense feeling, and one CAPS word per line for voice stress.
- **End on emotion, not on a fact.**
- **Fact-check every number before you build anything.** Sources for this example: the 1582 Gregorian reform, Thursday Oct 4 followed by Friday Oct 15, and the calendar year running about 11 min too long.

## 2. Voice (Gemini TTS, voice Fenrir, calm)

- **Generate:** `python tts_gemini.py --whole` (in the project folder) with voice **Fenrir**. You need a free key from aistudio.google.com set as `GEMINI_API_KEY`. No key? Record the voice yourself as `voice/vo.wav`.
  - Zack-style videos use a **calm** read.
  - The `--style` prefix gets read aloud, so cut it out of the audio afterwards.
- **Word times:** `python words.py voice/vo.wav voice/words.json`. It runs faster-whisper on a 16 kHz wav loaded with soundfile; decoding mp3 directly fails with the `av` error.
  - Save as `voice/words.json` in the format `[{w, s, e}]`.
- **Listen back with whisper.** Compare the transcript with the script and check no line was dropped.
- Build the **shot table from the word times**: each beat starts on its first word. See `example/shots.json`.

## 3. Characters — where they come from and how to build them

### 3a. Get the free tools (one time)

| What | Where | Licence |
|---|---|---|
| **MPFB2** (MakeHuman for Blender) | Blender → Edit → Preferences → Get Extensions → search "MPFB", or extensions.blender.org/add-ons/mpfb | GPL tool, CC0 output |
| **MakeHuman system assets** (skins, hair, eyebrows, clothes, eyes, teeth) | http://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip | CC0 |
| **Face units** (the ARKit face shape keys used for expressions) | https://files.makehumancommunity.org/functional/faceunits01.zip | CC0 |
| More asset packs | http://static.makehumancommunity.org/assets/assetpacks.html | mostly CC0/CC-BY |

To load a pack without opening Blender:
`blender -b -P scripts/mpfb_loadpack.py -- <pack.zip>`

### 3b. Build a NEW character (`scripts/chars1582.py`)

The user's rule: **every video gets new characters**. Never reuse an old face.

One `make()` call builds a whole person:

```python
CAST["boy"] = make("Boy",
  {"gender":1.0, "age":0.17, "muscle":0.45, "weight":0.62, "height":0.45, "proportions":0.5,
   "race":{"caucasian":0.8,"asian":0.05,"african":0.15}},          # phenotype
  [T("head-round",0.55), T("r-eye-scale-incr",0.55), T("l-eye-scale-incr",0.55),
   T("r-cheek-volume-incr",0.6), T("l-cheek-volume-incr",0.6)],     # face targets = the personality of the face
  "short02", "eyebrow001", ["male_casualsuit01","shoes05"],         # hair, brows, base clothes
  "young_caucasian_male", (1.0,0.86,0.74), 0.55,                     # skin, tint, redness
  eye_tex="eye_boy.png", hair_col=(0.35,0.22,0.14))
```

**Age:** 0.17 is about a 9-year-old, 0.5 about 25, 0.58 about 35, 0.95-1.0 about 65-80.

**Make each face clearly different:**
- Head shape: `head-round` / `head-oval`.
- Eye size, cheek volume or cheekbones, chin, eye bags, ears, `head-age-incr`.

**What makes them look real, not waxy.** All of this is already in `chars1582.py`; don't remove any of it:
1. **`new_skin()`:**
   - Flush masks: red on the cheeks, nose and ears.
   - Pore bump.
   - Roughness 0.45-0.62, never shiny.
   - Thin subsurface. Thick subsurface is what makes skin look like wax.
2. **`face_masks()` + wrinkle nodes** (`wrinkle_fore/fold/crow`): forehead, smile-fold and crow's-feet wrinkles that turn on with the expression.
3. **`big_iris.py`:** 1.35x iris, warm colour, clean sclera. Eye coat 0.3 and roughness 0.35; more coat washes out the iris.
4. **`slider_max = 2`** on every `!ex-` face key, so expressions can be pushed strong enough to read on a phone.
5. **AgX "Punchy" view transform.**

**Hair, beards, caps (`scripts/hair.py`):**
- **Real strand hair:** Blender Curves grown from the scalp, rendered with the Principled Hair BSDF.
  - Use `sample()` → `grow(length, comb, gravity, clumps)` → `make_curves(..., arm, bone="head")`.
  - Beards are parented to the jaw so they move when he talks.
  - Use melanin for the colour. Grey/white hair = low melanin plus tint.
- **Do not use the MPFB mesh hair** in close-ups; it looks like plastic.

**Period clothes (`scripts/costume.py`):**
- `shell()` copies a part of the **body mesh itself** (keeping its bone weights), pushes it out and gives it thickness. Use it for the vest, cape, coif and mozzetta. It moves exactly like the skin.
- `bell()` makes long robes and skirts weighted to the hips.
- `hat()`, `flat_cap()`, `coif()`, `zucchetto()` make headwear; `buttons()` adds a row of buttons.
- `fabric()` makes the materials: rough wool, linen, felt, velvet. Keep sheen low, because AgX turns white sheen into pastel.

**Check the cast before moving on.** Render each face in 4 expressions:
`blender -b --factory-startup -P chars1582.py -- renders/cast 48 540 boy_happy,boy_sad,mom_shock,...`
Put them side by side with `scripts/sheet.py` and **compare them to a real Zack frame**.

### 3c. Facial expressions

`EXPR` in `chars1582.py` and `shots1582.py` holds the expressions. Each one is a dict of ARKit keys, with values up to 2.0:
- neutral, happy, shock, confused, crying, angry, sad, excited
- plus sleep, yawn and shout, which are added in shots1582.

Rules that make faces read:
- **A face never acts alone.** Every expression also sets a head pose: nod down for sad, tilt for confused.
- **Asymmetry sells it.** For example, confused = one brow down and the other brow up.
- **Ease in over 6-10 frames** (Bezier), never pop. Blink every 2-4 s.
- **Talking characters:** drive `jawOpen` from the voice loudness. The crier does this.
- **Tears:** `add_tears()` in `shots1582.py`.
  - Thin curves: radius 0.0012, transmission 1.0.
  - They grow down the cheek with `bevel_factor_end`.
- **Strong sad faces go dark around the eyes.** Fix this with a small **catch-light** area light next to the lens, and soften `eyeLookDown`.

## 4. Movement — real motion capture (walk, run, yawn, wave…)

**Where it comes from:**
- The **CMU Graphics Lab Motion Capture Database** (http://mocap.cs.cmu.edu), free for any use.
- BVH files from https://github.com/meshula/cmu-mocap, raw at `https://raw.githubusercontent.com/meshula/cmu-mocap/master/data/<subject>/<take>.bvh`.
- The index of every take: `cmu-mocap-index-text.txt` in that repo. Search it for "walk", "run", "sit", "cry"…

**Already in `mocap/`, with their CMU takes:**

| clip | CMU take | clip | CMU take |
|---|---|---|---|
| walk | 08_01 | sad_walk | 91_13 |
| brisk_walk | 07_12 | crying | 79_72 |
| slow_walk | 07_04 | sad | 79_71 |
| run | 09_02 | yawn_stretch | 56_07 |
| jog | 02_03 | get_up_back | 77_18 |
| excited_walk | 104_12 | angry_gestures | 18_10 |
| wave_point | 13_27 | jump_forward | 13_11 |
| sit_stand | 13_01 | get_up_floor | 111_06 |

**How it goes onto our people (`scripts/mocap.py`):**

```python
import mocap as M
clip = M.load_bvh("mocap/walk.bvh")
M.apply(arm, clip, frame_start=1, frames=120, fps=30,
        start=(0.0, 0.0),      # world x,y where he starts
        heading=(0, -1),       # direction he walks
        speed=1.0, src_from=0.0,   # which second of the clip to start from
        plant=True)            # lock feet while on the ground = no sliding
```

- Arms and legs copy each bone's **direction**, so a kid's or a fat man's proportions still work. The torso and head copy **rotation**.
- **Foot planting** uses 2-bone IK while the mocap foot is down, so there is no sliding and no sinking.
- To find the moment you want, use `peak_time(clip, "RightHand", t0, t1)` (in `shots1582.py`), e.g. the top of the yawn or the wave. Set `src_from` so that peak lands on the right word.
- **Close-ups do NOT use mocap.** Mocap heads look down and swing out of frame. Close-ups use `hold()` in `shots1582.py`:
  - the saved pose plus breathing, small head sway, nod/tilt, sobs
  - optional aimed arms (`aim_world`), e.g. the Pope's raised hand or the mom's hand to her chest.
- **Blender 5 gotchas:**
  - Actions are layered, so read F-curves through layers → strips → channelbags. The helper is in `shots1582.py`.
  - In background mode the "default interpolation" preference is ignored. **Set CONSTANT interpolation on rig, light and world keys yourself**, or characters float in from far away between shots.
- **Clothes on mocap people:** `rig_drape()` in `shots1582.py` turns capes and vests into armature-deformed meshes:
  - weights come from the nearest body vertex
  - forearm and hand weights are dropped, and upper-arm weights × 0.2.
  - If the shirt pokes through: add a DISPLACE along the normals. Our vest's normals point inward, so we needed a **negative** strength, -0.024. Test both signs.

## 5. Sets — where the props come from and how to build them

- **Poly Haven** (https://polyhaven.com), CC0. Download models and textures with:
  `python scripts/fetch_polyhaven.py GothicBed_01,wooden_stool_01,... white_rough_plaster,cobblestone_square,...`
  Assets used in the example: GothicBed_01, wooden_stool/bucket/crate/bowl/spoon/broom/candlestick/lantern/axe, wicker_basket, jug_01, treasure_chest, large_castle_door, ceramic_pot, brass_pot. Textures: plaster, medieval wood/walls/blocks, cobblestone_square, roof_slates, thatch.
- **Build everything else in code** (`scripts/set1582.py`):
  - `room()`: walls, beams, window with shutters.
  - `house()`: half-timbered town houses in rows, with a back row so the skyline has no gaps.
  - Church tower with a working clock.
  - Code-built trestle table, hearth with fire, cauldron, market stall, well.
- **Story props in code:** `scripts/make_calendar.py` draws the parchment calendars. They are the props that tell the story, so make sure the words on them can be read.
- **Rules:**
  - Each room needs **12-20 readable story objects**.
  - Stone and wood must look aged, never mirror-shiny.
  - Plaster uses a limewash mix (`wash=0.8`); flat plaster looked orange or ruined.
- **Common mistakes:**
  - The wrong asset: the "table" was a drawer chest.
  - Herbs that look like lamps.
  - Floral pottery in 1582 (we re-skinned it as clay).
  - A calendar hidden behind a bedpost.
  - House rows facing the wrong way.
  - The camera inside a house.
- **Each set gets its own coordinates**, far apart:
  - bedroom at 0, kitchen x=12, square x=40, study x=-14.
  - Characters not in a shot are keyed to FAR = (500, 0, 0).

## 6. Lighting and colour contrast (check every shot)

- **One motivated key light per set**, then soft fill:
  - **Bedroom at night:** blue moon fill through the window plus a warm candle point light with a flicker.
  - **Bedroom by day:** a warm sun shaft through the window.
  - **Kitchen:** an orange fire light (260 W, flicker) on one side of the face and cool window light on the other. This warm/cool split is the "Zack look".
  - **Square:** sky texture plus the sun at about 55° elevation. Long shadows on the cobbles give depth.
  - **Study:** window key plus a gold fill. Red damask walls make the Pope's red and white pop.
- **Value separation:** the face is always the brightest thing in the frame, and the background is at least 1 stop darker or blurred.
  - Use depth of field on close-ups: f/2.8, lens 60-70 mm, focus on the eyes.
- **Colour contrast:** put a complementary colour behind the character, e.g. a green dress against the warm fire, or red robes against grey stone.
  - **Saturated but not candy:** AgX Punchy, then the post look.
- **Catch-light:** a small area light near the lens (`CatchCam`) on every close-up. Eyes without a highlight look dead.
- **Night ≠ black.** Keep detail in the shadows (fill at 5-10 %). Day = bright and clean, never grey haze.
- **Black things need matte black.** The clock hands were grey on white until they got base 0.0, roughness 0.9 and specular 0.05.
- **Post look** (`assemble.py`, the same recipe as `post.py`): soft lens, glow on highlights, vignette, moving film grain.
  - **Blend in RGB (`format=gbrp`).** Blending in YUV turned the whole video magenta.

## 7. Camera — FEW cuts, the camera MOVES (standing rule)

The 1582 example has 16 shots in 32 s. **That is too many cuts.** For the next videos:

- **6-9 shots per 30 s.** Each shot is a **long take where the camera keeps moving**:
  - slow push-in
  - pull-out reveal
  - orbit
  - crane up or down
  - follow the walking character
- **Go closer instead of cutting.** Example: start on the boy wide in his room, then push in slowly to his face as he realises.
- **Go further instead of cutting.** Example: start on the Pope's face, then pull out to reveal the desk, the calendar and the room.
- Within one take, change the framing **2-3 times**, eased, never a constant speed: wide → medium → close-up, or the reverse.
- **Cut only when the place or time changes:** bedroom → square → study. Hide a cut in a whip-pan or in a foreground object passing the lens.
- **Always some movement**, even on a "still" close-up: a 2-5 % drift and slight handheld sway.
- **Motivate each move:**
  - Push in = realisation or emotion.
  - Pull out = scale ("millions of people"), or loneliness at the end.
  - Rise = time passing.
- **Focus follows the eyes** during the move (`shot_cam` / `rel` in `shots1582.py` aims at head + 0.03 z).
- **Lenses:** 28-35 mm for wide moving shots, 50-70 mm for faces. Vertical 1080x1920, so keep faces in the top-middle third, clear of the captions.

## 8. Step by step — the full build order

**1. Ask (section 0).** Write the script, fact-check it, get approval.

**2. Voice:** `voice/vo.wav`, `words.json`. Whisper-check it.

**3. Shot table:** fewer, longer moving shots, each starting on a word.
- Each row: name, start s, set, characters, action, camera move, expression.
- Save it as `shots.json`.

**4. Characters:** `chars1582.py`.
- New faces, then expression test renders, then a comparison sheet.
- Save `renders/cast.blend`.

**5. Set:** `set1582.py`, run on the cast blend.
- `blender -b renders/cast1582.blend -P set1582.py -- renders/set 32 540 bed_wide,kitchen_wide,... renders/set1582.blend`
- Check each view: no overlap, 12-20 story props, lighting rules.

**6. Shots:** `shots1582.py` keys everything in one timeline:
- mocap or holds
- expressions
- FAR keys
- lights (day/night, flicker)
- cameras
- props (clock hands, calendar swap, tears)

`blender -b renders/set1582.blend -P shots1582.py -- renders/sh 32 540 mid` renders the middle frame of every shot. Fix, then repeat.

**7. Motion check before paying for the render:**
- `preview_wb.py` renders **every** frame in workbench at 270 px, about 2 s/frame.
- View them as contact sheets. Look for:
  - hands passing through the body
  - feet sliding
  - characters popping in
  - clothes tearing
  - camera inside a wall

**8. Pack:**
- `blender -b renders/shots1582.blend -P pack.py -- <abs>/modal_src/shots1582.blend`
- It must print `UNPACKED []`.
- Delete any `.blend1` files from `modal_src`.

**9. Render on Modal** (10 × L40S, Cycles OPTIX, OIDN denoiser, 96 samples, 1080x1920; about 9 s/frame, about $5 for 968 frames):

```
PYTHONIOENCODING=utf-8 modal run modal_render.py --out final --width 1080 --samples 96 --first 1 --last 968 --chunks 10
modal volume get zack-history-vol final renders/ --force   (or <ZH_PROJECT>-vol)
```

- The OptiX denoiser fails on Modal, so use OIDN.
- To re-render a few shots, use `--first/--last` with a new `--out`, then copy over.

**10. Check EVERY frame:**
- Make contact sheets of every 3rd frame, plus a luminance-jump flicker scan (see "Checks").
- Zoom in on faces, clothes edges and signs.
- Fix the problems and re-render only the bad shots.

**11. Sound:** `mix.py`.
- Real recorded SFX in `sfx/` (the kit accents are in `sfx/kit/`): bell, clock, rooster, fire, crowd. All are public domain from Wikimedia Commons; see `sfx/SOURCES.txt`.
- A few soft whooshes and booms on the big beats.
- The SFX duck under the voice, and the whole mix is normalised to -14 LUFS.
- **Find new real sounds** with the Commons API: search `"<thing> filetype:audio"` and keep only CC0 / Public domain.
- **Ask the user before downloading.**

**12. Assemble:** `assemble.py`.
- Adds the look, audio and captions: 3 words, UPPERCASE, yellow keyword, from `captions.py` (included).
- Then make a share copy at crf 21, about 30 MB.

**13. Whisper the final MP4** and check the full script is there.
- Send the video.
- **Ask before** uploading to YouTube or sending it on WhatsApp.

## Checks (do all of them, fix, never just list)

- **Flicker scan:** compare each frame's mean brightness with the previous one.
  - Any jump > 6 that is not at a cut or a real motion (spinning clock, waving arm) is a bug.
- **Contact sheets** of every 3rd frame. Look at every one.
- **Zoom checks:**
  - eyes (catch-light, iris)
  - mouth (teeth, not black)
  - clothes edges (poke-through)
  - signs and calendars (readable)
  - hands (no passing through the body)
- **Motion check** in workbench **before** the paid render.
- **Audio:** whisper the final file; no dropped lines; no notes read aloud.

## Mistakes we already made (don't repeat)

| Problem | Fix |
|---|---|
| Characters floating between shots | CONSTANT interpolation on rig/root keys; FAR keys |
| Characters showing up in another set | Key them to FAR outside their shots |
| Mocap head looks down in close-ups | `hold()` poses instead of mocap |
| Cape tears at a raised arm | Upper-arm weights × 0.2, no forearm weights |
| Shirt pokes through the vest | DISPLACE along the normals, test the sign (ours was -0.024) |
| Pope's robe rim shows | Thin sash cylinder (depth 0.035) parented to spine05 |
| Waxy skin | `new_skin()`: thin SSS, roughness 0.45+, pores, flush masks |
| Dead/black eyes when sad | CatchCam light + softer eyeLookDown |
| Thick, milky tears | Radius 0.0012, transmission 1.0 |
| Clock hands invisible | Matte black, specular 0.05 |
| Magenta video | Blend in gbrp, not yuv |
| Whisper `av` error | Decode to a 16 kHz wav, load with soundfile |
| Too many cuts (16 in 32 s) | 6-9 long moving takes |

## Files

```
scripts/
  chars1582.py      new cast: faces, skin, eyes, expressions        (blender -b --factory-startup -P ...)
  hair.py           strand hair, beards (Curves + Principled Hair)
  costume.py        period clothes from the body mesh, hats, robes, fabrics
  big_iris.py       eye texture: bigger iris
  mocap.py          CMU BVH -> MPFB rig, foot planting
  fetch_polyhaven.py  CC0 models + textures
  mpfb_loadpack.py  install MakeHuman asset packs headless
  set1582.py        4 sets (bedroom, kitchen, square, study) + lights
  make_calendar.py  story props drawn in PIL
  shots1582.py      whole timeline: poses, mocap, faces, lights, cameras, tears
  preview_wb.py     fast motion preview of every frame
  pack.py           pack for the cloud
  modal_render.py + render_frames_gpu.py   Modal L40S Cycles render
  mix.py            voice + real SFX + accents, ducking, -14 LUFS
  assemble.py       look + audio + captions -> mp4
  post.py           same look for single stills
  sheet.py          labelled contact sheet
  new_project.py    makes a ready project folder (run this first)
  check_setup.py    PASS/FAIL check of the PC + a test character render
  words.py          word times from the voice (faster-whisper)
  tts_gemini.py     Fenrir voice;  captions.py + common.py  burned-in captions
  doc_pose.py       helper used by chars1582.py
template/
  mocap/   16 CMU clips (table above)
  sfx/     5 public-domain recordings + sfx/kit/ 9 CC0 accents + SOURCES.txt
  tex/     eye textures + calendar props
example/   final_lost10days.mp4, vo.txt, words.json, shots.json, frames/
```

For a new video, after `new_project.py`:
1. Edit the `CAST` in `chars1582.py` with new faces.
2. Edit the rooms in `set1582.py`.
3. Edit the `SHOT` table and cameras in `shots1582.py`.
4. Edit the `EV` sound list in `mix.py`.

All scripts work from the project folder; nothing points to the original PC. For the Modal render, set `ZH_PROJECT=<name>` so each video gets its own app and volume.
