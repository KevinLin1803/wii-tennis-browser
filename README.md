# Rally Club

A doubles tennis game that runs in the browser, in the spirit of Wii Sports Tennis. You and Pip play Rook and Tess in one game, with deuce and advantage. You swing with your body through the laptop webcam, or with the keyboard.

![Rally in progress](docs/screenshots/rally.png)

## Screenshots

| Menu | Serve |
| --- | --- |
| ![Menu](docs/screenshots/menu.png) | ![Ready to serve](docs/screenshots/serve.png) |

![Another rally](docs/screenshots/rally-2.png)

## How to run

The whole game is one file, `index.html`, with no build step. Serve the folder over http so the player models and the camera can load:

```bash
python3 -m http.server 8765
```

Then open http://127.0.0.1:8765/ in Chrome.

Opening `index.html` straight from disk also works, but you get simpler stand-in players and no camera.

## How to play

Your player runs to the ball on their own. You only time the swing.

**With the camera**
1. Stand 1.5 to 2 m from the laptop, facing it, with your head, shoulders and racket hand in frame.
2. Serve: raise your racket hand above your head to toss, then swing down or forward as the ball peaks.
3. Hit: when the ball reaches you, make one quick swing. The game picks forehand or backhand. Sweep left or right to aim, lift through the ball for a lob, or cut down for a slice. A faster swing hits harder.

**With the keyboard**

| Key | Action |
| --- | --- |
| Space | Toss, then Space again to serve |
| ← / → | Swing on that side |
| ↑ | Lob |
| ↓ | Slice |
| Shift (hold) | More power |
| Esc | Menu |

The menu also lets you pick the game mode, your racket hand, swing sensitivity and CPU level (easy, normal, hard).

## Built with

- [three.js](https://threejs.org/) r128 for the 3D court and players
- [MediaPipe Pose](https://developers.google.com/mediapipe) to read your swing from the webcam
- Web Audio for sound effects, and the browser's speech voice for the umpire
- Blender scripts in `blender/` that build the player models and animations

## Project layout

| Path | What it is |
| --- | --- |
| `index.html` | The whole game |
| `models/` | Player models and animations (GLB files) |
| `blender/` | Scripts that rebuild the models |
| `scripts/` | Helper scripts |
| `CONTEXT.md` | Design notes and decisions |
