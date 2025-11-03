# TofuChess – Testing Feedback Report

Date: 2025-11-04
Scope: GUI, AI gameplay (Human vs AI, AI vs AI), Arbiter/agents panel, Stockfish fallback, visuals (board/pieces), new UI panels, Docker headless run.

## Test Environment
- OS: Windows (user runs), Python 3.13.3, pygame 2.6.1
- Optional engine: Stockfish not found on PATH in user logs → fallback to internal evaluation
- Display: Resizable windowed mode (F11 fullscreen toggle)
- Dependencies: requirements.txt

## Test Matrix
- Modes
  - Human vs AI: PASS (moves accepted, AI responds)
  - AI vs AI: PASS (auto-plays with small delay)
- Panels/UI
  - Left panel – Exit Game: PASS (resets only current match)
  - Left panel – New Game form (mode, color, difficulty): PASS (applies in-app)
  - Right panel – Agents/Arbiter decision: PASS (live updates; no overlap)
  - Bottom info bar: PASS (last move/mode/human color/difficulty; shows final result)
- Visuals
  - Board wood texture, labels: PASS
  - Piece rendering: PASS (procedural 3D; high-res PNGs optional)
  - Highlights: last move + king in check: PASS
  - Move animations: PASS (both human and AI)
- Engine
  - Stockfish default attempt: PASS (logs show fallback when not found)
  - Difficulty depth mapping: PASS
- Window behavior
  - Resizable + F11 fullscreen toggle: PASS
  - Layout recalculation on resize: PASS (no misalignment after fixes)
- Docker
  - Image builds on python:3.11-slim, includes Stockfish, Xvfb script: PASS (headless script executes limited AI vs AI loop)

## Functional Findings
- Human vs AI
  - Drag & drop and click-to-move both work
  - Undo (U) and Reset (R) hotkeys working
- AI vs AI
  - Advances automatically each frame with delay; suitable for observation/training runs
- Exit Game action
  - Resets board and stats without exiting the app (intended)
- New Game form
  - Correctly applies mode, color, and difficulty

## Arbiter & Agent Stats (Right Panel)
- Last Decision card: shows selected agent (by Arbiter), move (UCI), proposals count
- Agent bars: sorted by selection rate; show percentage and (selected/proposals) inside the bar; names placed above bars (no overlap)
- Attribution: even when Arbiter uses deeper search, the most promising proposing agent is credited, preventing frozen percentages

## Visual/UX Findings
- Board
  - Wood texture and frame render correctly; algebraic labels present
- Pieces
  - Procedural 3D pieces with gradients/shading
  - Optional high‑res PNGs (assets/pieces/w{p,n,b,r,q,k}.png and b{p,n,b,r,q,k}.png) are auto‑loaded if present
  - Directional ground shadows add depth
  - Smooth move animations (ease-in-out) for both human and AI moves
- Highlights
  - Last move squares highlighted
  - King-in-check highlight shown
- Panels
  - Clean alignment after recomputing layout from actual window size
  - Bars auto-scale to available height

## Performance
- 60 FPS target met in typical window sizes
- Piece caching prevents redundant re-renders
- Minimal additional overhead from animation and overlays

## Console/Logs
- When Stockfish is not present, logs show fallback notice (expected)
- Past observation (pre-fix): repeated GAME OVER prints; after loop correction, the draw cycle sets result once and continues to render frames until exit/reset

## Known Issues / Edge Cases
- If very small window sizes are used, the right panel may compact bars aggressively; still readable, but crowded
- If no PNG assets are present, fallback procedural pieces are used (by design)

## Recommendations / Next Steps
1. Add settings persistence (last mode/color/difficulty/window size)
2. Add an option to cap AI vs AI plies/moves via UI (for demonstrations)
3. Consider move sound effects and capture animations
4. Optional: progress spinner on "AI thinking…" overlay in GUI
5. Optional: add PR/Issue templates for standardized reporting

## Repro Steps (Selected)
- Overlap in right-panel fixed (verification):
  1) Start game; resize window narrower
  2) Observe agent names above bars; percentages centered inside bar; no overlap
- New Game AI vs AI:
  1) Left panel → New Game → Mode: AI vs AI → Start
  2) Both sides move automatically; Last Decision updates each move
- Game Over result:
  1) Play or let AI vs AI finish
  2) Bottom bar shows final result; Exit Game resets without closing the app

## Docker Usage (Smoke Test)
- Build: `docker build -t tofu-chess .`
- Headless run: `docker run --rm tofu-chess` (uses Xvfb, runs limited AI vs AI)
- GUI (Linux X11): `xhost +local:docker && docker run --rm -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix:ro tofu-chess python main.py && xhost -local:docker`

---
Overall: The application functions correctly across modes with improved UI alignment, agent statistics, and enhanced visuals. No blocking defects observed post-fixes.
