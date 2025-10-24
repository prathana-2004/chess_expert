import chess

class RewardFunction:
    @staticmethod
    def material_reward(board_before, board_after):
        """Calculate reward based on material change."""
        piece_values = {
            chess.PAWN: 1,
            chess.KNIGHT: 3,
            chess.BISHOP: 3,
            chess.ROOK: 5,
            chess.QUEEN: 9,
            chess.KING: 0
        }
        
        def calculate_material(board):
            material = 0
            for square in chess.SQUARES:
                piece = board.piece_at(square)
                if piece:
                    value = piece_values[piece.piece_type]
                    material += value if piece.color == chess.WHITE else -value
            return material
        
        before = calculate_material(board_before)
        after = calculate_material(board_after)
        return after - before
    
    @staticmethod
    def checkmate_reward(board):
        """Reward for checkmate."""
        if board.is_checkmate():
            return 100 if board.turn == chess.BLACK else -100
        return 0
    
    @staticmethod
    def check_reward(board):
        """Small reward for putting opponent in check."""
        if board.is_check():
            return 5 if board.turn == chess.BLACK else -5
        return 0
    
    @staticmethod
    def center_control_reward(board):
        """Reward for controlling center squares."""
        center_squares = [chess.E4, chess.E5, chess.D4, chess.D5]
        reward = 0
        
        for square in center_squares:
            piece = board.piece_at(square)
            if piece:
                reward += 0.5 if piece.color == chess.WHITE else -0.5
        
        return reward
    
    @staticmethod
    def calculate_total_reward(board_before, board_after):
        """Calculate total reward for a move."""
        reward = 0
        
        reward += RewardFunction.material_reward(board_before, board_after)
        reward += RewardFunction.checkmate_reward(board_after)
        reward += RewardFunction.check_reward(board_after)
        reward += RewardFunction.center_control_reward(board_after) * 0.1
        
        return reward
    
    @staticmethod
    def agent_specific_reward(agent_name, board_before, board_after, move):
        """Calculate agent-specific rewards."""
        base_reward = RewardFunction.calculate_total_reward(board_before, board_after)
        
        piece = board_before.piece_at(move.from_square)
        if not piece:
            return base_reward
        
        bonus = 0
        if agent_name == "Pawn Agent" and piece.piece_type == chess.PAWN:
            rank = chess.square_rank(move.to_square)
            if piece.color == chess.WHITE and rank >= 4:
                bonus += 1
            elif piece.color == chess.BLACK and rank <= 3:
                bonus += 1
                
        elif agent_name == "King & Queen Agent":
            if piece.piece_type == chess.QUEEN and board_after.is_capture(move):
                bonus += 2
                
        elif agent_name == "Rook/Knight/Bishop Agent":
            if board_after.is_capture(move):
                bonus += 1.5
        
        return base_reward + bonus
