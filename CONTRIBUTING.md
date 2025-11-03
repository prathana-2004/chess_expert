# Contributing to TofuChess

Thank you for your interest in contributing! This guide will help you set up the project, make changes safely, and submit high‑quality contributions.

## Getting Started
- Fork the repository and create a feature branch off `main`:
  - Branch naming: `feat/<short-name>`, `fix/<short-name>`, or `chore/<short-name>`
- Python 3.11+ recommended (project tested on 3.11/3.13)
- Recommended tools: `pyenv`, `virtualenv`/`venv`, and `pre-commit`

## Local Setup
```bash
# Create & activate venv
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install deps
pip install -r requirements.txt

# (Optional) Install pre-commit hooks
pip install pre-commit && pre-commit install
```

## Running the App
```bash
python main.py
```
- GUI uses Pygame; F11 toggles fullscreen.
- Left panel: Exit Game (resets only the current match), New Game form.
- Right panel: live agent stats and arbiter decision.

## Stockfish
- The game auto-uses Stockfish if available. If not found, it falls back to internal evaluation.
- To use a custom binary, set `STOCKFISH_PATH` or pass `stockfish_path` in code.

## Docker
- Build: `docker build -t tofu-chess .`
- Headless run (AI vs AI): `docker run --rm tofu-chess`
- GUI via X11 (Linux):
  - `xhost +local:docker`
  - `docker run --rm -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix:ro tofu-chess python main.py`
  - `xhost -local:docker`

## Coding Style
- Follow PEP 8. Keep functions small and focused.
- No commented‑out code blocks.
- Keep imports at top of file. Avoid circular deps.
- Do not add or remove comments/docstrings in existing files unless part of an agreed change.

## Commits & PRs
- Write clear, imperative commit messages (e.g., "Fix agent bar overlap and add decision card").
- Open a PR early as draft if you want feedback.
- PR checklist:
  - Code runs locally without errors
  - No regression in GUI (basic smoke test)
  - New features include minimal tests if applicable
  - Update docs if behavior or flags change

## Testing
- Prefer small, focused unit tests for pure functions.
- For GUI changes, add a short description and screenshots in PR when possible.

## Issue Reporting
- Include steps to reproduce, expected vs actual behavior, logs, and environment info.
- Label appropriately: `bug`, `enhancement`, `ui`, `engine`, `docs`.

## Community Standards
- See `CODE_OF_CONDUCT.md`. Be respectful and inclusive.

---
Thanks for contributing to TofuChess! Feel free to open a discussion or PR with ideas or improvements.
