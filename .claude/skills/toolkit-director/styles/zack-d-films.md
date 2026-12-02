<!-- The zack-d-films style, word for word from the original zack-d-films skill. Only the example path changed. -->

# zack-d-films: 3D "what happens when" explainer

Makes a 6 second looping vertical animation from one line, like "What happens when a mosquito bites you?". If the request is vague, pick the most visual version of it and go; don't ask questions first.

## Pick the mode

- **Clay cartoon** for questions about people and the body (cracking your neck, hiccups, brain freeze, a sprained
  ankle). One 3D clay-cartoon character on a soft blue-grey gradient: a capsule nose, sphere cheeks and chin with hard
  seams, flat disc lips, a dark oval mouth that scales open, big readable eyes, chunky four-finger hands (never sticks),
  limbs thick enough for the body, a teal shirt. Soft studio light from the upper left.
- **Photo-real macro** for insects, small animals and objects (a mosquito bite, a bee sting, how a match lights, what
  happens inside a light bulb). Macro lens look: the subject big and sharp, a soft blue sky or blurred background
  behind, the surface (skin, a leaf, a table) curving away out of focus. Physically based materials
  (`MeshStandardMaterial` / `MeshPhysicalMaterial`), fine hairs as thin instanced cylinders, translucent wings with
  veins drawn on a canvas texture, warm skin with a red-ish back light and a soft warm rim so it feels lit from
  inside. Real anatomy: for a mosquito the big compound eyes, striped legs splayed, the long proboscis, the banded
  abdomen.
- Pick the mode from the subject. If it's a person's body, clay. If it's a creature or a thing, macro.

## The x-ray (both modes)

- No cut: on the same shot, while the camera keeps moving, the surface dissolves see-through in about a quarter of a
  second. In clay mode translucent teal skin with a bright cyan rim and cream bones and organs inside; in macro mode
  translucent skin over a red branching vessel network that rises into view (or the inner parts of the object).
- The exact spot that matters gets the payoff: a warm glow blooms there (layered additive sprites) and, in clay mode,
  red concentric rings burst out from it.

## Captions

- Bold white lowercase words, a dark outline and a soft shadow, centred around the middle of the frame, one to four
  words at a time, hard swaps (no fades). Each caption lands on the same frame as the picture it names, never after.
  A long fact can run over two captions ("then drinks up to", "3x its weight"). In clay mode the mouth flaps while a
  caption is up.

## The story (6 s)

- **0.0 to 1.0, one continuous shot:** the establishing shot, and the camera starts a slow push-in. Clay: medium shot
  of the character doing the thing from the question. Macro: eye level on the subject from a little way off (the
  mosquito standing on a forearm, soft blue sky behind). First caption at about 0.9 ("it lands on you").
- **About 1.0 to 1.2, the x-ray dissolve:** same shot, still pushing in. The push speeds up until the part that
  matters fills the frame by about 2.3 (the head and the proboscis), then nearly holds. Captions name the steps
  ("finds a vessel" at about 1.6, "and stabs in" at about 2.2).
- **About 2.5 to 3.0, the cause:** it happens inside (the proboscis slides down into the nearest vessel), the glow
  blooms at that spot at about 2.8 and grows, blood cells stream.
