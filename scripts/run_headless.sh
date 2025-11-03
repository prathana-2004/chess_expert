#!/usr/bin/env bash
set -euo pipefail

# Run in headless (no visible window) with Xvfb
export SDL_VIDEODRIVER=x11
XVFB_DISPLAY=:99
export DISPLAY=$XVFB_DISPLAY

# Start Xvfb and keep in background
Xvfb $XVFB_DISPLAY -screen 0 1280x800x24 &
XVFB_PID=$!

# Choose default: AI vs AI medium without prompts
python - <<'PY'
import chess
from main import MultiAgentChessGame

game = MultiAgentChessGame(mode="ai_vs_ai", fullscreen=False, difficulty="medium", use_stockfish=True)
# Run a limited number of plies in headless mode to avoid infinite run in CI
for _ in range(100):
    if game.chess_game.is_game_over():
        break
    game.make_ai_move()
print("Headless run complete.")
PY

# Clean up
kill $XVFB_PID
