# Multi-Agent Reinforcement Learning Chess System

## Project Overview
A comprehensive final-year project that implements an interactive chess AI system using multi-agent reinforcement learning. The system features three specialized agents (Pawn Agent, King & Queen Agent, and Rook/Knight/Bishop Agent) coordinated by an Arbiter to make intelligent chess moves.

## Purpose and Goals
- **Educational Chess AI**: Helps beginners learn chess by visualizing all legal moves
- **Multi-Agent Coordination**: Demonstrates distributed AI decision-making
- **Reinforcement Learning**: Agents learn and improve through self-play
- **Research Application**: Suitable for academic projects and research

## Current State
✅ **Fully Functional**
- Complete chess engine with python-chess integration
- Interactive Pygame GUI with actual piece graphics (no text placeholders)
- Three specialized AI agents with neural networks
- Arbiter coordinator for multi-agent decision making
- Stockfish integration for move evaluation
- Reinforcement learning training framework
- Human vs AI and AI vs AI game modes

## Recent Changes
- **October 24, 2025**: Complete project implementation with visual chess pieces
  - Replaced text placeholders with geometric piece renderings
  - Implemented drag-and-drop piece movement
  - Added legal move highlighting with visual circles
  - Created all AI agents with PyTorch neural networks
  - Built arbiter coordination system
  - Added RL training capabilities

## Project Architecture

### Core Components
1. **Engine** (`engine/`)
   - `chess_core.py`: Board state management and move validation
   - `stockfish_eval.py`: Position evaluation and move scoring

2. **GUI** (`gui/`)
   - `pygame_interface.py`: Interactive visual interface with piece rendering and move highlighting

3. **Agents** (`agents/`)
   - `pawn_agent.py`: Specializes in pawn movements
   - `king_queen_agent.py`: Handles king and queen pieces
   - `rook_knight_bishop_agent.py`: Manages rooks, knights, and bishops

4. **Arbiter** (`arbiter/`)
   - `coordinator.py`: Coordinates agent proposals and selects best moves

5. **Reinforcement Learning** (`rl/`)
   - `training.py`: RL training framework for agent improvement
   - `reward_functions.py`: Reward calculation for agent learning

6. **Assets** (`assets/`)
   - `piece_renderer.py`: Chess piece graphics rendering system

## How to Run

### On Replit
1. Click the Run button or press Ctrl+Enter
2. Choose game mode:
   - Option 1: Human vs AI (play against the multi-agent system)
   - Option 2: AI vs AI (watch agents play themselves)
   - Option 3: Train Agents (run RL training)

### On VS Code (Local)
1. Install Python 3.11+
2. Install dependencies:
   ```bash
   pip install pygame python-chess torch numpy Pillow matplotlib
   ```
3. Run the game:
   ```bash
   python main.py
   ```

## Game Controls
- **Click** a piece to see legal moves highlighted
- **Drag and Drop** pieces to move them
- **U** key: Undo last move
- **R** key: Reset game
- **ESC** key: Quit

## Features

### Visual Enhancements
- ✓ Actual chess piece graphics (geometric shapes)
- ✓ Interactive board with drag-and-drop
- ✓ Legal move highlighting (blue circles)
- ✓ Move history display
- ✓ Turn indicators and game status

### AI System
- ✓ Three specialized neural network agents
- ✓ Arbiter-based decision making
- ✓ Stockfish integration (optional)
- ✓ Agent statistics tracking
- ✓ Self-play training capability

### Game Modes
1. **Human vs AI**: Play against the multi-agent system
2. **AI vs AI**: Watch agents compete
3. **Training Mode**: Train agents through reinforcement learning

## User Preferences
- **Code Style**: Clean, modular Python with clear documentation
- **Visual Quality**: Actual piece graphics, not text placeholders
- **Interactivity**: Drag-and-drop and visual feedback for moves
- **Completeness**: Fully functional system ready for VS Code

## Dependencies
- pygame (2.5.0+): GUI and graphics
- python-chess (1.999): Chess engine
- torch (2.0.0+): Neural networks
- numpy: Numerical operations
- Pillow: Image processing
- matplotlib: Visualization

## Future Enhancements
- Advanced RL training with PPO/DQN
- Training metrics dashboard
- Game save/load functionality
- PGN export
- Difficulty levels
- Opening book integration

## Technical Notes
- Uses PyTorch for neural network agents
- Implements simple material-based evaluation as fallback
- Agent proposals are evaluated using Stockfish when available
- Training uses experience replay and batch learning
- Geometric shapes used for piece rendering (no image files needed)

## Project Structure
```
multi_agent_chess/
├── agents/              # Three specialized AI agents
├── arbiter/             # Central coordinator
├── engine/              # Chess core and evaluation
├── gui/                 # Pygame interface
├── rl/                  # RL training framework
├── assets/              # Piece rendering system
├── entities/            # Data schemas
├── main.py              # Entry point
└── requirements.txt     # Dependencies
```
