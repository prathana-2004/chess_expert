# 🎓 Multi-Agent Reinforcement Learning Chess System

A comprehensive chess AI system featuring three specialized neural network agents coordinated by an Arbiter, with a **stunning fullscreen 3D interface** that provides a realistic chess experience with beautiful graphics, wood textures, and immersive gameplay.

## ✨ Features

### 🎮 Fullscreen 3D Gameplay Experience
- **Fullscreen Mode**: Auto-detects your native screen resolution for immersive gameplay
- **3D Realistic Pieces**: Beautiful chess pieces with gradient shading, shadows, and depth effects
- **Wood Grain Board**: Realistic wood-textured chess board with grain patterns and frame
- **Professional Lighting**: Shading and highlights create authentic 3D appearance
- **Drag & Drop**: Smooth, intuitive piece movement with visual feedback
- **Move Highlighting**: Click any piece to see legal moves with glowing blue circles
- **Adaptive Scaling**: Board and pieces scale perfectly to any screen size
- **Real-time Feedback**: Large, clear move history, turn indicators, and game status

### 🤖 Multi-Agent AI System
- **Three Specialized Agents**:
  - **Pawn Agent**: Specializes in pawn movements and promotions
  - **King & Queen Agent**: Handles royal pieces with strategic awareness
  - **Rook/Knight/Bishop Agent**: Manages minor and major pieces
- **Arbiter Coordinator**: Collects proposals from all agents and selects the best move
- **Stockfish Integration**: Optional chess engine for move evaluation
- **Agent Statistics**: Track which agent makes decisions and their success rates

### 🧠 Reinforcement Learning
- **Self-Play Training**: Agents improve through playing against themselves
- **Reward Functions**: Material-based, positional, and tactical rewards
- **Neural Networks**: PyTorch-based policy networks for each agent
- **Experience Replay**: Batch training for stable learning

## 🚀 Quick Start

### Running on Replit
1. Simply click the **Run** button
2. Choose your game mode from the menu
3. Enjoy playing!

### Running in VS Code

#### Prerequisites
- Python 3.11 or higher
- pip (Python package installer)

#### Installation

1. **Clone or download this project**
   ```bash
   cd path/to/chess-project
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

   Or install packages individually:
   ```bash
   pip install pygame python-chess torch numpy Pillow matplotlib
   ```

3. **Run the game**
   ```bash
   python main.py
   ```

## 🎯 How to Play

### Game Modes

When you run `python main.py`, you'll see a menu:

```
============================================================
🎓 MULTI-AGENT REINFORCEMENT LEARNING CHESS SYSTEM
============================================================
Select Game Mode:
  1. Human vs AI
  2. AI vs AI (Watch agents play)
  3. Train Agents (RL Training)
============================================================
```

#### 1. Human vs AI
- Play against the multi-agent system
- Choose to play as White or Black
- Click or drag pieces to make your moves
- The AI agents will coordinate to respond

#### 2. AI vs AI
- Watch the three agents play against themselves
- Observe how different agents handle different piece types
- Great for understanding agent behavior

#### 3. Train Agents
- Run reinforcement learning training sessions
- Specify number of episodes (default: 100)
- Save trained models for later use
- View training statistics and agent performance

### Controls

| Key/Action | Function |
|------------|----------|
| **Click** a piece | Show all legal moves for that piece with glowing highlights |
| **Drag & Drop** | Move pieces by dragging them across the board |
| **U** | Undo the last move (undoes 2 moves in Human vs AI) |
| **R** | Reset the game to starting position |
| **ESC or F11** | Exit fullscreen mode and quit the game |

## 📂 Project Structure

```
multi_agent_chess/
├── agents/                 # AI agents
│   ├── pawn_agent.py           # Pawn specialist
│   ├── king_queen_agent.py     # Royal pieces specialist
│   └── rook_knight_bishop_agent.py  # Minor/major pieces
├── arbiter/               # Coordination
│   └── coordinator.py          # Multi-agent arbiter
├── engine/                # Chess core
│   ├── chess_core.py           # Board state & move validation
│   └── stockfish_eval.py       # Position evaluation
├── gui/                   # User interface
│   └── pygame_interface.py     # Interactive Pygame GUI
├── rl/                    # Reinforcement learning
│   ├── training.py             # RL trainer
│   └── reward_functions.py     # Reward calculations
├── assets/                # Visual assets
│   └── piece_renderer.py       # Chess piece graphics
├── entities/              # Data schemas
│   └── Game.json               # Game data structure
├── main.py                # Entry point
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## 🔧 Technical Details

