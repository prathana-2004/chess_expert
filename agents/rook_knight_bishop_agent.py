import torch
import torch.nn as nn
import chess
import random

class RookKnightBishopAgentNetwork(nn.Module):
    def __init__(self, input_size=64, hidden_size=192):
        super(RookKnightBishopAgentNetwork, self).__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.fc2 = nn.Linear(hidden_size, hidden_size)
        self.fc3 = nn.Linear(hidden_size, 64)
        self.relu = nn.ReLU()
        self.softmax = nn.Softmax(dim=-1)
    
    def forward(self, x):
        x = self.relu(self.fc1(x))
        x = self.relu(self.fc2(x))
        x = self.fc3(x)
        return self.softmax(x)

class RookKnightBishopAgent:
    def __init__(self):
        self.name = "Rook/Knight/Bishop Agent"
        self.network = RookKnightBishopAgentNetwork()
        self.piece_types = [chess.ROOK, chess.KNIGHT, chess.BISHOP]
        
    def board_to_tensor(self, board):
        """Convert board state to tensor representation."""
        tensor = torch.zeros(64)
        for square in chess.SQUARES:
            piece = board.piece_at(square)
            if piece:
                value = 1.0 if piece.color == chess.WHITE else -1.0
                value *= (piece.piece_type / 6.0)
                tensor[square] = value
        return tensor
    
    def propose_move(self, board):
        """Propose a move for rook, knight, or bishop."""
        rnb_moves = []
        for move in board.legal_moves:
            piece = board.piece_at(move.from_square)
            if piece and piece.piece_type in [chess.ROOK, chess.KNIGHT, chess.BISHOP]:
                rnb_moves.append(move)
        
        if not rnb_moves:
            return None
        
        if random.random() < 0.3:
            state = self.board_to_tensor(board)
            with torch.no_grad():
                policy = self.network(state.unsqueeze(0))
            
            move_scores = []
            for move in rnb_moves:
                score = policy[0][move.to_square].item()
                
                if board.is_capture(move):
                    score *= 1.3
                
                move_scores.append((move, score))
            
            move_scores.sort(key=lambda x: x[1], reverse=True)
            return move_scores[0][0]
        else:
            return random.choice(rnb_moves)
    
    def train_step(self, state, action, reward):
        """Training step for the agent (placeholder for RL training)."""
        pass
    
    def save_model(self, path):
        """Save the model weights."""
        torch.save(self.network.state_dict(), path)
    
    def load_model(self, path):
        """Load the model weights."""
        self.network.load_state_dict(torch.load(path))
