# Rally Club: handoff context

## Goal
A browser tennis game in the spirit of Wii Sports Tennis: doubles, 1 human + 3 CPUs (you and Pip vs Rook and Tess), one game (deuce/advantage). Controlled by body motion through the laptop webcam: forehand, backhand and serve.

## Decisions so far
- **Option B chosen: browser remake** (over running real Wii Sports in Dolphin with a webcam-to-DSU motion bridge).
- **Assets are original.** No Nintendo models, textures, sounds or Mii-style characters, and no lookalike recreations. Characters are built from Three.js primitives, sounds are synthesised with Web Audio, and score calls use the browser's speechSynthesis.
- **Single HTML file** (`index.html`), no build step.
- **Wii-style control model:** players move automatically; the human only times swings.
- **Can't be hosted as a Claude artifact:** the artifact frame blocks camera access. Run it locally in Chrome (file://, or `python3 -m http.server` then http://localhost:8000).

## Stack
- Three.js r128 (cdnjs, global `THREE`)
- MediaPipe Pose legacy `@mediapipe/pose@0.5.1675469404` from jsdelivr, `modelComplexity: 0` (lite), loaded only when camera mode starts
- Web Audio API (all sfx generated), speechSynthesis for the umpire
- Fredoka font (Google Fonts)

## Architecture (all in index.html)
1. **Scene:** synthetic grass court (canvas turf texture: grain, sand specks, brushing bands; green court, darker green surround) with lines, net and posts, ad boards, stepped stands with an instanced crowd that bounces on cheers, umpire chair, sky gradient, directional-light shadows, ball with blob shadow. Camera behind the human at z=+20.6.
2. **Players:** `buildPlayer()` makes a figure with a racket arm group (`yaw` → `pitch`) for swing animation. Team 0 (near, z>0) faces -z. `rside(p)` = world x sign of the racket side. The human's handedness is a setting.
3. **Physics:** fixed step 1/120 s, g = 9.8, bounce restitution 0.7 vertical / 0.8 horizontal, net collision at z=0 (height 0.914 centre to 1.07 at posts).
4. **Shots:** `shoot(player, target, flightTime, opts)` solves the launch velocity to land on a target, raising flight time until the ball clears the net.
5. **Rules (`onBounce`):** serve must land in the diagonal box (fault/double fault); a bounce on the hitter's own side = net; first bounce out = point to receiver; second bounce = point to hitter.
6. **AI:** `planReceive()` simulates the ball forward (`simulate()`) and picks the receiver: front player volley (Pip 45%, Tess 70%) or back player at the post-bounce apex, capped at max(12.6, bounce + 3 m) and never more than 3.5 m behind the baseline, so deep balls get room after the bounce (2026-12-04). The camera eases back (z = max(20.6, you.z + 7.4)) to keep your feet in view. AI leaves balls it predicts are out (92%). `aiHit()` aims at random court targets with an 8% error rate. Bots trigger when the ball crosses their hit z.
   - **CPU level (2026-12-04):** `DIFF` table (easy / normal / hard) chosen in the menu (`settings.diff`). Only opponents (team 1) use it via `lvl(p)`; Pip always plays normal. Knobs: error rate, run speed, front-CPU volley chance, out-ball leave rate, aim width, depth, ball pace.
7. **Human hit (`humanHit`):** window dz = ball.z - player.z in [-2.4, 0.9]. Timing e = (dz+0.5)/1.2 sets direction (early = cross-court pull). Power 1–2.4 from swing speed sets depth and pace. A gesture on the wrong side gives a weak floater.
8. **Serve:** raise a hand (or Space) to toss, ball apex ~2.88 m; swing quality is distance from the apex and sets aim noise; a poor serve can hit the net.
9. **Gesture classifier (`Gest.feed`):** works in shoulder-width units (widest recent shoulder width, relaxing 0.02/s) relative to the hip centre (shoulder centre if hips are hidden), with the racket side fixed by handedness (raw camera image, `sideSign = -hand`), so a backhand shoulder turn doesn't distort it, using the racket-hand wrist (MediaPipe 16 right / 15 left). Only the racket hand is ever tracked; hand knuckle points were tried and dropped as too jittery (2026-12-04). `s` = lateral position toward the racket side, `h` = height above the shoulder line. Velocity is taken over ~140 ms.
   - side (2026-12-04): three zones from the wrist's sideways position. |s| < 0.15 = ready (default), s > 0.35 = forehand, s < -0.35 = backhand; in between keeps the current side. Calls `onSide` -> `you.ready` + the "Racket: ..." readout. In camera mode, ready = two-handed pose (racket arm yaw 1.85 / pitch 0.2, other arm rotation x -1.37, z -h*0.5). Sideways moves never hit.
   - full flat sweep (2026-12-04, Kevin's call): in a rally with no up/forward shot, a mostly sideways move faster than Tsweep = 7 / sensitivity that went from s > 0.7 to s < -0.7 (forehand) or s < -0.7 to s > 0.7 (backhand) within 0.45 s also counts. Trade-off: a big, fast reposition from far side to far side will hit.
   - shot: in a rally, an upward and/or toward-camera move (`upFwd`) faster than Tup = 5 / sensitivity, and at least half the sideways speed. Stroke = direction of the swing (2026-12-04, Kevin's call): dir = (s now - s at swing start) + vs*0.14, where swing start = latest sample within 0.1 of the lowest h+d in the last 0.5 s. dir < -0.1 = forehand (toward the other side, right-to-left for right-handers), dir > 0.1 = backhand, else 'ready'. The side zones below now only drive the pose and readout; a swing from ready has type 'ready' and `humanHit` uses the ball's side (never "Wrong side"). No forehand/backhand cross-lock any more.
   - serve during the toss: recently high (h > 0.9) and moving down and/or toward the camera (MediaPipe z, `d` = depth in front of the shoulders) faster than 0.7·T. Forward only counts while the hand isn't rising (vh < 1), and nothing counts for 250 ms after the toss (`S.tossAt`), because raising the arm reaches forward and used to serve instantly (fixed 2026-12-04)
   - overhead in a rally: recently high (h > 0.9) and fast downward
   - T = 6.5 / sensitivity; 420 ms cooldown; the opposite stroke is locked for 900 ms to avoid follow-through false triggers
   - raising the racket hand above h > 1.1 tosses when serving (the other hand is ignored)
   - out-of-view warning: top-centre bar + camera panel outline after 250 ms with the racket wrist hidden or at the frame edge
10. **HUD:** scoreboard, big messages, timing feedback, forehand/backhand side cue, camera preview with skeleton and toss line, menu with handedness, sensitivity, camera/keyboard modes, pause.
11. **Keyboard fallback:** ← / → swing on that side, Space toss/serve, Shift power, Esc menu.

## Status
- Tested headless with a keyboard bot: serves, returns, volleys, long rallies, scoring, no JS errors.
- **Webcam path untested on a real camera.** Expect to tune T, the history window, the cooldown and the hit window (pose latency ~50–100 ms).

## Next steps / ideas
- Tune the gesture classifier on a real webcam; add a calibration screen (measure the user's swing speed).
- Latency compensation: shift the human hit window later or buffer early swings.
- Best of 3 games / tiebreak.
- Ball trail, crowd ambience variation, smoother character animation.
