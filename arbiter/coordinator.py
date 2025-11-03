import chess
import random
from engine.stockfish_eval import StockfishEvaluator

class Arbiter:
    def __init__(self, agents, use_stockfish=False, stockfish_path=None, difficulty: str = "medium"):
        self.agents = agents
        self.evaluator = StockfishEvaluator(stockfish_path) if use_stockfish else StockfishEvaluator()
        self.decision_log = []
        self.agent_stats = {agent.name: {'proposals': 0, 'selected': 0} for agent in agents}
        self.use_stockfish = use_stockfish
        self.difficulty = difficulty.lower()
        self.depth = self._map_difficulty_to_depth(self.difficulty)
        
    def _map_difficulty_to_depth(self, difficulty: str) -> int:
        mapping = {
            'easy': 1,
            'medium': 2,
            'hard': 3,
            'extreme': 4,
        }
        return mapping.get(difficulty, 2)

    def collect_proposals(self, board):
        """Collect move proposals from all agents."""
        proposals = []
        
        for agent in self.agents:
            move = agent.propose_move(board)
            if move and move in board.legal_moves:
                proposals.append({
                    'agent': agent.name,
                    'move': move,
                    'piece_type': board.piece_at(move.from_square).piece_type
                })
                self.agent_stats[agent.name]['proposals'] += 1
        
        return proposals
    
    def select_best_move(self, board, proposals):
        """Select the best move from proposals using evaluation."""
        # In higher difficulties, rely on engine/minimax across all legal moves for stronger play
        if self.depth >= 2:
            engine_move = self.evaluator.get_best_move_with_depth(board, depth=self.depth)
            # Independently determine which proposal would have been picked for stats
            best_prop = None
            best_score = None
            if proposals:
                for proposal in proposals:
                    score = self.evaluator.evaluate_move(board, proposal['move'])
                    if best_score is None or (board.turn == chess.WHITE and score > best_score) or (board.turn == chess.BLACK and score < best_score):
                        best_score = score
                        best_prop = proposal
                if best_prop:
                    self.agent_stats[best_prop['agent']]['selected'] += 1
            if engine_move:
                return engine_move, "Arbiter"
        
        if not proposals:
            legal_moves = list(board.legal_moves)
            if legal_moves:
                return random.choice(legal_moves), "Fallback"
            return None, "No moves"
        
        if len(proposals) == 1:
            selected = proposals[0]
            self.agent_stats[selected['agent']]['selected'] += 1
            return selected['move'], selected['agent']
        
        scored_proposals = []
        for proposal in proposals:
            score = self.evaluator.evaluate_move(board, proposal['move'])
            scored_proposals.append((proposal, score))
        
        scored_proposals.sort(key=lambda x: x[1], reverse=board.turn == chess.WHITE)
        
        best_proposal = scored_proposals[0][0]
        self.agent_stats[best_proposal['agent']]['selected'] += 1
        
        return best_proposal['move'], best_proposal['agent']
    
    def coordinate_move(self, board):
        """Main coordination function: collect proposals and select best move."""
        proposals = self.collect_proposals(board)
        move, selected_agent = self.select_best_move(board, proposals)
        
        decision = {
            'proposals': len(proposals),
            'selected_agent': selected_agent,
            'move': move.uci() if move else None
        }
        self.decision_log.append(decision)
        
        return move
    
    def get_statistics(self):
        """Get agent performance statistics."""
        return self.agent_stats.copy()
    
    def reset_statistics(self):
        """Reset statistics."""
        self.agent_stats = {agent.name: {'proposals': 0, 'selected': 0} for agent in self.agents}
        self.decision_log = []

    def get_last_decision(self):
        """Return the last decision made by the arbiter, or None."""
        return self.decision_log[-1] if self.decision_log else None
