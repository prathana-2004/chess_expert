import pygame
import chess
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from assets.piece_renderer import PieceRenderer

class ChessGUI:
    def __init__(self, width=800, height=800):
        pygame.init()
        self.width = width
        self.height = height
        self.square_size = width // 8
        self.screen = pygame.display.set_mode((width, height + 200))
        pygame.display.set_caption("Multi-Agent Chess AI")
        
        self.colors = {
            'light_square': (240, 217, 181),
            'dark_square': (181, 136, 99),
            'highlight': (186, 202, 68),
            'selected': (246, 246, 130),
            'legal_move': (100, 180, 255, 128),
            'text': (50, 50, 50),
            'bg': (220, 220, 220)
        }
        
        self.piece_renderer = PieceRenderer(self.square_size)
        self.selected_square = None
        self.dragging_piece = None
        self.drag_pos = None
        self.legal_moves = []
        
        self.font = pygame.font.Font(None, 32)
        self.small_font = pygame.font.Font(None, 24)
        
    def square_from_mouse(self, pos):
        """Convert mouse position to board square."""
        x, y = pos
        if y >= self.height:
            return None
        file = x // self.square_size
        rank = 7 - (y // self.square_size)
        if 0 <= file < 8 and 0 <= rank < 8:
            return chess.square(file, rank)
        return None
    
    def square_to_pixel(self, square):
        """Convert board square to pixel coordinates."""
        file = chess.square_file(square)
        rank = chess.square_rank(square)
        x = file * self.square_size
        y = (7 - rank) * self.square_size
        return x, y
    
    def draw_board(self):
        """Draw the chess board."""
        for rank in range(8):
            for file in range(8):
                color = self.colors['light_square'] if (rank + file) % 2 == 0 else self.colors['dark_square']
                rect = pygame.Rect(file * self.square_size, (7 - rank) * self.square_size, 
                                   self.square_size, self.square_size)
                pygame.draw.rect(self.screen, color, rect)
        
        for i in range(8):
            file_label = self.small_font.render(chr(ord('a') + i), True, self.colors['text'])
            rank_label = self.small_font.render(str(i + 1), True, self.colors['text'])
            self.screen.blit(file_label, (i * self.square_size + self.square_size - 20, 
                                          self.height - 20))
            self.screen.blit(rank_label, (5, (7 - i) * self.square_size + 5))
    
    def highlight_square(self, square, color_key='selected'):
        """Highlight a specific square."""
        file = chess.square_file(square)
        rank = chess.square_rank(square)
        x = file * self.square_size
        y = (7 - rank) * self.square_size
        
        s = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
        s.fill(self.colors[color_key])
        self.screen.blit(s, (x, y))
    
    def draw_legal_moves(self, moves):
        """Draw circles on legal move squares."""
        for move in moves:
            file = chess.square_file(move.to_square)
            rank = chess.square_rank(move.to_square)
            x = file * self.square_size + self.square_size // 2
            y = (7 - rank) * self.square_size + self.square_size // 2
            
            s = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
            pygame.draw.circle(s, self.colors['legal_move'], 
                             (self.square_size // 2, self.square_size // 2), 
                             self.square_size // 6)
            self.screen.blit(s, (file * self.square_size, (7 - rank) * self.square_size))
    
    def draw_pieces(self, board, exclude_square=None):
        """Draw all pieces on the board."""
        for square in chess.SQUARES:
            if square == exclude_square:
                continue
            piece = board.piece_at(square)
            if piece:
                x, y = self.square_to_pixel(square)
                self.piece_renderer.draw_piece(self.screen, piece, x, y)
    
    def draw_info_panel(self, game_info):
        """Draw information panel below the board."""
        panel_rect = pygame.Rect(0, self.height, self.width, 200)
        pygame.draw.rect(self.screen, self.colors['bg'], panel_rect)
        pygame.draw.line(self.screen, self.colors['text'], (0, self.height), 
                        (self.width, self.height), 2)
        
        y_offset = self.height + 10
        
        turn_text = f"Turn: {'White' if game_info.get('turn') == chess.WHITE else 'Black'}"
        turn_surface = self.font.render(turn_text, True, self.colors['text'])
        self.screen.blit(turn_surface, (20, y_offset))
        
        if game_info.get('status'):
            status_surface = self.small_font.render(game_info['status'], True, self.colors['text'])
            self.screen.blit(status_surface, (20, y_offset + 40))
        
        if game_info.get('last_move'):
            move_surface = self.small_font.render(f"Last Move: {game_info['last_move']}", 
                                                  True, self.colors['text'])
            self.screen.blit(move_surface, (20, y_offset + 70))
        
        if game_info.get('mode'):
            mode_surface = self.small_font.render(f"Mode: {game_info['mode']}", 
                                                  True, self.colors['text'])
            self.screen.blit(mode_surface, (400, y_offset))
        
        help_text = "Click piece to show moves | U: Undo | R: Reset | ESC: Quit"
        help_surface = self.small_font.render(help_text, True, self.colors['text'])
        self.screen.blit(help_surface, (20, y_offset + 140))
    
    def draw(self, board, game_info=None):
        """Main draw function."""
        self.screen.fill((255, 255, 255))
        self.draw_board()
        
        if self.selected_square is not None:
            self.highlight_square(self.selected_square, 'selected')
        
        if self.legal_moves:
            self.draw_legal_moves(self.legal_moves)
        
        exclude = self.selected_square if self.dragging_piece else None
        self.draw_pieces(board, exclude_square=exclude)
        
        if self.dragging_piece and self.drag_pos:
            piece = board.piece_at(self.selected_square)
            if piece:
                x, y = self.drag_pos
                offset = self.square_size // 2
                self.piece_renderer.draw_piece(self.screen, piece, x - offset, y - offset)
        
        if game_info is None:
            game_info = {}
        self.draw_info_panel(game_info)
        
        pygame.display.flip()
    
    def handle_click(self, pos, board):
        """Handle mouse click events."""
        square = self.square_from_mouse(pos)
        if square is None:
            return None
        
        if self.selected_square is not None:
            move = chess.Move(self.selected_square, square)
            
            for legal_move in self.legal_moves:
                if legal_move.from_square == self.selected_square and legal_move.to_square == square:
                    if board.piece_at(self.selected_square).piece_type == chess.PAWN:
                        if (chess.square_rank(square) == 7 or chess.square_rank(square) == 0):
                            move = chess.Move(self.selected_square, square, promotion=chess.QUEEN)
                    self.selected_square = None
                    self.legal_moves = []
                    return legal_move
            
            self.selected_square = None
            self.legal_moves = []
        
        piece = board.piece_at(square)
        if piece and piece.color == board.turn:
            self.selected_square = square
            self.legal_moves = [m for m in board.legal_moves if m.from_square == square]
            return "selected"
        
        return None
    
    def start_drag(self, pos, board):
        """Start dragging a piece."""
        square = self.square_from_mouse(pos)
        if square is not None:
            piece = board.piece_at(square)
            if piece and piece.color == board.turn:
                self.selected_square = square
                self.dragging_piece = True
                self.drag_pos = pos
                self.legal_moves = [m for m in board.legal_moves if m.from_square == square]
    
    def update_drag(self, pos):
        """Update drag position."""
        if self.dragging_piece:
            self.drag_pos = pos
    
    def end_drag(self, pos, board):
        """End dragging and attempt to make a move."""
        if not self.dragging_piece:
            return None
        
        self.dragging_piece = False
        target_square = self.square_from_mouse(pos)
        
        if target_square is not None and self.selected_square is not None:
            for move in self.legal_moves:
                if move.to_square == target_square:
                    self.selected_square = None
                    self.legal_moves = []
                    self.drag_pos = None
                    return move
        
        self.selected_square = None
        self.legal_moves = []
        self.drag_pos = None
        return None
