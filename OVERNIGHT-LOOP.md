# Overnight visual loop: Monkey Sports vs Wii Sports Tennis

Adapted from OpenWii's `games/mario-kart/OVERNIGHT-LOOP.md` (pattssun/OpenWii): many small, recorded,
honestly judged passes, each one compared against real footage. Keep the **monkey** characters; match
Wii Sports Tennis in motion, camera, scene and feel, not in character appearance.

## Goal: one full game playthrough

The finish line is **one complete game played start to finish** (serve, rallies, every point, deuce /
advantage if it happens, instant replays, game won) that looks and feels like Wii Sports Tennis in the
videos below. Every pass should make that full game closer to the reference; polishing one stroke in
isolation only counts if it shows up in the full game.

## Source of truth: the YouTube videos

These three videos define "done". Every change must close a gap you can point to in one of them.
Your own taste, memory of the game, or "looks better" is not evidence.

| Ref | Video | Use it for |
|---|---|---|
| **A** | [Wii Sports - Tennis (4:05)](https://www.youtube.com/watch?v=bMnN3m_5X-A) | Main reference: camera framing, court, stadium, crowd, lighting, rally pacing, ball flight, hit/score/replay presentation |
| **B** | [Professional Wii Sports Tennis Players (0:49)](https://www.youtube.com/watch?v=vl4kjeBLrrY) | Fast rallies: stroke timing, footwork, volleys at the net, reactions |
| **C** | [How to do a fast serve in Wii Sports Tennis (0:22)](https://www.youtube.com/watch?v=eI3kD5VnKBc) | Serve: toss height, windup, contact, follow-through, ball speed |

Rules:
- Before changing anything in a pass, write down the **reference timestamps** you compared against
  (e.g. `A 01:14-01:16`). A pass with no timestamps is rejected.
- Extract reference frames once into `evidence/reference/<A|B|C>/` (reuse them; do not re-download
  every pass). Earlier Codex work already has aligned Wii frames under
  `~/Documents/Codex/2026-12-04/read-agents-md-and-readme-md/work/*-reference/`; reuse those first.
- If the videos disagree with this document or with CONTEXT.md, the videos win. Note the conflict.
- If something can't be judged from these videos, it is out of scope. Do not invent it.

## Budget: stop before 85% of the weekly limit (15% left)

Run this before every pass and before every full-game recording:

```sh
python3 scripts/codex-weekly-usage.py --limit 85 --reserve <last pass cost>
```

- It reads your weekly usage from Codex's own session logs. Exit `0` = continue, `2` or `3` = **stop now**.
  Unknown usage also means stop.
- Write the reading at the start and end of every pass in this file. The difference is that pass's
  cost; use it as the next `--reserve` (default 5 for the first pass).
- When it says STOP: finish writing the current pass notes, don't start new work, and end with the
  stop summary (below).

Token-saving rules (the budget is shared with the person's daytime work):
- Look at **small images**: contact sheets of 6-8 frames at about 736x414, not full-size frames or videos.
- Never read `index.html` whole. Search it and read only the functions you change.
- One full-game recording per pass, at the end (low resolution, review it as a contact sheet of key
  moments). Use short targeted captures while iterating.
- Don't re-read this whole file each pass: read the procedure, the budget section and the last pass only.
- Batch the whole regression check (`node`/browser checks) after a group of changes, not after each edit.

## Scope, in priority order

Fix the **most visible gap first**, whatever area it's in. Areas:

1. **Player animation:** strokes, serve, footwork, running, recovery, reactions after points,
   contact timing vs the ball (refs B, C, A).
2. **Look of the scene:** camera position and lens, court colours and lines, stadium, crowd, lighting,
   shadows, glow, haze (ref A).
3. **Game feel:** hit impact, ball trail and speed, camera response, sound timing against the hit,
   score and replay presentation (refs A, B).

Out of scope: gameplay rules, the webcam gesture classifier, AI difficulty, menus. Don't touch them
unless a visual change breaks them.

## Repeatable procedure (one pass)

1. **Budget check.** Run the usage script. Stop if it says STOP.
2. **Baseline.** Record the current build with the deterministic capture (seeded rally, fixed camera,
   736x414; the earlier capture script lives in the Codex work folder `work/rally-review/capture.js`).
   Save it as `evidence/overnight/NN-name/before.*`.
3. **Compare.** Put the before frames next to reference frames at matching moments (serve toss,
   contact, bounce, volley, point end). Write 1-3 concrete differences with timestamps, e.g.
   "A 00:42: Wii camera sits higher and the far baseline fills the upper third; ours is lower."
4. **Pick one or two.** Choose the most conspicuous gap(s). Small, separable changes.
5. **Change.** Edit only what that gap needs. Keep the fallbacks working (models that fail to load,
   file:// mode).
6. **Record again.** Same seed, same camera: `after.*`. Make a before/after/reference contact sheet.
7. **Full game playthrough.** Play one complete game with the keyboard bot (seeded, so it is
   repeatable) to "game won", recording it. Check no console errors, and that serve, rallies, scoring,
   deuce/advantage, replays and the game-end screen all work. Review it as a contact sheet of key
   moments against ref A: first serve, a long rally, a volley, a point won, a replay, game end.
8. **Verdict.** Write `Accept` or `Reject` honestly. Reject if the change isn't visibly closer to the
   reference, if anything broke, or if the frame rate drops noticeably. A rejected pass is reverted
   (`git checkout -- .`), and its notes stay.
9. **Commit accepted passes locally** (`git commit`, message `overnight pass NN: <what>`).
   **Never push.**
10. Write the pass entry below, then go to step 1.

Never trust "no errors" alone. A blank canvas, invisible players or a frozen ball can all happen with
clean logs. Always look at the after frames.

## Stop conditions

Stop when any of these is true, then write the stop summary:
- The usage script says STOP (exit 2 or 3).
- Two passes in a row are rejected for the same gap (needs a human decision).
- The remaining differences need new models or assets you don't have.
- **Goal reached:** a full-game recording that you can't tell apart from ref A at any of the key
  moments, apart from the monkey characters.

**Stop summary:** a link to the latest full-game recording, what changed (accepted passes with before/after sheets), what was rejected and why,
the top 3 remaining gaps with reference timestamps, and the final usage reading.

## Pass log

Template:

```
## Pass NN - <short name>
Usage: start X% -> end Y% (cost Z%)
Reference: A 01:14-01:16, B 00:12
Gap: <what the video shows vs ours>
Change: <what was edited, which functions>
Evidence: evidence/overnight/NN-name/sheet.jpg
Verdict: Accept / Reject - <one honest sentence>
```

<!-- passes go below this line -->

## Pass 01 – Mii player and venue silhouettes

Usage start 26.0% with 5% reserved. The user authorized using Miis for a closer copy before the loop began. Review the Mii presentation while retaining the selectable monkey mode.

Compared A 02:14.10–02:15.55, B approximately 00:21–00:22 and C 00:17.69–00:18.49. On the seeded baseline, both teams have broad ears, a tail and a single pear-shaped torso. The reference players have narrower shirt/pelvis silhouettes, human heads and small, detached racket hands. The monkey signage and additional foreground foliage also differ from A's far wall.

Accept. New installs now start in the existing Mii mode. The before/after sheet shows the hair, separated shirt/pelvis, and exposed racket hand in the same poses as the first pass baseline. Existing theme preferences still load. Full game 4–0 with four replays, volleys, win screen and no captured console errors. The seed did not reach deuce. Median/p95 render submission took 0.5/0.9 ms in the full game. The 144-case ball-flight check passed. Video includes the game effects mix. System-synthesized calls are logged in the metrics and shown on the HUD.

Evidence in [comparison](evidence/overnight/01-character/sheet.jpg), [playthrough](evidence/overnight/01-character/full-game.mp4), and [key moments](evidence/overnight/01-character/playthrough.jpg).
Usage 26.0% → 27.0% (cost 1.0%). Pre-recording gate 27.0% with 5% reserved.

## Pass 02 – Rally HUD visibility

Usage start 27.0% with 1.0% reserved. Compared A 00:43.02 (pre-serve identifiers), A 00:51.61–00:53.30 and 02:14.10–02:15.55 (rally), and B approximately 00:21–00:22. The current score card covers a corner of the court throughout the point. In the reference, score and player identification are shown around the start of play and the main rally view is clear.

Accept. The scoreboard clears during live rallies and replays and returns between points. The upper-left corner now shows the stands and court edge as in A. Full 4–0 game, four replays, visible point and end screens, zero captured console errors. Same seed and shot sequence as pass 01. Deuce/advantage branches and 144 ball flights passed separately.
[Comparison](evidence/overnight/02-rally-hud/sheet.jpg) · [Full game](evidence/overnight/02-rally-hud/full-game.mp4) · [Key moments](evidence/overnight/02-rally-hud/playthrough.jpg).
Usage 27.0% → 28.0% (cost 1.0%). Pre-recording gate 28.0%.

## Pass 03 – Court shadows under the players

Usage start 28.0% with 1.0% reserved. Compared A 02:14.10–02:15.55 and 02:35.75. In the footage, the player casts a distinct shadow to screen-left from the shoes, including when the body leaves the ground. The before capture has a ball marker but no comparable player silhouette on the imported turf. Compare the same shot at the feet and at the net.

Accept. The shadow-receiving surface above the imported grass and corrected sun direction give the running and airborne players a moving silhouette to the left, visible in the rally and replay panels. The baked turf colours are preserved. Targeted p95 submission time measured 1.1 ms both before and after. Full keyboard game finished 4–0 with four replays and zero captured console errors. Deuce, advantage, two-point win and 144 trajectory checks passed.
[Comparison](evidence/overnight/03-shadows/sheet.jpg) · [Full game](evidence/overnight/03-shadows/full-game.mp4) · [Key moments](evidence/overnight/03-shadows/playthrough.jpg).
Usage 28.0% → 28.0% (cost 0.0%). Pre-recording gate 28.0%.

## Pass 04 – Camera framing through a deep return

Usage start 28.0% with the measured 0% reserve. Compared A 02:14.65–02:16.58 with an earlier seven-landmark court fit. Across that return the reference camera's vertical field of view is about 30.4 degrees, camera height is roughly 6.5 m, and downward pitch changes from 18.0 to 20.7 degrees. The game holds a single 17.2-degree tilt while retreating. At a deep intercept this shifts the near baseline and far court together vertically. Preserve the existing smooth player tracking and check the fit against court markings.

Accept. Camera height and lens now use the reference fit, with pitch increasing as the camera backs away from a deep return. Across the saved Wii track, average projected error at seven court landmarks fell from 43.5 to 14.1 pixels at 736×414. The seed still finishes 4–0. The ordinary rally, wide sidelines and end screen remain framed. No console errors or trajectory/scoring regressions.
[Comparison](evidence/overnight/04-camera/sheet.jpg) · [Full game](evidence/overnight/04-camera/full-game.mp4) · [Key moments](evidence/overnight/04-camera/playthrough.jpg).
Usage 28.0% → 28.0% (cost 0.0%). Pre-recording gate 28.0%.

## Pass 05 – Point-ending replay

Usage start 28.0% (reserve 0%). Trace A 00:57.80–01:01.07: point/score from behind the receiver, brief replay identification, then a low oblique sideline view at 00:59.56 before the next serve. The baseline plays the last five simulated seconds at half speed, including the dead ball interval, four times per game. In the baseline's sideline shot the net is virtually edge-on and the players occupy the margins. Test a point-ending excerpt with an angled sideline camera.

Accept. Replay now selects the last strike and landing from the same pose buffer. It starts behind the receiver, then cuts to a three-quarter sideline view. Four replays ran 1.67–1.87 seconds instead of roughly 9.93 seconds each. The full win sequence now takes 83.93 seconds, with the same 4–0 result and no captured console errors. Targeted p95 submission was 1.7 ms before and 1.6 ms after. The procedural fallback reached a rally with the loader intentionally disabled, logging its three expected asset-load failures.
[Comparison](evidence/overnight/05-replay/sheet.jpg) · [Full game](evidence/overnight/05-replay/full-game.mp4) · [Key moments](evidence/overnight/05-replay/playthrough.jpg).
Usage 28.0% → 29.0% (cost 1.0%). Pre-recording gate 29.0%.

## Pass 06 – Score strip and replay identifier

Usage start 29.0% (reserve 1.0%). Compared A 00:43.02, 00:58.03–00:59.56 and 01:01.07. The reference puts the two pairs of faces around the score at the top centre. The score remains readable during the short replay, whose label sits at the lower left. The baseline has a tall team list in the upper-left corner before the serve, no score in replay, and a large centred replay badge.

Accept. Four rendered player portraits now identify the two teams around a compact centred score. Scores stay hidden in live rallies and visible during the replay. The replay identifier moved to the lower left. The three-frame comparison now shows the same hierarchy as the source. The game generated the portrait PNGs from its existing rigs for both themes. Full 4–0 game, no captured console errors, four replays; deuce/advantage and trajectory checks passed.
[Comparison](evidence/overnight/06-score-strip/sheet.jpg) · [Full game](evidence/overnight/06-score-strip/full-game.mp4) · [Key moments](evidence/overnight/06-score-strip/playthrough.jpg).
Usage 29.0% → 29.0% (cost 0.0%). Pre-recording gate 29.0%.

## Pass 07 – Spectator bodies and grandstand colour

Usage start 29.0% (reserve 0%). Compared A 00:52.71 and 00:59.56, including the first row behind the boards. Reference spectators have light sleeves and visible hands at their sides. In the pass 06 replay the front rows read as bright, uninterrupted cones below identical round heads. Test the existing stadium-spectator body asset and the reference's more subdued clothing palette.

Accept. The two replay views show distinct hands and subdued shirt colours across the front row. The full game reached 4–0 with four replays in 83.93 seconds. The 95th-percentile render submission was 0.90 ms. Scoring and 144 landing fixtures passed.
[Comparison](evidence/overnight/07-spectators/sheet.jpg) · [Full game](evidence/overnight/07-spectators/full-game.mp4) · [Key moments](evidence/overnight/07-spectators/playthrough.jpg).
Usage 29.0% → 30.0% (cost 1.0%). Pre-recording gate 30.0%.

## Pass 08 – Clear the view through contact

Usage start 30.0%, reserve 1.0%. Compared A 00:44.48 and 00:52.71 and B 00:21–00:22. The reference keeps the court clear across serve contact and through returns. In our match a large central coaching message overlays the ball just after launch. Keep input feedback accessible while moving it out of the ball path.

Accept. The complete racket and outgoing ball are visible in both after frames. Timing feedback still appears at the lower left and is announced as a status. The recorded match ended 4–0 without errors.
[Comparison](evidence/overnight/08-hit-feedback/sheet.jpg) · [Key moments](evidence/overnight/08-hit-feedback/playthrough.jpg) · [Full game](evidence/overnight/08-hit-feedback/full-game.mp4).
Usage 30.0% → 30.0% (cost 0.0%). Pre-recording gate 30.0%.

## Pass 09 – Net tape, mesh and end panels

Usage start 30.0%, reserve 0.0%. A 00:44.48, 00:52.71 and 00:59.56 show broad light tape, visible mesh and decorated ends. Our hit and replay frames show a thin dark grate with plain green end panels. Compare the bundled net materials on a level top, keeping the same collision height.

Accept. In replay the light centre strap and decorated end panels are now readable, including on the far post. The top is level and meets the same gameplay collision height as the generated net. The 4–0 recording includes all four replays without errors.
[Comparison](evidence/overnight/09-net/sheet.jpg) · [Key moments](evidence/overnight/09-net/playthrough.jpg) · [Full game](evidence/overnight/09-net/full-game.mp4).
Usage 30.0% → 30.0% (cost 0.0%). Pre-recording gate 30.0%.

## Pass 10 – Team racket finish

Usage start 30.0%, reserve 0.0%. Compare A 00:44.48 (blue near-side player racket) and 00:59.56 (silver opponents' frames) and B 00:21–00:22. The current asset applies the same dark navy finish to every player's equipment.

Accept. In the side replay, the far team's racket has a lighter silver rim like the reference. Its grip stays dark and the player's blue racket remains identifiable at the baseline. The full 4–0 game completed without errors.
[Comparison](evidence/overnight/10-rackets/sheet.jpg) · [Key moments](evidence/overnight/10-rackets/playthrough.jpg) · [Full game](evidence/overnight/10-rackets/full-game.mp4).
Usage 30.0% → 30.0% (cost 0.0%). Pre-recording gate 30.0%.

## Pass 11 – Track the decisive bounce in replay

Usage start 30.0%, reserve 0.0%. A 00:59.56–01:00.16 keeps the ball and both defenders in the frame beyond the net. Our corresponding sideline shot is aimed across the front player and the net, with the ball leaving frame. Test a position outside the opposite sideline and keep the ball in the central region of the shot.

Reject. Moving the camera across the net and tracking the ball exposed both defenders, but the decisive ball became smaller against the crowd and the net still occupied the foreground. The last frames of the first two replays make this particularly clear. Reverted the camera experiment. Full game 4–0, four replays, no errors.
[Comparison](evidence/overnight/11-replay-ball/sheet.jpg) · [Two landings](evidence/overnight/11-replay-ball/landings.jpg) · [Trial recording](evidence/overnight/11-replay-ball/full-game.mp4).
Usage 30.0% → 30.0% (cost 0.0%). Pre-recording gate 30.0%.

## Pass 12 – Frame the ball at its actual landing position

Usage start 30.0%, reserve 0.0%. A 00:59.56–01:00.16 shows a relatively large ball outlined against the court, with defenders on either side. Pass 11 lost the ball against the seating. Try a closer, elevated angle from the same side as the winning bounce, looking down the baseline. Judge both ball visibility and the reference composition at two different points.

Accept. A timestamp diagnostic found the old replay picked a frame with the ball 2.13 m high and on the wrong half for point one. The new replay reads actual sample times and the scored bounce location. The ball now finishes against turf, with the landing lines and nearest defender readable in points two, three and four. The first close-up clips a defender at the left edge. The complete match reached 4–2, six replays, 107.4 seconds, p95 render submission 1.0 ms and no errors. The seed was identical but match events after replay diverged. The same endpoint index across recordings does not guarantee the same shot.
[Comparison](evidence/overnight/12-replay-close/sheet.jpg) · [First four landings](evidence/overnight/12-replay-close/landings.jpg) · [Key moments](evidence/overnight/12-replay-close/playthrough.jpg) · [Full game](evidence/overnight/12-replay-close/full-game.mp4).
Usage 30.0% → 30.0% (cost 0.0%). Pre-recording gate 30.0%.

## Pass 13 – Ball shading during flight

Usage start 31.0%, reserve 0.0%. C 00:17.69–00:17.99 isolates the tossed ball. A 00:52.71 and 00:59.56 show its bright upper side and darker amber edge at gameplay scale. Our imported ball has an unlit material. Test whether a directional light on the existing felt improves depth and visibility as the seams rotate.

Reject. The ball gained roundness, but the same serve frame now has a lemon-yellow hotspot and an olive underside. C shows an orange cap divided by a pale seam, and those features are still unreadable in the game. At rally scale the alteration has little benefit. Reverted the material. Complete 4–2 game, six replays and no errors.
[Comparison](evidence/overnight/13-ball-light/sheet.jpg) · [Enlarged toss](evidence/overnight/13-ball-light/toss.jpg) · [Trial recording](evidence/overnight/13-ball-light/full-game.mp4).
Usage 31.0% → 31.0% (cost 0.0%). Pre-recording gate 31.0%.

## Pass 14 – Ball felt and seam in motion

Usage start 31.0%, reserve 0.0%. C 00:17.69–00:17.99 and A 00:52.71, 00:59.56 show separate amber and yellow felt panels. The packaged ball has a 256×128 two-colour felt atlas that the game replaces with a 64×32 repaint. Test the model's embedded atlas on the existing geometry, looking for a readable seam at toss and gameplay scale.

Reject. At the gameplay toss frame the original atlas renders red-brown over nearly the entire visible hemisphere. The reference is predominantly light yellow with a narrow orange cap. At full-game scale the darker ball is harder to follow against the crowd. Reverted. The last trial ended 4–2 with six replays and zero captured errors.
[Comparison](evidence/overnight/14-ball-atlas/sheet.jpg) · [Enlarged toss](evidence/overnight/14-ball-atlas/toss.jpg) · [Trial recording](evidence/overnight/14-ball-atlas/full-game.mp4).
Usage 31.0% → 31.0% (cost 0.0%). Pre-recording gate 31.0%.

## Stop summary

Stopped under the two-consecutive-rejections condition. Passes 13 and 14 both failed to reproduce the reference ball's two-tone appearance at gameplay scale. No further pass started. Final weekly usage was 31.0%, below the 70% ceiling.

[Latest accepted full game](evidence/overnight/12-replay-close/full-game.mp4) · [Six key moments](evidence/overnight/12-replay-close/playthrough.jpg) · [Last experimental recording](evidence/overnight/14-ball-atlas/full-game.mp4). The accepted match finished 4–2 in 107.4 seconds, with six replays and no captured errors. Separate regression checks covered deuce, both advantages, return to deuce, two-point victory and 144 ball-flight fixtures. The MP4 includes game effects. OS-synthesized speech is logged separately. Contact sheets and recordings are local evidence.

Eleven accepted, three rejected. Accepted before/after sheets:

- [01 Mii default, selectable Monkey mode](evidence/overnight/01-character/sheet.jpg)
- [02 Rally score visibility](evidence/overnight/02-rally-hud/sheet.jpg)
- [03 Court shadows](evidence/overnight/03-shadows/sheet.jpg)
- [04 Lens and court framing](evidence/overnight/04-camera/sheet.jpg)
- [05 Point-ending replay duration](evidence/overnight/05-replay/sheet.jpg)
- [06 Score portraits and replay label](evidence/overnight/06-score-strip/sheet.jpg)
- [07 Spectator silhouettes and clothing](evidence/overnight/07-spectators/sheet.jpg)
- [08 Clear court at contact](evidence/overnight/08-hit-feedback/sheet.jpg)
- [09 Level net, tape and posts](evidence/overnight/09-net/sheet.jpg)
- [10 Opponent racket finish](evidence/overnight/10-rackets/sheet.jpg)
- [12 Bounce timing and replay framing](evidence/overnight/12-replay-close/landings.jpg)

Rejected [11 sideline tracking](evidence/overnight/11-replay-ball/landings.jpg) because the ball receded into the stands. Rejected [13 directional felt](evidence/overnight/13-ball-light/toss.jpg) and [14 the embedded atlas](evidence/overnight/14-ball-atlas/toss.jpg) for the ball visibility issues above.

Three visible differences remain particularly clear:

1. C 00:17.69–00:17.99. The toss should show a light panel with a curved seam and orange cap. The accepted match often shows one yellow disc.
2. A 00:59.56–01:00.16. The original sideline replay keeps both defenders around the landing. Our first replay can crop the nearer defender while tracking the bounce.
3. A 00:44.48 and 00:59.56. The original front row reads as individual faces and shirts against an open stand. Repeated heads and roof supports still dominate ours, particularly at the side angle.

The last accepted game-code commit is c50a1e2. All commits are local.

## Animation, faces and serve follow-up — 6 December

The final 60 fps keyboard match reached game won at 5–3 after deuce, with eight replays, 10,362 frames and no captured runtime errors. [Full game](evidence/overnight/volley-faces-dives-serves/final-game.mp4) · [Key moments](evidence/overnight/volley-faces-dives-serves/final-game.jpg).

- Pip, A 00:54–00:56. At 52.05 s in the existing seeded match, the prior volley still owned the wrist until the next hit. The accepted Blender-weighted transition leads into the next predicted intercept. The world-space string centre moved 0.045 m across contact versus 0.648 m before. The original and repaired 4–1 matches have identical shot and score timelines. An initial blend still moved 0.45 m during preparation and was revised before committing. [Wii, game and Blender comparison](evidence/overnight/volley-faces-dives-serves/volley/volley-comparison.mp4).
- Faces, A 00:43 and 00:59.56. Two accepted passes differentiate eyes, brows and expressions, then add Pip's glasses and Tess's lip colour. The menu score portraits were rendered from the same posed heads. [Portrait comparison](evidence/overnight/volley-faces-dives-serves/faces/final.jpg).
- Wide shots, A 02:34.88–02:37.01. Backhand and forehand use mirrored reaching, airborne extension and landing with the same dominant hand. The full-game check naturally produced five wide forehands and one wide backhand, each with one landing puff. A render with the effect disabled confirmed that the puff was visible on court. [Both wings, front and back](evidence/overnight/volley-faces-dives-serves/dives/front-back.mp4) · [Landing detail](evidence/overnight/volley-faces-dives-serves/dives/landing.jpg).
- Fast serves, C 00:17.69–00:18.79. The game grades the swing input within 50 ms of the apex. Four apex serves averaged 29.27 m/s horizontally, compared with 19.06 m/s for four early serves at the same input power. [Contact-aligned comparison](evidence/overnight/volley-faces-dives-serves/serves/comparison.mp4).

Stopped after verifying the requested changes together. Weekly usage went from 32% to 34%. The first fast-serve preflight used reserve 0 before the preceding pass's one-point cost was carried over. The corrected reserve-1 check passed before recording. All changes are local. Keyboard replay cannot establish physical webcam latency. Source footage does not establish the exact apex tolerance, a matching wide backhand was inferred by mirroring the forehand, and individual face choices are adaptations.

## Pass 15 – Opening fast serve in the new Short
Reference _TjoY5VyTKk 00:00.55–00:01.05. The opening strike shows pale yellow overlapping afterimages. Replaced the long cone with four fading ball-sized exposures along the recorded path. The first apex serve landed four game frames sooner (21 vs 25 at 60 fps), at a measured 52.88 vs 44.43 m/s. The seeded 4–2 game reached the win screen without captured errors. Accept the shorter translucent trail and quicker first bounce. The compressed footage does not support pixel identity.
[Frames](evidence/overnight/15-short-serve/sheet.jpg) · [Full game](evidence/overnight/15-short-serve/full-game.mp4).
Pass 15 weekly usage 36% → 36% (cost 0). Both preflights passed.

## Pass 16 – Facial marks, profiles and hairlines
Usage 36% → 38% (37% at pre-recording gate). Compared A 00:22.247, 00:38.250 and 00:42.950. Two independent reviewers assessed three successive revisions. Fixed the exposed scalp in the first Elisa render, corrected the lower face registration, reshaped the fringes, and reduced skin highlights. The two blue slots correspond to Mike in this recording, with Sarah and Elisa across the net. Each head retains the gameplay rig. HUD portraits are rendered from the revised game models. Accept after the seeded 4–2 match with six replays and zero captured errors. Mean frontal feature correlation improved from .156 to .756. Held-out three-quarter review still shows a cheek seam on Sarah. Different original Wii captures of Mike scored .867. The 98% target remains unverified.
[Faces](evidence/overnight/16-faces/sheet.jpg) · [Independent measurements](evidence/overnight/16-faces/reviews.md) · [Match](evidence/overnight/16-faces/full-game.mp4).

## Pass 17 – Sarah’s cheek under rotation
Usage 38% → 38%. Compared A 00:38.250 and 00:42.950. Replaced the continuous oval with feathered regions for eyes, nose and lips. Accept for the three-quarter view: the pale arc from eye to jaw disappears without altering the silhouette. The independent frontal feature correlation for Sarah changes from .772 to .751; the two blue portraits are .750 and Elisa .752. The 4–2 full game finished cleanly. Further verification of 98% likeness needs higher-resolution, multi-angle references of these same faces in matched lighting.
[Before and after](evidence/overnight/17-cheeks/sheet.jpg) · [Game](evidence/overnight/17-cheeks/full-game.mp4).

## Pass 18 – Stand lighting, gallery and spectators
Usage 38% → 38%. Compared A 00:52.712 and 00:59.557. The sampled baseline board moved from RGB (39,71,36) to (74,105,72), against the shaded reference (70,101,69). Subdued the high-contrast polygon pattern in the upper gallery, narrowed the hedge crowns and added facial features to the instanced crowd. An independent reviewer accepted the baseline and found the sideline still too dark by roughly 8–15 levels. The 60 fps full game reached 4–2, six replays, no captured errors.
[Comparison](evidence/overnight/18-stands/sheet.jpg) · [Full game](evidence/overnight/18-stands/full-game.mp4).

## Pass 19 – Courtside gallery windows and first row
Usage 38% → 39%. A 00:52.712 and 00:59.557–01:01.065. Recessed gallery windows now grade from blue-gray at the eave to a light reflection above the warm sill. Lowered the front row slightly behind the board and broke up the repeated complexion pattern. The paired rings seen in the original replay stay at the same screen coordinates during the camera cut; they belong to the HUD. Accepted after the complete 4–2 match, six replays and no captured errors. The upper-tier spacing and roof framing still differ.
[Stand comparison](evidence/overnight/19-gallery/sheet.jpg) · [Match](evidence/overnight/19-gallery/full-game.mp4).

## Pass 20 – Trail exposure detail
Usage 39% → 39%. The magnified opening Short at 00:00.633 reveals a defined interior and two distinguishable afterimages behind the ball. The first trail revision was too faint in a ball-centred crop. Three feathered discs now follow the ball history with measured spacing and progressively lower opacity. The full game completed 4–2 with three fast serves at 52.78–53.09 m/s and three ordinary serves at 18.44–19.15 m/s. Accept for improved trail readability. Compressed video, differing cameras and ball textures limit an exact visual comparison.
[Ball detail](evidence/overnight/20-serve-exposures/sheet.jpg) · [60 fps comparison](evidence/overnight/20-serve-exposures/serve-comparison.mp4) · [Match](evidence/overnight/20-serve-exposures/full-game.mp4).

## Pass 21 – Front row and distant seating
Usage 39% → 39%. A 00:52.712 and 00:58.958 show one identifiable row of 3D spectators below the more distant banks of pastel seats. Removed the four additional rows of identical dark heads above the windows. Softened the distant seat paint, added eyebrows, glasses and different mouths to the facemap, and varied the hairlines. At A 00:59.557 the revised gallery has the open blue-gray bays and warm sill. The complete game finished 4–2 with six replays and zero captured errors. Accept. Spectators still read in profile towards the near end of the bench.
[Gallery](evidence/overnight/21-crowd/sheet.jpg) · [Match](evidence/overnight/21-crowd/full-game.mp4).

## Pass 22 – Spectator orientation in replay
Usage 39% → 40%. Compared A 00:52.712 and 00:59.557. Each spectator was oriented to the same centre point, presenting almost a profile to the replay camera. Turned the front row towards the court across from its own seats and strengthened the eye and mouth marks. The 4–2 match and six replays finished cleanly. Accept the more readable front row. Head silhouettes still read as spherical caps in the near replay.
[Comparison](evidence/overnight/22-front-row/sheet.jpg) · [Match](evidence/overnight/22-front-row/full-game.mp4).

## Pass 23 – Readable gallery heads from both cameras
Usage 40% → 40%. A 00:58.958–00:59.860. Rendered eight directions for six gallery heads using the revised game models, then sampled neighboring views as the camera moved. Accepted after independent replay review. Faces remain visible above the sill; the upper seat pattern and front row read separately. Monkey spectators retain their modeled heads. The local 60 fps recording reached 4–2 with six replays and zero captured errors; p95 frame submission 0.7 ms.
[Venue comparison](evidence/overnight/23-gallery-heads/sheet.jpg) · [Game](evidence/overnight/23-gallery-heads/full-game.mp4).

## Stop summary – fast serve, Mii faces and venue
Nine locally accepted passes (15–23). Final weekly reading 40%, limit 70%. The [final full game](evidence/overnight/23-gallery-heads/full-game.mp4) runs 107.42 s, 6,445 frames at 60 fps. [Key moments](evidence/overnight/23-gallery-heads/playthrough.jpg). Independent regressions covered deuce and advantages and 144 flight fixtures. All four Monkey portrait renders matched their pre-pass pixels.

The first Elisa render exposed the scalp and was rejected before acceptance; a second lower-face mapping scored worse for Sarah and was revised. At trail-detail scale the initial ghost material also proved too faint. Accepted changes are documented above with source times and before/after sheets.

The remaining fidelity limits are the original facial profiles (A 00:22.247, 00:38.250 and 00:42.950; 98% unsupported by source resolution and cross-view variation), the trail's exact opacity at other angles (Short 00:00.55–00:01.05), and upper gallery shading and spectator body variety outside the close replay crop (A 00:59.557). The current references support comparison of these features but cannot establish exact identity across views. [Final faces](evidence/overnight/17-cheeks/final-faces.jpg) · [Fast serve next to the Short](evidence/overnight/23-gallery-heads/serve-comparison.mp4).

## Pass 24 – Mii eyes from the original frames
Usage 40% → 41%. A 00:22.247 and 00:42.950. Registered eye pixels from the 1920×1080 source video to the existing head UVs. Kept each role's lash line, pupil and sclera; reduced secondary lighting over the eye ink. Rejected the original cached comparison after the rendered image hashes matched. An independent review of a fresh capture located the Sarah and Elisa pupil offsets; corrected against the source. Accepted after a 4–2 game and six replays with zero captured errors. New portrait assets use the same model. The screenshot dimensions include the original video’s own upscaling.
[Wii / before / after](evidence/overnight/24-eyes/sheet.jpg) · [Match](evidence/overnight/24-eyes/full-game.mp4).

## Pass 25 – Playable lobs and slices
Usage 41% → 42%. Compared A 02:13–02:19 for the contrast between baseline and angled returns. Added keyboard and camera swing choices for a high deep lob and a short backspin slice; CPU selection depends on court position. Launch, predicted bounce and live bounce share the same shape. The recorded 4–1 game mixed 24 drives, 20 slices and 13 lobs. Median first-bounce prediction: lob 1.43 s and 4.51 m peak, drive .82 s and 1.84 m peak, slice .78 s and .57 m rebound height. These are measured in-game values. All 144 existing ball-flight fixtures passed.
[Game](evidence/overnight/25-shot-variety/full-game.mp4) · [Key moments](evidence/overnight/25-shot-variety/playthrough.jpg).

## Pass 26 – Post-point notes and animated scribbles
Usage 42% → 42%. A 00:57.50–00:59.25. Extracted a blue note and four moving scribble frames; anchored two staggered floating notes to each winner and the moving scribble to both losing players. Spread the notes apart after a first capture showed their outlines touching. Added a synthesized two-tone point cue. Symbols clear at the replay cut. Accepted after the full 4–1 game with all five replays, zero captured runtime errors, and both teams winning points.
[Reference and game](evidence/overnight/26-point-reactions/sheet.jpg) · [Both reactions with audio](evidence/overnight/26-point-reactions/reactions.mp4).

## Stop summary – eyes, return variety and reactions
Three accepted passes across the two requested loops. Local changes only. Weekly usage 40% → 42%, below the 70% ceiling. The 60 fps [complete match](evidence/overnight/26-point-reactions/full-game.mp4) lasts 92.45 seconds. [Three returns aligned at contact](evidence/overnight/25-shot-variety/returns.mp4) includes a tracking line in the review only. [Eye comparison](evidence/overnight/24-eyes/sheet.jpg). A stale eye comparison was discarded; Sarah and Elisa pupil registration and post-point note spacing were corrected before acceptance.

Remaining limits: the actual Wii raster and game lighting limit eye detail across camera angles (A 00:22.247/00:42.950); exact lob and slice physics are gameplay choices rather than measured reconstructions (A 02:13–02:19); point audio is synthesized, and a distant symbol may pass under the score strip like the reference (A 00:58.140). Full-game testing used keyboard controls. The physical webcam gesture path has not been play-tested.

## Pass 27 – Player face textures and court lighting
Usage 44% → 44%. Compared A 00:22.247 and 00:42.950 and the local Matt model as requested. Replaced three emissive portrait projections with 1024-square drawn colour maps and lit materials on individual tennis rigs. A first render exposed bands around the cheeks. Smoothed the traced skull profiles and raised the hairline before accepting. Shared moving-light capture shows all four models respond to the light; the full 60 fps game finished 4–1, five replays, zero captured errors.
[Before and after](evidence/overnight/27-face-material/comparison.jpg) · [Moving light](evidence/overnight/27-face-material/lighting.mp4) · [Game](evidence/overnight/27-face-material/full-game.mp4).

## Pass 28 – Facial relief under moving light
Usage 44% → 44%. A 00:22.247 and 00:42.950 and the same lighting sweep as pass 27. Individually shaped the nose bridges, tips and wings, added upper-lid relief and restored lower-lip definition. The three-quarter view shows a moving highlight on the bridge and a shadow below the tip. Accept. The complete 4–1 game reached the win screen with five replays and zero captured errors. The p95 frame-submission time was 0.8 ms in both passes.
[Faces against footage](evidence/overnight/28-face-relief/reference-comparison.jpg) · [Moving light](evidence/overnight/28-face-relief/lighting.mp4) · [Game](evidence/overnight/28-face-relief/full-game.mp4).

## Stop summary – face textures and lighting
The requested texture and lighting consistency check passed. All four exported heads use 1024 × 1024 base-colour textures, 0.38 diffuse RGB factors and 0.5 emissive RGB factors. Moving the same light across the four models verifies that cheek and nose shading follows it. Two local passes accepted; the first sharp render with banded cheeks was revised before acceptance. Weekly usage closed at 44%. Remaining likeness differences in A 00:22.247 and 00:42.950 include the shape of Pip’s upper lids, Tess’s bob and the depth of Rook’s fringe. The source portraits constrain these silhouettes more reliably from the front than in profile.

## Pass 29 – Opening lineup, flyover and first serve

Compared CFgqSekt-SA 00:38–00:48 against a deterministic opening with Matt and the three approved guest heads. Weekly usage 46% → 55%. The original camera changes from a lineup to a moving court view. The old build had different court grain, camera poses, player kit, name cards and server presentation. Implemented the lineup/reveal, recorded camera path, textured grass/runoff, roster cards and revised service carry. Preserved actual player names, skill setting and input-controlled service. Review scores are scoped visual judgements, not percentages of identical pixels.

Court and cards each passed at 96.4/100. The full-window Mii review scored 89.9, primarily because the net players and server recover on different paths. The stadium still scored 94.9 on the previous iteration. Accepted the gameplay checkpoint as a visible improvement. The four-way target remains open. The keyboard playthrough reached 4–1 in 5,997 frames, 99.95 s, with five completed replays, 66 measured contacts, one wide return and zero captured errors.

[Ten-second comparison](evidence/overnight/29-opening/checkpoint-comparison.mp4) · [Reference / before / current](evidence/overnight/29-opening/checkpoint.jpg) · [Full regression](evidence/overnight/29-opening/checkpoint-game.mp4) · [Court](evidence/overnight/29-opening/court-review.md) · [Player descriptions](evidence/overnight/29-opening/descriptions-review.md) · [Mii motion](evidence/overnight/29-opening/mii-checkpoint.md)

## Pass 30 – Spectator materials and Mii movement through the first return

Compared CFgqSekt-SA 00:38–00:48. Weekly usage 55% → 60%. Registered the backcourt runner and both net players to the painted court through the first return. Replaced the server's instant reversal with a planted turn and made the net players cover their own lanes in response to the serve bounce. The first return aims into the opening away from the net partner. The revised server X at three sampled frames was +1.33, +0.12 and +1.16 m versus approximately +1.4, +0.16 and +1.0 m in the source.

Baked the serve shoulder motion on Matt's rig in Blender and checked jump height, airborne finish, trailing shoe and return preparation in the game. Corrected the shirt back lighting, racket silhouette and upcourt shadow. The full-size lineup now dissolves over the actual players. Rejected the shrinking portrait transition, an early return test that relied on a flag cleared at the bounce, and a gallery test that displayed two missing heads. Validated the eight-style, eight-angle spectator asset in the final game capture.

## Stop summary – ten-second Mii opening

The four independent category reviews each cleared 95/100 on the requested excerpt. Court 96.4, Mii descriptions 97.2, background materials 95.13 and Mii presentation 95.1. The original plays on the left in the comparison. The game supplied 600 distinct rendered frames; the reference keeps its native cadence. Original player identities and the menu/controller selection flow are outside the comparison. The largest motion residual is the racket path from the top of the serve through the left cheek and its angle entering the first return. Front-row spectator gaze, recessed windows and fine baseline paint also differ.

The final seeded keyboard playthrough finished 4–0 with four completed replays, 56 contacts, and zero captured runtime errors in 5,507 frames. It exercised regular groundstrokes, volleys and a wide return. Webcam controls were not tested. The weekly reading moved from 46% to 60% across the two passes. Both passes were accepted locally.

[Ten-second 60 fps comparison](evidence/overnight/29-opening/opening-comparison.mp4) · [Reference, before and after](evidence/overnight/29-opening/final-comparison.jpg) · [Four reviews](evidence/overnight/29-opening/final-review.md) · [Mii motion detail](evidence/overnight/29-opening/mii-final.md) · [Blender shoulder study](evidence/overnight/29-opening/blender-shoulder-study.jpg) · [Full regression](evidence/overnight/29-opening/full-game.mp4).

## Pass 31 – Missing setup controls, off-ball reactions and flyover materials

Weekly usage 60% → 67%. Compared CFgqSekt-SA 00:38–00:48 throughout. The previous review omitted playable setup, the edge scoreboard and several off-court surfaces. A second review registered eleven background material groups, including the roof and spectator pit during the camera orbit. The venue improved from 88.07 to 96.03 under this expanded rubric; the exposed canopy improved from 44.7 to 99.4. The court grade is 98.1, excluding unverified colour credit for the revised runoff asset. Flyover line displacement fell from about 10 px to 3–4 px at the two flagged frames in the 736 px render.

The opening now waits for actual input. Players can place Matt at the net or baseline, return to Main Menu or start a single game. Best of 3 and Best of 5 are deliberately disabled. After the serve, the human controls Matt in the selected position. Both choices were tested. In the net test Matt volleyed using keyboard input on frame 1253. Reworked the team score heads, edge panels, question glyphs, ID outlines, setup transition and advance server arrow. Fixed an offline audio capture error and stale setup overlay capture. Final setup is 97/100; descriptions and live HUD each score 97.5. The card and control fades and marker outline still differ.

The Blender wrist study, off-ball turns, corrected grip and racket materials improve the motion. The independently scored motion candidate reached 97.3 before integrating the new camera. Remaining visual differences include the first airborne wrist rotation and rear ankle spacing. The source actors' identities are excluded in favour of the approved four players.

## Stop summary – 98-point review

The budget guard returned exit 2 at 67%, with a 5-point reserve against the 70% ceiling. Work stopped before a second full-game recording. The integrated revision was tested through both setups, a player-controlled net volley, and all 600 frames of the final ten-second excerpt with zero captured errors. The earlier full regression in this pass reached 4–0. The review remains below the 98 target in multiple categories. Changes were kept locally.

[Final ten-second recording](evidence/overnight/31-missing-elements/positions-comparison.mp4) · [Opening controls](evidence/overnight/31-missing-elements/positions.jpg) · [Background comparison](evidence/overnight/31-missing-elements/background-review.jpg) · [Mii review](evidence/overnight/31-missing-elements/mii-review.md) · [Court review](evidence/overnight/31-missing-elements/court-review.md) · [Earlier full regression](evidence/overnight/31-missing-elements/full-game.mp4).

## Pass 32 – Playable opening and service camera

Weekly usage 67% → 74%, cost 7 points. Compared CFgqSekt-SA 00:38–00:48. The camera now holds through contact and moves in with the first return. Mean court displacement after impact fell from 8.55 to 2.87 px at 736×414. Blender-guided ankle, wrist and receiving poses reduced the far receiver's tracking error from 9.32 to 3.78 px. The revised lineup controls, nameplates and score panels earned 98.1 for playable setup, 98.2 for descriptions and 98.3 for the HUD. Court and Mii presentation each scored 98.1. The requested four guest identities were retained.

Ledge placement, front-row seating and material-space lighting raised the fixed eleven-region venue score from 95.77 to 96.90 with the HUD present, or 97.35 with seats clear. An independently registered moving view at 00:47.58 rose from 95.75 to 96.44. Front-row silhouettes and recessed glass still differ. Full keyboard game 4–0, 56 measured contacts, four completed replays and zero runtime errors. The alternate net formation also finished 6–4 on the preceding checkpoint. Left-hand controls were separately exercised. An exaggerated racket recovery was rejected for showing above the crown.

[Ten-second comparison](evidence/overnight/32-opening/opening-comparison.mp4) · [Full match](evidence/overnight/32-opening/full-game.mp4) · [Venue review](evidence/overnight/32-opening/pass32-integrated.md) · [Blender study](evidence/overnight/32-opening/blender-front-back.mp4).

## Pass 33 – Crowd gaze, reflections and mirrored service

Weekly usage 74% → 75%, cost one point. At CFgqSekt-SA 00:45.23 and 00:47.58 the audience follows the receiver through the hit. Lowered the left row behind the rail and varied posture and head light; changed the turning target to follow play across the net. The left crowd reached 94.2 from 93.4; the right fell to 95.5 from 96.7 despite the closer gaze. Revised material lighting improved moving right glazing from 94.9 to 96.3. The combined fixed venue rubric reached 96.92 and the moving view reached 96.65. The incoming return is three pixels closer to its reference baseline at 00:47.98. Corrected the left-handed rig's use of reflected rotation axes on Matt and Pip; six sampled right-handed poses were pixel-identical. Full seeded match 4–0, 56 measured contacts and four replays, zero reported errors.

[Opening comparison](evidence/overnight/33-stands/opening-comparison.mp4) · [Full game](evidence/overnight/33-stands/full-game.mp4) · [Spectator comparison](evidence/overnight/33-stands/crowd-review.jpg).

## Pass 34 – Score lamps, return cue and spectator materials

Weekly usage 75% → 77%, cost two points. CFgqSekt-SA 00:38–00:48. A fresh literal audit uncovered one missing score lamp on each side; the pair now shows the actual won game and resets correctly. The first incoming ball briefly showed “Backhand” before the eventual forehand. The cue now follows the planned stroke close to impact. The lowered, courtward racket recovery clears the back of Matt's head. The revised return camera places the baseline within 0–3 px across the five sampled contact/return frames. Court/camera 98.3, adapted live HUD 98.4.

Changed the material response on the canopy, seating and glass, registered the physical right gallery roof, and retained original light coordinates on the raised vertices. Relative to the otherwise identical control this cut right roof and upper seat RGB error by 22% across ten views. Eight azimuths of each front-row guest use separate hair and skin shading plus shirt palettes. At 00:47.58 their left and right head-color scores improved from 87.45 and 93.69 to 93.43 and 98.33, respectively. A stronger crown highlight was rejected after four comparisons worsened. The full eleven-region venue grade remains 96.86 (97.30 with HUD clear). The independently aligned moving view reached 96.94. A 4–0 game completed with four replays and zero runtime errors.

[Ten-second 60 fps comparison](evidence/overnight/34-venue/opening-comparison.mp4) · [Full match](evidence/overnight/34-venue/full-game.mp4) · [Crowd](evidence/overnight/34-venue/spectators.jpg) · [Score rings](evidence/overnight/34-venue/rings-final.jpg) · [Court](evidence/overnight/34-venue/court.jpg).

## Pass 35 – Gallery finish, walkway light and spectator tracking

Weekly usage 77% → 81%, cost four points. Compared CFgqSekt-SA 00:42.62, 00:45.23 and 00:47.58, then graded the entire requested excerpt. The glass and upper seats now carry separate sunlit and shaded finishes on the actual meshes. Calibrated the grass and walkway across ten held-out angles. The left pit improved from 96.4 to 98.0, and the five-region flyover mean from 97.96 to 98.28. Three front-row spectators now follow the ball independently. The left row improved from 93.30 to 96.24 at 00:47.58; the right remained at 97.78. Rejected a paler head palette and restarted the full test before the first point. Integrated match 4–0, 56 measured contacts, four replays, zero reported errors. The background's fixed score reached 97.02 (HUD-clear 97.50); moving-view score 97.05. Mii presentation 98.1, court and camera 98.3, setup 98.1, descriptions 98.2 and live HUD 98.4.

[Ten-second comparison](evidence/overnight/35-gallery/opening-comparison.mp4) · [Full game](evidence/overnight/35-gallery/full-game.mp4) · [Spectator close-ups](evidence/overnight/35-gallery/spectators.jpg) · [Racket and feet](evidence/overnight/35-gallery/serve-contact.jpg) · [Review](evidence/overnight/35-gallery/review.md).

## Stop summary – 15% weekly reserve

The guard returned exit 2 before pass 36. Weekly usage is 81%, leaving 19%. Reserving the last pass's four points reaches the user's 85% ceiling. Passes 32–35 were accepted locally. No push.

The remaining visible gaps are the racket inclination and trailing heel at 00:46.30–00:46.37, the upper gallery seat texture and recessed glass around 00:45.23, and some individual hair silhouettes in the far-left row at 00:47.58. The venue remains under the 98-point target. Scores are scoped to the ten-second adaptation and retain the four selected player identities. The final regression used keyboard autoplay. Its 91.78-second match and 600-frame side-by-side are linked above.

## Pass 36 – Groundstroke stance and free leg

Weekly usage 86% to 87%. Accept. The independent review aligned the near forehand at CFgqSekt-SA 62.696 s to game frame 665. Contact shoe separation grew from about 11 to 30 pixels. The raised shoe still overshoots vertically in the follow-through. Blender hip rotation is mirrored for the opposite stroke. The seeded game ended 4–0 with 78 contacts, four replays and identical point and shot timing. [Three-way comparison](evidence/overnight/36-rally-feet/footwork.mp4).

## Pass 37 – Foot height and support width

Weekly usage 87% to 88%. Accept. At impact the shoe span reached about 39 px versus 30 px in pass 36. Six frames later the free shoe was 27–29 px above the support shoe, down from 36 px, versus roughly 16 px in the footage. Separate review confirmed the opposite wing at 49.316 s reverses the free leg. The first recovery step is still narrow. The 4–0 match retained the 78 contacts, four replays and baseline scoring timeline. [Footwork](evidence/overnight/37-lower-kick/footwork.mp4).

## Pass 38 – Touchdown and first recovery stride

Weekly usage 88% to 89%. Accept. At 24 frames after contact the shoulder tilt held while the opposite shoe opened into recovery. The gap between shoes measured approximately 34 px, compared with 19 px before and 30 px in the source. At +30 it was 30 px against 26 px. The support foot came down earlier. Participant positions and hit outcomes remained consistent across all 78 contacts. [Comparison](evidence/overnight/38-recovery/footwork.mp4).

## Pass 39 – Ankle roll on both wings

Weekly gauge read 89% at both ends of this pass. Accept. At +16 to +20 frames the support shoe lands with a level lower edge. Pass 38 still showed the shoe rolling onto its outside edge. The independent review found the free shoe remained visibly lifted and the mirror held at the backhand. The full game and all four replays passed. [Both wings](evidence/overnight/39-sole/both-wings.mp4).

## Pass 40 – Plant the support foot through traveling turns

Weekly usage 89% to 90%. Accept. The independent reviewer measured median near-ground shoe drift of 55.1 cm before and 1.55 cm after, over 84 and 74 traveling pivot stance intervals in 2,000 gameplay frames. The 90th percentile fell from 69 to 8 cm. Ordinary running stance measurements matched the prior version. The seeded 4–0 match again retained all 78 contacts and four replays. [Pip's traveling turn, previous above and updated below](evidence/overnight/40-turn/pivot.mp4).

## Pass 41 – Volley landing

Weekly usage 90% to 91%. Accept the landing. The Blender-authored scissor transfers weight to the lead shoe while the trailing knee stays bent through frames +16 to +20 on both reviewed volleys. The reviewer identified insufficient shoe separation four frames after contact compared with CFgqSekt-SA at 54.983 s. The seeded full-game timeline passed. [Volley comparison](evidence/overnight/41-volley/volley.mp4), [front and back in Blender](evidence/overnight/41-volley/front-back.mp4).

## Pass 42 – Open the volley stance at impact

Weekly usage 91% at both readings. Accept. The turning footwork had blended over the Blender volley as Pip slowed down. Corrected that blend and passed separate world axes to the two legs. Four frames after contact the shoes now span 20 and 22 pixels on the two reviewed volleys, up from 7 and 6.5. Separate review confirmed an airborne scissor followed by a one-shoe landing. The 4–0 game passed, as did a 2,501-frame left-hand/net-position smoke test of both shoes on every player. [Reference and game](evidence/overnight/42-contact/volley.mp4).

## Pass 43 – Isolated heel roll (rejected)

Weekly usage 91% at both readings. The forehand and backhand showed the correct underside of the outside shoe before impact. Measuring the deformed shoe vertices revealed 3.5 cm of turf penetration on both wings, despite clean silhouettes in the recording. The reviewer agreed to reject this version. The 4–0 match passed. [Trial](evidence/overnight/43-heel/both-wings.mp4).

## Pass 44 – Carry the approach heel with the thigh and knee

Weekly usage 92% at both readings. Accept. At six frames before contact, the free shoe cleared the court by 5.0–5.2 cm, with the opposing sole 0.5–1.1 cm above the court. At nine frames before impact, the projected stance grew from 20 to 32 px on forehand and 18 to 26 px on backhand. The reviewer confirmed the heel rolls outward on both sides without disturbing the torso. The full 4–0 game passed. [Both wings](evidence/overnight/44-approach/both-wings.mp4).

## Pass 45 – Groundstroke free-leg extension at the apex

Weekly usage 92% at both readings. Accept the fractional Blender IK bake. The first bake rounded the new channel to zero, which the pose trace caught. At eight frames after contact the corrected mirrored shoe-height gap fell from 22 to 16 px, or 17 to 6 cm in court space, with identical lateral separation. The independent comparison put both wings within the reference's projected range. All 78 hits and four replays passed in the full game. [Both wings](evidence/overnight/45-extension/accepted/both-wings.mp4).

## Pass 46 – Serve takeoff and trailing leg

Weekly usage 92% to 93%. Accept. A Blender-authored rear-ankle path narrows the lateral ankle gap at serve contact from 41 to 16 cm. At +24 it holds 40 cm of separation instead of collapsing to 15 cm and reopening at +28. The independent review confirmed the left-foot landing and flagged residual sole pitch three to four frames after touchdown. The seeded match passed. [Source, before and updated](evidence/overnight/46-serve/serve.mp4).

## Pass 47 – Last traveling step into the volley

Weekly usage 93% to 94%. Accept the planned traveling volley. At game frame 1239 the ankle span 12 frames earlier grew from 6 to 59 cm, then narrowed to 17 cm four frames before contact. The separate reviewer measured an 8 to 17 px increase in the stride at −8. The gather still reopens sharply in the last pre-contact frame. At the second sampled volley (4469), the pre-contact stride remained narrow. Both preserved their airborne scissor at +4. The full 4–0 game passed with 78 hits and four replays. [Side-by-side review](evidence/overnight/47-volley-step/footwork-review.mp4).

## Stop summary – footwork, passes 36–47

The weekly guard exited 2 at 94% used, with a 1% reserve for another pass against the 95% ceiling. Six percent actually remained. The last accepted gameplay commit was 4a72e9d. The older pre-tilt animations are recoverable at 7a10316 and the accepted tilt before this footwork loop at 9931c9e. All commits are local.

[Final full game, 60 fps](evidence/overnight/47-volley-step/full-game.mp4) · [Forehand, backhand, volley and serve against source](evidence/overnight/47-volley-step/footwork-review.mp4) · [Traveling turn before and after](evidence/overnight/40-turn/pivot.mp4).

Accepted passes 36–42 and 44–47 improved mirrored groundstroke stance and landing, traveling foot plants, volley stride and scissor, and the serve's rear-leg extension. Rejected pass 43 because the outside shoe penetrated the turf by 3.5 cm. The 142.15-second final match reproduced all 78 contacts, scoring events and four replays, with zero recorded errors. The game capture runs at 60 fps; the source is shown at its native motion cadence.

Remaining differences independently observed:

- Against the volley near CFgqSekt-SA 54.983 s, the first volley's stance reopens sharply one frame before impact (game frame 1238).
- Against the same approach, the second sampled volley (game frame 4469) still has a short last stride.
- Relative to the normal-speed serve near 44.03 s, the lead shoe finishes flattening roughly three to four game frames late.