### AI Architecture

The system uses a **distributed multi-agent approach**:

1. **Agent Specialization**: Each agent focuses on specific piece types
2. **Proposal Phase**: All agents propose moves for their pieces
3. **Evaluation Phase**: Arbiter evaluates all proposals using Stockfish or material heuristics
4. **Selection Phase**: Best move is selected based on evaluation scores

### Neural Networks

Each agent has a PyTorch neural network:
- **Input**: 64-dimensional board state vector
- **Hidden Layers**: 128-256 neurons with ReLU activation
- **Output**: 64-dimensional policy distribution over squares

### Reinforcement Learning

Training uses:
- **Self-play**: Agents play complete games against themselves
- **Reward Shaping**: Material gain, checkmate, center control, piece-specific bonuses
- **Experience Replay**: Store and sample past experiences for stable learning
- **Batch Training**: Update networks using mini-batches of experiences

## 🎨 Visual Features

### Chess Piece Rendering

The `PieceRenderer` creates beautiful geometric chess pieces:
- ♙ **Pawns**: Circle head with rectangular base
- ♞ **Knights**: Horse-shaped polygon
- ♗ **Bishops**: Triangle with cross decoration
- ♜ **Rooks**: Castle with battlements
- ♛ **Queens**: Triangle with crown circles
- ♚ **Kings**: Triangle with cross

All pieces are drawn using Pygame primitives with:
- Distinct colors for White (light) and Black (dark)
- Subtle outlines for depth
- Proper scaling for board size

### Interactive Elements

- **Legal Move Circles**: Semi-transparent blue circles on valid destination squares
- **Selected Piece Highlight**: Yellow highlight on the selected piece
- **Board Coordinates**: File letters (a-h) and rank numbers (1-8)
- **Info Panel**: Turn indicator, game status, last move, and controls help

## 📊 Agent Statistics

During gameplay, you can see which agents are contributing:

```
Agent Activity:
  Pawn Agent: 5/12 selected
  King & Queen Agent: 2/3 selected
  Rook/Knight/Bishop Agent: 8/15 selected
```

This shows:
- How many moves each agent proposed
- How many were selected by the arbiter
- Agent specialization in action

## 🧪 Training Your Agents

To train the agents:

1. Select option **3** from the main menu
2. Enter number of episodes (start with 100)
3. Watch the training progress:
   - Episode rewards
   - Game results
   - Agent losses

4. After training, choose to save models
5. Models are saved in `models/` directory

## 🎓 Educational Use

This project is perfect for:
- **Final-year projects**: Demonstrates multi-agent systems and RL
- **Chess beginners**: Visual move assistance helps learning
- **AI research**: Experiment with agent coordination strategies
- **Game development**: Example of interactive game with AI

## 📝 Requirements

### Python Packages
- `pygame` (≥2.5.0): GUI and graphics
- `python-chess` (≥1.999): Chess engine and rules
- `torch` (≥2.0.0): Neural networks
- `numpy` (≥1.24.0): Numerical operations
- `Pillow` (≥10.0.0): Image processing
- `matplotlib` (≥3.8.0): Visualization

### System Requirements
- **OS**: Windows, macOS, or Linux
- **Python**: 3.11+
- **Display**: Required (GUI application)
- **Memory**: ~2GB RAM recommended

## 🐛 Troubleshooting

### Pygame window doesn't appear
- Make sure you're not in a headless environment
- On Linux, install: `sudo apt-get install python3-pygame`

### Import errors
- Verify all packages are installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.11+)

### Performance issues
- Reduce AI thinking time in the code
- Train with fewer episodes
- Close other applications

## 🤝 Contributing

Feel free to:
- Add new agent types
- Improve reward functions
- Enhance visual design
- Add opening book support
- Implement better evaluation functions

## 📄 License

This project is for educational purposes.

## 🙏 Acknowledgments

- Built with `python-chess` library for chess logic
- Powered by `pygame` for graphics
- Neural networks with `PyTorch`
- Inspired by multi-agent reinforcement learning research

---

**Enjoy playing and learning chess with AI! 🎉**

For questions or issues, check the code comments or experiment with the parameters.
