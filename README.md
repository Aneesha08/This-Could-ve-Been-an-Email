# Classic Snake

Small, dependency-free Snake implementation for this repo.

## Run

If you have Python available:

```powershell
python -m http.server 8000
```

Then open [http://localhost:8000](http://localhost:8000).

If you do not want to run a local server, you can also open [index.html](C:\Users\shubh\OneDrive\Documents\New project\index.html) directly in a browser.

## Manual verification

- Start the game with `Start`, arrow keys, or `WASD`.
- Confirm the snake moves one grid cell per tick and cannot reverse directly into itself.
- Eat food and confirm the score increments and the snake grows by one segment.
- Run into a wall or the snake body and confirm game-over is shown.
- Pause and resume with `Space` or `Start`.
- Restart and confirm the board, score, and snake position reset.

## Notes

- Core logic lives in `snake-game.js` and is separated from DOM rendering in `main.js`.
- No test runner existed in this repo, so no automated tests were added.