- **Hard cut at about 3.0, the result:** a second angle that shows what it does (a low side view on the arm: the
  abdomen itself inflates from thin to a big round translucent red balloon until about 4.4, a red flush spreads on the
  skin; clay: a second bubble one joint down, a label with a thin line). Caption with the real fact ("then drinks up
  to", then "3x its weight" at about 3.7).
- **About 4.6 to 6.0, the ending:** it finishes and you see the after-effect (it pulls out, spreads its wings and
  lifts off from about 5.0, a red bump rises on the skin, caption "that's the itch"; clay: the character reacts and
  the caption gives the one-line answer).

## Rules

- One cause, shown in order: what happens, what it does inside, the result. Two shots and one hard cut is the shape
  (three shots at most). The x-ray happens on the same shot, so nothing jumps.
- Real science only, in plain words, fact checked (a mosquito can drink about 2 to 3 times its body weight). If a
  number is approximate, say "about" or "up to".

## Rules for every animation

- **Format:** a 9:16 stage, 1080 x 1920, scaled to fit the window with no cropping. 6 seconds, then it loops.
- **Timing:** the opening frame reads at a glance from the very start (it may be seen tiny). By about 1.5 s
  something has clearly changed (the reveal, the grid, the route drawing). It keeps building beat after beat until
  the payoff lands, usually by about 2 to 3 s (a count finishing, labels landing, a route arriving). After that it
  keeps moving to 6 s: a last beat or a gentle loop, no freeze, no fade to black. The style's own story below gives
  the exact beats. Cut only where the style says to.
- **Safe area:** keep every title, caption, label and number inside x 100 to 980 and y 300 to 1400, so nothing is
  hidden when the clip is posted as a vertical video. Backgrounds and scenery can run to the edges.
- **It has to make physical sense.** Nothing teleports, nothing appears from nowhere, nothing floats unless it's meant
  to. Things land on something that's already there.
- **Something moves in every frame.**
- **Readable small:** big shapes, high contrast, few words. It should still read as a thumbnail about 190 px wide.
- **No springy pop-ins.** Text, labels and cards ease in, fade in or draw on. Only physical things can land.
- **Every frame is a pure function of time.** Drive everything from one clock `t` in seconds. Use a seeded random
  number generator, never `Math.random()`, and no CSS transitions or animations. Expose `window.DURATION = 6` and
  `window.seek(t)` (draws frame t) so the file can be rendered frame by frame to an MP4 later.
- **Real facts, computed numbers.** Every number on screen comes from real facts or the person's own numbers, and any
  maths (totals, growth, ratios, distances, times) is computed in the code from those inputs, never typed in as a
  guess. If a number is approximate, say "about" on screen.
- **No real brand names or logos.** Real place names are fine.
- **No long dashes in on-screen text.** Write ranges and dates with "to" ("24 to 30 NOV").

## Check before you answer

Picture the frames at 0.5 s, 1.5 s and 3.5 s. They must look clearly different: at 0.5 s the opening (the payoff
isn't there yet); at 1.5 s the change is happening; at 3.5 s the payoff is there (or its last beat is) and it's
still moving. Everything animated must be
driven by `seek(t)`, so a paused page at any t shows that moment. Check that no two labels sit on the same spot, words
are spelled exactly as the person wrote them, numbers add up, and nothing runs off the stage. If two of those frames
would look the same, fix the timeline first.

## Output

- One self-contained HTML file, shown as an artifact so it plays right in the chat. A small Restart button in a corner
  is fine; no other UI.
- 2D styles use Canvas 2D with no library. 3D styles load three.js only from `https://cdnjs.cloudflare.com`
  (`https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js`). Use system fonts
  (`Inter, system-ui, sans-serif`; mono `ui-monospace, Menlo, monospace`).
- That three.js build has no add-ons (no bloom pass, no depth-of-field pass, no environment maps from files). Make glow
  from layered additive sprites or wider, fainter copies of the bright shape; fake depth of field with a soft blurred
  background and fog; make reflections from an extra light.
- After the file, one short line: what to say to change it (slower, bigger, a new color, a different payoff).

## Reference

`examples/zack-d-films.html` is a finished example of this style, made for our local frame-by-frame renderer. It loads
fonts (and three.js, if it's 3D) from local paths, so swap those for the CDN and system fonts. Read it for the look,
the timing and the craft level. Don't reuse its subject unless the person asks for it.

## Maximum realism (this person's default)

Reference build: `toolkit-picada-abelha-60s.html` in the repository root (bee sting, 60 s, narrated). Reuse its techniques,
written fresh for each subject:

- Render the scene to a render target (1.5x supersampled, half-float, with a depth texture), then a hand-written post shader:
  macro depth of field from the depth buffer (40-tap golden-angle gather, focus on the camera's look point), soft bloom on
  highlights, slight chromatic aberration at the edges, vignette, gentle S-curve contrast, film grain seeded by frame.
  In r128, tone mapping is applied into the render target, so the post shader does the sRGB gamma itself.
- Background: a painted, blurred garden or room with bokeh circles, also used as `scene.environment` through
  `PMREMGenerator.fromEquirectangular` for real reflections. Keep skin `envMapIntensity` low (about 0.3) or colors wash out.
- Fur and hair: shell layers (12 to 14 slightly larger copies of the body with an alpha-tested strand texture, shared
  `alphaTest` levels so only a few shaders compile), plus a few hundred thin guard hairs. Hairy sleeves on legs.
- Glossy chitin and eyes with clearcoat; wings with alpha veins and a thin-film rainbow sheen by view angle.
- Skin: warm mottled map, diamond creases, pores, fine dark hairs, fresnel warmth. The x-ray adds an inner flesh layer
  and a translucent dermis so you look into pink tissue, not into the sky.
- Camera: slow push-ins, hard cuts between shots, a tiny handheld shake.
- Colors are linear in r128: use `new THREE.Color(hex).convertSRGBToLinear()` for material colors.
