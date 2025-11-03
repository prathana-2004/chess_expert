import chess

class StockfishEvaluator:
    def __init__(self, stockfish_path=None):
        self.stockfish_available = False
        self.engine = None
        
        try:
            import chess.engine
            path = stockfish_path if stockfish_path else "stockfish"
            self.engine = chess.engine.SimpleEngine.popen_uci(path)
            self.stockfish_available = True
            print("Stockfish engine loaded successfully!")
        except Exception as e:
            print(f"Stockfish not available: {e}")
            print("Using fallback evaluation method.")
    
    def evaluate_position(self, board, depth=10):
        """Evaluate a position using Stockfish or fallback method."""
        if self.stockfish_available and self.engine:
            try:
                info = self.engine.analyse(board, chess.engine.Limit(depth=depth))
                score = info["score"].relative.score(mate_score=10000)
                return score / 100.0
            except:
                pass
        
        return self._simple_evaluation(board)
    
    def get_best_move(self, board, time_limit=1.0):
        """Get the best move using Stockfish or fallback method."""
        if self.stockfish_available and self.engine:
            try:
                result = self.engine.play(board, chess.engine.Limit(time=time_limit))
                return result.move
            except:
                pass
        
        return self._simple_best_move(board)
    
    def get_best_move_with_depth(self, board, depth=2):
        """Get best move using Stockfish depth or alpha-beta fallback depth."""
        if self.stockfish_available and self.engine:
            try:
                import chess.engine
                result = self.engine.play(board, chess.engine.Limit(depth=depth))
                return result.move
            except:
                pass
        return self._minimax_best_move(board, depth)
    
    def _simple_evaluation(self, board):
        """Simple material-based evaluation."""
        if board.is_checkmate():
            return -9999 if board.turn else 9999
        if board.is_stalemate() or board.is_insufficient_material():
            return 0
        
        piece_values = {
            chess.PAWN: 1,
            chess.KNIGHT: 3,
            chess.BISHOP: 3,
            chess.ROOK: 5,
            chess.QUEEN: 9,
            chess.KING: 0
        }
        
        score = 0
        for square in chess.SQUARES:
            piece = board.piece_at(square)
            if piece:
                value = piece_values[piece.piece_type]
                score += value if piece.color == chess.WHITE else -value
        
        return score
    
    def _simple_best_move(self, board):
        """Simple best move selection based on material evaluation."""
        best_move = None
        best_score = float('-inf') if board.turn == chess.WHITE else float('inf')
        
        for move in board.legal_moves:
            board.push(move)
            score = self._simple_evaluation(board)
            board.pop()
            
            if board.turn == chess.WHITE:
                if score > best_score:
                    best_score = score
                    best_move = move
            else:
                if score < best_score:
                    best_score = score
                    best_move = move
        
        return best_move if best_move else list(board.legal_moves)[0]
    
    def _minimax_best_move(self, board, depth):
        """Alpha-beta minimax over legal moves using simple evaluation."""
        best_move = None
        alpha = float('-inf')
        beta = float('inf')
        maximizing = board.turn == chess.WHITE
        best_score = float('-inf') if maximizing else float('inf')
        for move in board.legal_moves:
            board.push(move)
            score = self._minimax(board, depth - 1, alpha, beta, not maximizing)
            board.pop()
            if maximizing:
                if score > best_score:
                    best_score = score
                    best_move = move
                alpha = max(alpha, best_score)
            else:
                if score < best_score:
                    best_score = score
                    best_move = move
                beta = min(beta, best_score)
            if beta <= alpha:
                break
        return best_move if best_move else self._simple_best_move(board)
    
    def _minimax(self, board, depth, alpha, beta, maximizing):
        if depth == 0 or board.is_game_over():
            return self._simple_evaluation(board)
        if maximizing:
            value = float('-inf')
            for move in board.legal_moves:
                board.push(move)
                value = max(value, self._minimax(board, depth - 1, alpha, beta, False))
                board.pop()
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return value
        else:
            value = float('inf')
            for move in board.legal_moves:
                board.push(move)
                value = min(value, self._minimax(board, depth - 1, alpha, beta, True))
                board.pop()
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return value
    
    def evaluate_move(self, board, move):
        """Evaluate a specific move."""
        board_copy = board.copy()
        board_copy.push(move)
        return self.evaluate_position(board_copy)
    
    def close(self):
        """Close the Stockfish engine."""
        if self.engine:
            self.engine.quit()
