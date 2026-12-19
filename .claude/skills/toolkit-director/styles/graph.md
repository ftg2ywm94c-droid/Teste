<!-- The graph style, word for word from the original graph skill. Only the example path changed. -->

# graph: Your numbers as an animated chart

Makes a 6 second looping vertical animation from one line, like "My Instagram views". If the request is vague, pick the most visual version of it and go; don't ask questions first.

## The look

- Canvas 2D, no library. Near-black navy (#0a101c) with a soft dark-red radial glow behind the chart that breathes
  slowly, and darker top and bottom edges.
- A bold white title at the top ("My Instagram views"): one line if it fits, otherwise two lines broken where the
  phrase breaks naturally ("My Instagram" / "views"), and a small grey subtitle with the period ("Nov 2026").
- A few faint horizontal grid lines with grey value labels on the left, a light baseline, grey category labels under
  the bars.
- Three to seven bars with rounded tops, filled with a gradient from pink (#dc4562) at the base to soft coral at the
  top, each with a soft pink glow. The hero bar (the biggest, usually the last) is brighter, pink to orange to warm
  yellow, with a strong orange halo and a soft light band that sweeps up it after it lands.
- Values in bold white above each bar, counting up as the bar grows, fixed-width digits, short form (146K, 1.5M,
  £1,500).
- Optional: one green pill with an up arrow and the change ("13.6x", "+42%") once the hero bar lands.

## Any numbers

- Use the person's numbers exactly, with their labels and their currency or unit. If they gave none, don't ask: use
  clearly made-up numbers and say "example numbers" in the subtitle.
- The axis always starts at zero. The top of the axis is the next round number above the biggest value, with round
  grid steps. Bar heights are exactly proportional to the values.
- Compute the change pill in code from the first value to the last: "x" times when it's more than 2x, otherwise a
  percentage. Show it only when it's true. If the numbers fall, the pill is honest: red with a down arrow.
- More than seven values: group them (by week or month) and say so in the subtitle, or show the last seven.

## The story (6 s)

- **0.0 to about 0.6:** title, axes, the first bar rising from the baseline with its value counting (labels of bars
  that haven't started are dim, and they show no value until they start).
- **About 0.5 to 2.0:** the other bars grow one after another, each starting a little before the last finishes,
  values counting up; the hero bar grows last and slowest and its number lands at about 2.0.
- **About 2.4 to 2.6:** the change pill fades in (no slide).
- **2.6 to 6.0:** the glow breathes, the light band sweeps the hero bar, the halo pulses gently.

## Rules

- At every moment a bar's height and its number agree. Bars grow from the baseline only.
- Nothing overlaps the title; every label stays inside the stage.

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

`examples/graph.html` is a finished example of this style, made for our local frame-by-frame renderer. It loads
fonts (and three.js, if it's 3D) from local paths, so swap those for the CDN and system fonts. Read it for the look,
the timing and the craft level. Don't reuse its subject unless the person asks for it.
