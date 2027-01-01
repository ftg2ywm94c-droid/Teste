<!-- The breakdown style, word for word from the original breakdown skill. Only the example path changed. -->

# breakdown: Pull any product apart, piece by piece

Makes a 6 second looping vertical animation from one line, like "(a photo of a smartwatch) What's inside this?". If the request is vague, pick the most visual version of it and go; don't ask questions first.

## The look

- three.js with an orthographic camera at a true isometric angle (or close), the product turning slowly.
- Background: a vertical gradient, dark navy-grey at the top to near-black at the bottom. A bold white title at the
  top: "Inside a" and the product name (two lines, about 86 px, weight 800).
- The product is your own generic version: no logo, no brand name. Clean matte pastel materials like a product
  render (soft anodised metal, glass as a faint transparent slab with a visible edge, a green circuit board with
  traces and gold pads drawn on a canvas texture, dark chips, a labelled battery slab). Rounded shapes from
  extruded rounded-rectangle shapes with a small bevel. Soft key light from the upper left, a cool fill, a hemisphere
  light.
- Labels on the right: white bold text (about 36 px), one per layer, each joined to its part by a thin white leader
  line with a small dot on the part. Spaced evenly so they never overlap, in the same order as the layers.

## Any product

- The person attaches a photo or names a product. From a photo take the shape, proportions and colours, never the
  logo. If you can't see a photo, use the most typical version of that product and say so in one line.
- Show only parts that product really has, in their real order from top to bottom. A smartwatch: cover glass, touch
  layer, display, battery, main chip, back case, heart rate sensor, strap. A phone: cover glass, display, frame,
  battery, logic board, cameras, wireless charging coil, back glass. A trainer: laces, upper, insole, midsole foam,
  outsole. Six to nine layers, plain real names. If you're not sure a part is there, leave it out.
- Each part is a simple, recognisable shape with about the same footprint, so the layers stack.

## The story (6 s)

- **0.0 to 1.1:** the closed product big in the middle, iso view, turning slowly, title on.
- **About 1.1 to 1.55:** the layers separate straight up and down from closed, evenly spaced, the stack centred.
  From about 1.3 to 1.9 the camera pulls back a touch and slides the stack left to make room for the labels.
- **About 2.0 to 2.7:** the labels draw on one by one from top to bottom, about 0.1 s apart: the leader line draws
  out from the part to the label, then the word fades in grey and turns white.
- **About 2.7 to 6.0:** a slow turn of the exploded stack, each layer floating very gently on its own rhythm.

## Rules

- Layers move only along one vertical axis, never pass through each other, and keep the real order.
- Each leader line starts on the part it names and follows it as it turns (project that point to the screen every
  frame).
- Labels never overlap and never run off the stage.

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

`examples/breakdown.html` is a finished example of this style, made for our local frame-by-frame renderer. It loads
fonts (and three.js, if it's 3D) from local paths, so swap those for the CDN and system fonts. Read it for the look,
the timing and the craft level. Don't reuse its subject unless the person asks for it.
