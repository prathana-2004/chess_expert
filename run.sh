#!/usr/bin/env bash
set -euo pipefail

# Simple runner for TofuChess
# Usage:
#   ./run.sh                 # GUI (default)
#   ./run.sh gui             # GUI
#   ./run.sh ai              # AI vs AI quick run (in-process)
#   ./run.sh headless        # Headless run via Xvfb (Linux container/CI)
#
# Env overrides:
#   PYTHON=python3 ./run.sh gui
#   STOCKFISH_PATH=/path/to/stockfish ./run.sh gui

MODE=${1:-gui}
PYTHON_BIN=${PYTHON:-python}

case "$MODE" in
  gui)
    exec "$PYTHON_BIN" main.py
    ;;
  ai)
    exec "$PYTHON_BIN" - <<'PY'
import chess
from main import MultiAgentChessGame

game = MultiAgentChessGame(mode="ai_vs_ai", fullscreen=False, difficulty="medium", use_stockfish=True)
for _ in range(100):
    if game.chess_game.is_game_over():
        break
    game.make_ai_move()
print("AI vs AI quick run complete.")
PY
    ;;
  headless)
    exec bash scripts/run_headless.sh
    ;;
  *)
    echo "Usage: $0 [gui|ai|headless]" >&2
    exit 1
    ;;
 esac
