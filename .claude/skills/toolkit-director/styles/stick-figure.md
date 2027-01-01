<!-- The stick-figure style, word for word from the original stick-figure skill. Only the example path changed. -->

# stick-figure: Cartoon explainers with stick figures

Makes a 6 second looping vertical animation from one line, like "Why does the other queue always move faster?". If the request is vague, pick the most visual version of it and go; don't ask questions first.

## The look

- Canvas 2D, no library. A flat light-blue sky gradient (about #8fcffd at the top to #d9f2fd at the horizon) and
  three or four white clouds with a thick black outline, drifting slowly sideways.
- A bold black title at the top: the question itself, in two lines, heavy weight (about 80 px, weight 900, shrunk
  to fit if a line is long).
- Stick figures: a round white head with a thick black outline, dot eyes, a simple mouth (smile, flat line, "o",
  heavy-lidded "ugh" face), and thick black lines (about 12 px, round caps) for the body, arms and legs, bent at the
  elbows and knees. A figure is about a quarter of the screen tall. The hero has one colour accent (a red cap) so
  you know who to watch. Props in flat colour with black outlines (a basket, a bag, a phone, a coffee cup).
- A white rounded speech bubble with a thick outline and a small tail, one or two words ("Ugh", "Of course",
  "Yaaawn").
- The feet line sits about three quarters of the way down; under it a light kerb, a dark edge, and a grey floor or
  road with white dashes filling the bottom of the screen.
- A dotted arrow can show where the hero is looking or about to go.
- The setting is a few flat props on the floor line (two tills with red OPEN signs, a bus stop, a desk, a fridge).
  Nothing more.

## Any why question

- Pick the everyday place where it happens and show it happening to the hero.
- Give the honest, real answer in one short line under the title, in a calm blue ("2 queues = 1 in 2 chance yours is
  faster", "Seeing a yawn can trigger your own"). Real science or real maths only; if the reason is still debated,
  say "probably" or "one idea".
- The answer line is one simple idea a child would get, not a sum to work out. If it has a number, compute it in
  the code, and any other number on screen must agree with it (never "about 2.5" in the line and "3" in a counter).
- Two to five figures. The twist proves the answer (he switches queues and the old one moves).
- The hero has both bubbles: the first reacts to the problem, the second reacts to the twist. Write the bubbles for
  this story; don't reuse the example's words.

## The story (6 s)

- **0.0 to 1.0:** from the very first frame: the place, the figures, the hero showing the problem with his first
  bubble already up ("Ugh"), while the moment of the question happens (the other queue steps forward, someone
  yawns). A dotted arrow grows from the hero toward where he's going (about 0.6 to 0.8).
- **About 1.0 to 1.5:** the first bubble goes, the answer line fades up under the title, and the hero acts on it
  (walks, feet planted, to the back of the other queue).
- **About 1.5 to 2.9:** the twist proves the answer (the queue he left moves at once) and the second bubble is up from
  about 2.0 ("Of course").
- **About 3.0 to 6.0:** the figures idle (blinks, small sways, a shuffle), someone new walks in from the edge, clouds
  drift.

## Rules

- Walks plant their feet: one foot moves at a time, the body stays between the feet, no sliding. People come and go
  from the screen edge or from behind a prop.
- Everyone stands on the floor line. A bubble sits above the speaker's head with its tail pointing at them; one bubble
  at a time.
- Words are short and big. Nothing crosses the title or the answer line, clouds included: keep clouds in the open sky
  between the answer line and the scene, or under them.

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

`examples/stick-figure.html` is a finished example of this style, made for our local frame-by-frame renderer. It loads
fonts (and three.js, if it's 3D) from local paths, so swap those for the CDN and system fonts. Read it for the look,
the timing and the craft level. Don't reuse its subject unless the person asks for it.
