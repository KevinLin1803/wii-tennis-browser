# Rally Club

Doubles tennis in your browser, in the spirit of Wii Sports Tennis. You and Pip play Rook and Tess for one game. Swing with your arm in front of the webcam, or use the keyboard.

![A rally](docs/screenshots/rally.png)

| Menu | Ready to serve |
| --- | --- |
| ![Menu](docs/screenshots/menu.png) | ![Serve](docs/screenshots/serve.png) |

## Setup

1. Download the project:
   ```bash
   git clone https://github.com/KevinLin1803/wii-tennis-browser.git
   cd wii-tennis-browser
   ```
2. Start a small local web server (Python comes with macOS):
   ```bash
   python3 -m http.server 8765
   ```
3. Open http://127.0.0.1:8765/ in Chrome and pick **Play with keyboard** or **Play with camera**.

No install or build step. The whole game is one file, `index.html`.

## Controls

Your player runs to the ball by themself. You only choose **when** to swing.

| Keyboard | Camera | What it does |
| --- | --- | --- |
| Space, then Space | Raise your hand, then swing | Toss and serve |
| ← or → | Swing your arm | Hit the ball |
| ↑ | Swing upward | Lob (high, slow shot) |
| ↓ | Chop downward | Slice (low shot) |
| Hold Shift | Swing faster | More power |
| Esc | | Menu |

For the camera, stand 1.5 to 2 m back so your head, shoulders and racket hand are in view.

## How it works

1. **The court and players** are 3D, drawn with [three.js](https://threejs.org/). The players are Mii-style models with tennis animations.
2. **The camera** feeds [MediaPipe Pose](https://developers.google.com/mediapipe), which finds your wrist and shoulders in each frame. A fast wrist movement counts as a swing.
3. **Each shot** is worked out ahead of time: the game simulates where the ball will fly and bounce, sends your player there, and checks your swing timing when the ball arrives. Good timing gives a better shot.
4. **The CPU players** use the same rules, with a difficulty setting (easy, normal, hard).
5. **Sound** is made on the fly by the browser, and the umpire's voice uses the browser's built-in speech.

![Another rally](docs/screenshots/rally-2.png)

## Project layout

| Path | What it is |
| --- | --- |
| `index.html` | The whole game |
| `models/` | Player models, court textures and sounds |
| `blender/` | Scripts that rebuild the player models and animations |
| `CONTEXT.md` | Design notes and decisions |
