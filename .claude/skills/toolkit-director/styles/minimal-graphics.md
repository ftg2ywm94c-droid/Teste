<!-- The minimal-graphics style, word for word from the original minimal-graphics skill. Only the example path changed. -->

# minimal-graphics: Ideas as simple shapes and moving dots

Makes a 6 second looping vertical animation from one line, like "How 1% better every day adds up". If the request is vague, pick the most visual version of it and go; don't ask questions first.

## The look

- Canvas 2D, no library. An off-white page (#fafafa), near-black ink (#111), one mid grey for small text, light grey
  outline circles. At most one accent colour (a muted red), for one contrasting number.
- Top: a heavy black title of two to four words (about 90 px, weight 800, tight letter spacing) and a small grey
  subtitle under it ("every day, for a year").
- Under it: one big black number (about 170 px) drawn with fixed-width digits so it doesn't wobble as it counts.
- Middle: one black dot that splits into a grid of outline circles (about 20 to 60 cells). Dots fill black as the
  number grows. A small legend under the grid: a black dot and "= 1x" (or "= £1,000", "= 1 person").
- Bottom: a black rounded pill timeline: a big white label inside ("Day 187") over a thin track with the start and end
  labels ("day 1", "day 365"), quarter ticks, and a white knob that slides along. The track fills white behind it.
- Lots of white space and nothing else: no icons, no gradients, no shadows.

## Any idea

- Compounding (habits, savings, interest, population), growth or decay, odds and ratios ("1 in 8 people"), parts of a
  whole, scale comparisons.
- Compute every number in code from the real formula (1.01 to the power of 365 = 37.78; 0.99 to the power of 365 =
  0.03; £1,000 at 7% for 40 years = 1000 * 1.07 to the power of 40). Never type a result in. Round only for display.
- The timeline drives the number: the value on screen is always the formula at the knob's position.
- Choose what one dot means so the final count fits the grid. If the end number is too big, change the unit (one dot =
  10x, = £10,000) and say so in the legend.
- Add one contrasting second line after the count ("vs 1% worse: 0.03x"), grey words with the number in the accent.
- Timeline units fit the idea: days, years, age, people.

## The story (6 s)

- **0.0 to about 1.25:** title, the starting number ("1.00x"), the single dot big in the middle breathing slightly,
  the pill with the knob at the start.
- **About 1.25 to 1.4:** the dot splits: the grid of outline circles opens out from it, the dot drops into the first
  cell, the legend fades in. A short hold.
- **About 2.0 to 2.7:** the knob slides to the end, the number counts with it, and the dots fill one by one as the
  value passes them (a dot being filled fills like a clock hand). With compounding they crawl at first and pour in at
  the end; that's the point.
- **About 2.5 to 2.7:** the second line fades up under the number as the final number lands.
- **About 2.8 to 6.0:** the dots breathe in a slow wave, the knob grows a little and glows gently.

## Rules

- The number on screen always matches the knob. The filled dots always match the number. Dots never spill past the
  grid.
- Nothing moves without a meaning.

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

`examples/minimal-graphics.html` is a finished example of this style, made for our local frame-by-frame renderer. It loads
fonts (and three.js, if it's 3D) from local paths, so swap those for the CDN and system fonts. Read it for the look,
the timing and the craft level. Don't reuse its subject unless the person asks for it.
