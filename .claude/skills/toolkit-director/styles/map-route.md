<!-- The map-route style, word for word from the original map-route skill. Only the example path changed. -->

# map-route: A 3D map with your route animated

Makes a 6 second looping vertical animation from one line, like "Tower Bridge to St Paul's Cathedral". If the request is vague, pick the most visual version of it and go; don't ask questions first.

## The look

- three.js, a perspective camera looking down at about 45 to 55 degrees over a light-grey 3D city: buildings as
  extruded flat-topped blocks in pale grey with soft shadows, streets as the lighter gaps, parks pale green, water
  pale blue. Soft fog at the far edge.
- The route: a thick blue line (#1a73e8) with a white casing, on top of the streets. The start is a round blue pin
  with a white ring; the end is a red map pin. Small white label pills with dark text next to each pin.
- A white rounded info card at the top: "Start → End" in heavy black type with the arrow in blue, and a small grey
  line under it ("about 2.1 km · 26 min walk").
- Draw the route, pins and labels on a 2D canvas over the 3D view, projecting their 3D points every frame, so they
  stay crisp.

## Any two places

- You can't load live map data in the chat, so build a stylised but geographically faithful map from what you know:
  the two places in their real relative positions and direction (north up, or one fixed angle), the river or coast if
  there is one with its real bends, the main streets the route really uses in their real order, and one or two real
  landmarks in small labels.
- Fill the blocks between the streets with buildings from a seeded random generator, taller near the centre, never
  on water or on the route.
- The route follows the streets: a polyline with the real turns in the real street order, never a straight line or a
  curve through buildings. It crosses water only on a real bridge.
- Distance: measure the drawn polyline in code, scaled to real metres, and check it against the straight-line
  distance between the two places (a walk is usually 1.2 to 1.4 times the straight line). Label it "about". Time at
  5 km/h walking, or 15 km/h by bike and 25 km/h driving in a city if the person asks for those. Compute both in code.
- Far apart places (different towns): show the region instead (coastline, main roads, town dots) and the route along
  the real main roads.
- Real place names are fine. No map-provider logos and no attribution text that isn't true.

## The story (6 s)

- **0.0 to 0.8:** the city at an angle with the whole route area already in view, the card on, the start pin with a
  soft pulse ring, the end place visible across the map. The camera starts one slow pan (about 0.4 to 2.5).
- **About 0.8 to 1.9:** the route draws itself along the streets with a small dot at its head, easing in and out,
  fastest in the middle.
- **About 1.9 to 2.0:** the end pin drops onto its spot and its label lands.
- **2.0 to 6.0:** a gentle drift and slow orbit, the end pin pulses softly.

## Rules

- The line never crosses buildings or water except on a bridge. The card's numbers match the drawn route.
- Pins sit on the ground and stay on their spots as the camera moves.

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

`examples/map-route.html` is a finished example of this style, made for our local frame-by-frame renderer. It loads
fonts (and three.js, if it's 3D) from local paths, so swap those for the CDN and system fonts. Read it for the look,
the timing and the craft level. Don't reuse its subject unless the person asks for it.
