import chess
import chess.pgn
from datetime import datetime

class ChessGame:
    def __init__(self):
        self.board = chess.Board()
        self.move_history = []
        self.game_pgn = chess.pgn.Game()
        self.game_pgn.headers["Event"] = "Multi-Agent Chess AI"
        self.game_pgn.headers["Date"] = datetime.now().strftime("%Y.%m.%d")
        self.current_node = self.game_pgn
        
    def make_move(self, move):
        """Make a move on the board."""
        if move in self.board.legal_moves:
            san = self.board.san(move)
            self.board.push(move)
            self.move_history.append(san)
            self.current_node = self.current_node.add_variation(move)
            return True
        return False
    
    def undo_move(self):
        """Undo the last move."""
        if len(self.board.move_stack) > 0:
            self.board.pop()
            if self.move_history:
                self.move_history.pop()
            return True
        return False
    
    def get_legal_moves(self, square=None):
        """Get legal moves for a specific square or all legal moves."""
        if square is not None:
            return [move for move in self.board.legal_moves if move.from_square == square]
        return list(self.board.legal_moves)
    
    def is_game_over(self):
        """Check if the game is over."""
        return self.board.is_game_over()
    
    def get_result(self):
        """Get the game result."""
        if self.board.is_checkmate():
            return "Checkmate! " + ("White" if self.board.turn == chess.BLACK else "Black") + " wins!"
        elif self.board.is_stalemate():
            return "Stalemate! Draw."
        elif self.board.is_insufficient_material():
            return "Draw by insufficient material."
        elif self.board.is_fifty_moves():
            return "Draw by fifty-move rule."
        elif self.board.is_repetition():
            return "Draw by repetition."
        return "Game in progress"
    
    def reset(self):
        """Reset the game to starting position."""
        self.board.reset()
        self.move_history = []
        self.game_pgn = chess.pgn.Game()
        self.current_node = self.game_pgn
    
    def get_fen(self):
        """Get the current FEN string."""
        return self.board.fen()
    
    def set_fen(self, fen):
        """Set board position from FEN string."""
        self.board.set_fen(fen)
    
    def export_pgn(self):
        """Export game as PGN string."""
        return str(self.game_pgn)
