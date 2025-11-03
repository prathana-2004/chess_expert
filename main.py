#!/usr/bin/env python3
import pygame
import chess
import sys
import os

from engine.chess_core import ChessGame
from gui.fullscreen_chess_gui import FullscreenChessGUI
from agents.pawn_agent import PawnAgent
from agents.king_queen_agent import KingQueenAgent
from agents.rook_knight_bishop_agent import RookKnightBishopAgent
from arbiter.coordinator import Arbiter
from rl.training import RLTrainer

class MultiAgentChessGame:
    def __init__(self, mode="human_vs_ai", human_color=chess.WHITE, fullscreen=False, difficulty: str = "medium", use_stockfish: bool = False, stockfish_path: str | None = None):
        self.chess_game = ChessGame()
        self.gui = FullscreenChessGUI(fullscreen=fullscreen)
        
        self.pawn_agent = PawnAgent()
        self.king_queen_agent = KingQueenAgent()
        self.rnb_agent = RookKnightBishopAgent()
        
        self.agents = [self.pawn_agent, self.king_queen_agent, self.rnb_agent]
        self.arbiter = Arbiter(self.agents, use_stockfish=use_stockfish, stockfish_path=stockfish_path, difficulty=difficulty)
        
        self.mode = mode
        self.human_color = human_color
        self.difficulty = difficulty
        self.use_stockfish = use_stockfish
        self.stockfish_path = stockfish_path
        self.running = True
        self.clock = pygame.time.Clock()
        self.winner_text = ""
        
        print("\n" + "="*60)
        print("🎓 Multi-Agent Reinforcement Learning Chess System")
        print("="*60)
        print(f"Mode: {mode}")
        print(f"Human plays as: {'White' if human_color == chess.WHITE else 'Black'}")
        print(f"Difficulty: {difficulty}")
        print(f"Engine: {'Stockfish' if use_stockfish else 'Internal (minimax)'}")
        print("\nAgents Active:")
        for agent in self.agents:
            print(f"  ✓ {agent.name}")
        print("="*60 + "\n")
    
    def get_game_info(self):
        """Get current game information for display."""
        info = {
            'turn': self.chess_game.board.turn,
            'mode': self.mode,
            'status': '',
            'last_move': self.chess_game.move_history[-1] if self.chess_game.move_history else "Game Start",
            'human_color': self.human_color,
            'difficulty': self.difficulty,
            'agent_stats': self.arbiter.get_statistics(),
            'winner': self.winner_text,
            'arbiter_decision': self.arbiter.get_last_decision()
        }
        
        if self.chess_game.board.is_check():
            info['status'] = "CHECK!"
        elif self.chess_game.is_game_over():
            info['status'] = self.chess_game.get_result()
        
        return info
    
    def make_ai_move(self):
        """Let the AI make a move using the arbiter system."""
        if self.chess_game.is_game_over():
            return
        
        print(f"\n{'White' if self.chess_game.board.turn == chess.WHITE else 'Black'} AI thinking...")
        move = self.arbiter.coordinate_move(self.chess_game.board)
        
        if move:
            piece = self.chess_game.board.piece_at(move.from_square)
            if piece:
                print(f"AI Move: {move.uci()} ({piece.symbol()} from {chess.square_name(move.from_square)} to {chess.square_name(move.to_square)})")
                # start animation before applying the move so visuals interpolate
                from_px = self.gui.square_to_pixel(move.from_square)
                to_px = self.gui.square_to_pixel(move.to_square)
                self.gui.start_move_animation(from_px, to_px, piece, to_square=move.to_square)
            self.chess_game.make_move(move)
            
            stats = self.arbiter.get_statistics()
            print("\nAgent Activity:")
            for agent_name, data in stats.items():
                if data['proposals'] > 0:
                    print(f"  {agent_name}: {data['selected']}/{data['proposals']} selected")
    
    def handle_events(self):
        """Handle pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.VIDEORESIZE:
                self.gui.handle_window_resize(event.w, event.h)
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_F11:
                    self.gui.toggle_fullscreen()
                elif event.key == pygame.K_r:
                    self.chess_game.reset()
                    self.arbiter.reset_statistics()
                    print("\n🔄 Game Reset!\n")
                elif event.key == pygame.K_u:
                    if self.mode == "human_vs_ai":
                        self.chess_game.undo_move()
                        if len(self.chess_game.board.move_stack) > 0:
                            self.chess_game.undo_move()
                        print("\n↶ Undo!\n")
                    else:
                        self.chess_game.undo_move()
            
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                ui_action = self.gui.handle_ui_click(event.pos)
                if ui_action:
                    if ui_action.get('type') == 'exit_game':
                        # End only the current match: reset board and stats, keep app open
                        self.chess_game = ChessGame()
                        self.arbiter.reset_statistics()
                        self.winner_text = ""
                        # Optionally open the new game form for convenience
                        # (GUI state is inside GUI object)
                        return
                    if ui_action.get('type') == 'apply_new_game':
                        # Reconfigure game based on left panel form
                        self.mode = ui_action.get('mode', self.mode)
                        self.human_color = chess.WHITE if ui_action.get('human_color', True) else chess.BLACK
                        self.difficulty = ui_action.get('difficulty', self.difficulty)
                        self.chess_game = ChessGame()
                        self.arbiter = Arbiter(self.agents, use_stockfish=self.use_stockfish, stockfish_path=self.stockfish_path, difficulty=self.difficulty)
                        self.winner_text = ""
                        self.arbiter.reset_statistics()
                        return
                # If no UI element was clicked, proceed with board interactions
                if self.mode == "human_vs_ai" and self.chess_game.board.turn == self.human_color:
                    self.gui.start_drag(event.pos, self.chess_game.board)
            
            elif event.type == pygame.MOUSEMOTION:
                self.gui.update_drag(event.pos)
            
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if self.mode == "human_vs_ai" and self.chess_game.board.turn == self.human_color:
                    move = self.gui.end_drag(event.pos, self.chess_game.board)
                    if move:
                        print(f"\nHuman Move: {move.uci()}")
                        # animate human move
                        piece = self.chess_game.board.piece_at(move.from_square)
                        if piece:
                            from_px = self.gui.square_to_pixel(move.from_square)
                            to_px = self.gui.square_to_pixel(move.to_square)
                            self.gui.start_move_animation(from_px, to_px, piece, to_square=move.to_square)
                        self.chess_game.make_move(move)
                    else:
                        result = self.gui.handle_click(event.pos, self.chess_game.board)
                        if result and isinstance(result, chess.Move):
                            print(f"\nHuman Move: {result.uci()}")
                            piece = self.chess_game.board.piece_at(result.from_square)
                            if piece:
                                from_px = self.gui.square_to_pixel(result.from_square)
                                to_px = self.gui.square_to_pixel(result.to_square)
                                self.gui.start_move_animation(from_px, to_px, piece, to_square=result.to_square)
                            self.chess_game.make_move(result)
    
    def run(self):
        """Main game loop."""
        while self.running:
            self.handle_events()
            
            if not self.chess_game.is_game_over():
                if self.mode == "ai_vs_ai":
                    self.make_ai_move()
                    pygame.time.delay(300)
                elif self.mode == "human_vs_ai":
                    if self.chess_game.board.turn != self.human_color:
                        self.make_ai_move()
            else:
                result = self.chess_game.get_result()
                if result and "progress" not in result:
                    self.winner_text = result

            # Always draw the frame
            self.gui.draw(self.chess_game.board, self.get_game_info())
            self.clock.tick(60)

        pygame.quit()

def main():
    print("\n" + "="*60)
    print("🎓 MULTI-AGENT REINFORCEMENT LEARNING CHESS SYSTEM")
    print("="*60)
    print("\nSelect Game Mode:")
    print("  1. Human vs AI")
    print("  2. AI vs AI (Watch agents play)")
    print("  3. Train Agents (RL Training)")
    print("="*60)
    
    try:
        choice = input("\nEnter choice (1-3): ").strip()
        
        if choice == "1":
            color_choice = input("Play as White (W) or Black (B)? ").strip().upper()
            human_color = chess.WHITE if color_choice == "W" else chess.BLACK
            diff = (input("Difficulty easy/medium/hard/extreme (default medium): ").strip() or "medium")
            game = MultiAgentChessGame(mode="human_vs_ai", human_color=human_color, fullscreen=False, difficulty=diff, use_stockfish=True, stockfish_path=None)
            game.run()
        
        elif choice == "2":
            diff = (input("Difficulty easy/medium/hard/extreme (default medium): ").strip() or "medium")
            game = MultiAgentChessGame(mode="ai_vs_ai", fullscreen=False, difficulty=diff, use_stockfish=True, stockfish_path=None)
            game.run()
        
        elif choice == "3":
            print("\n🧠 Starting Reinforcement Learning Training...")
            pawn_agent = PawnAgent()
            king_queen_agent = KingQueenAgent()
            rnb_agent = RookKnightBishopAgent()
            agents = [pawn_agent, king_queen_agent, rnb_agent]
            arbiter = Arbiter(agents)
            
            trainer = RLTrainer(agents, arbiter)
            
            num_episodes = int(input("Number of training episodes (default 100): ") or "100")
            trainer.train(num_episodes=num_episodes)
            
            save = input("\nSave trained models? (y/n): ").strip().lower()
            if save == "y":
                trainer.save_agents()
                print("✓ Models saved successfully!")
        
        else:
            print("Invalid choice. Exiting.")
    
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
