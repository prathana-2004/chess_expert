import pygame
import chess
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from assets.realistic_piece_renderer import RealisticPieceRenderer

class FullscreenChessGUI:
    def __init__(self, fullscreen=True):
        pygame.init()
        
        if fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            screen_width = self.screen.get_width()
            screen_height = self.screen.get_height()
        else:
            screen_width = 1400
            screen_height = 900
            self.screen = pygame.display.set_mode((screen_width, screen_height))
        
        pygame.display.set_caption("Multi-Agent Chess AI - 3D Fullscreen")
        
        panel_height = 200
        self.board_area_height = screen_height - panel_height
        board_size = min(screen_width, self.board_area_height)
        
        self.square_size = board_size // 8
        self.board_size = self.square_size * 8
        
        self.board_offset_x = (screen_width - self.board_size) // 2
        self.board_offset_y = (self.board_area_height - self.board_size) // 2
        
        self.width = screen_width
        self.height = screen_height
        self.panel_y = self.board_area_height
        
        self.colors = {
            'light_square': (240, 217, 181),
            'dark_square': (181, 136, 99),
            'light_wood': (222, 184, 135),
            'dark_wood': (139, 90, 43),
            'selected': (186, 202, 68, 180),
            'legal_move': (100, 180, 255, 140),
            'text': (255, 255, 255),
            'panel_bg': (40, 35, 30),
            'board_frame': (101, 67, 33)
        }
        
        self.piece_renderer = RealisticPieceRenderer(self.square_size)
        self.selected_square = None
        self.dragging_piece = None
        self.drag_pos = None
        self.legal_moves = []
        
        self.font_large = pygame.font.Font(None, int(48 * (screen_height / 900)))
        self.font_medium = pygame.font.Font(None, int(36 * (screen_height / 900)))
        self.font_small = pygame.font.Font(None, int(28 * (screen_height / 900)))
        
        self.board_texture = self._create_board_texture()
        
    def _create_board_texture(self):
        """Create a realistic wood-textured chess board."""
        board_surface = pygame.Surface((self.board_size, self.board_size))
        
        for rank in range(8):
            for file in range(8):
                is_light = (rank + file) % 2 == 0
                base_color = self.colors['light_wood'] if is_light else self.colors['dark_wood']
                
                rect = pygame.Rect(
                    file * self.square_size, 
                    (7 - rank) * self.square_size,
                    self.square_size, 
                    self.square_size
                )
                
                square_surface = self._create_wood_texture(self.square_size, base_color, is_light)
                board_surface.blit(square_surface, rect.topleft)
                
                pygame.draw.rect(board_surface, self._darken_color(base_color, 20), rect, 1)
        
        return board_surface
    
    def _create_wood_texture(self, size, base_color, is_light):
        """Create a wood grain texture effect using local RNG."""
        surface = pygame.Surface((size, size))
        surface.fill(base_color)
        
        from random import Random
        local_rng = Random(hash(base_color))
        
        for i in range(size):
            for j in range(size):
                noise = local_rng.randint(-8, 8) if is_light else local_rng.randint(-6, 6)
                color = (
                    max(0, min(255, base_color[0] + noise)),
                    max(0, min(255, base_color[1] + noise)),
                    max(0, min(255, base_color[2] + noise))
                )
                surface.set_at((i, j), color)
        
        for i in range(0, size, 3):
            alpha = local_rng.randint(10, 30)
            grain_color = self._darken_color(base_color, alpha)
            pygame.draw.line(surface, grain_color, (i, 0), (i, size), 1)
        
        return surface
    
    def _darken_color(self, color, amount):
        """Darken a color by a given amount."""
        return (
            max(0, color[0] - amount),
            max(0, color[1] - amount),
            max(0, color[2] - amount)
        )
    
    def square_from_mouse(self, pos):
        """Convert mouse position to board square."""
        x, y = pos
        
        if y < self.board_offset_y or y >= self.board_offset_y + self.board_size:
            return None
        if x < self.board_offset_x or x >= self.board_offset_x + self.board_size:
            return None
        
        file = (x - self.board_offset_x) // self.square_size
        rank = 7 - ((y - self.board_offset_y) // self.square_size)
        
        if 0 <= file < 8 and 0 <= rank < 8:
            return chess.square(file, rank)
        return None
    
    def square_to_pixel(self, square):
        """Convert board square to pixel coordinates."""
        file = chess.square_file(square)
        rank = chess.square_rank(square)
        x = self.board_offset_x + file * self.square_size
        y = self.board_offset_y + (7 - rank) * self.square_size
        return x, y
    
    def draw_board(self):
        """Draw the realistic 3D chess board."""
        self.screen.fill((30, 25, 20))
        
        frame_width = 30
        frame_rect = pygame.Rect(
            self.board_offset_x - frame_width,
            self.board_offset_y - frame_width,
            self.board_size + frame_width * 2,
            self.board_size + frame_width * 2
        )
        pygame.draw.rect(self.screen, self.colors['board_frame'], frame_rect, border_radius=10)
        pygame.draw.rect(self.screen, self._darken_color(self.colors['board_frame'], 40), 
                        frame_rect, 3, border_radius=10)
        
        self.screen.blit(self.board_texture, (self.board_offset_x, self.board_offset_y))
        
        label_offset = frame_width // 2
        for i in range(8):
            file_label = self.font_small.render(chr(ord('a') + i), True, (200, 180, 150))
            rank_label = self.font_small.render(str(i + 1), True, (200, 180, 150))
            
            file_x = self.board_offset_x + i * self.square_size + self.square_size // 2 - file_label.get_width() // 2
            file_y = self.board_offset_y + self.board_size + label_offset - 10
            
            rank_x = self.board_offset_x - frame_width + 8
            rank_y = self.board_offset_y + (7 - i) * self.square_size + self.square_size // 2 - rank_label.get_height() // 2
            
            self.screen.blit(file_label, (file_x, file_y))
            self.screen.blit(rank_label, (rank_x, rank_y))
    
    def highlight_square(self, square, color_key='selected'):
        """Highlight a specific square with glow effect."""
        file = chess.square_file(square)
        rank = chess.square_rank(square)
        x = self.board_offset_x + file * self.square_size
        y = self.board_offset_y + (7 - rank) * self.square_size
        
        s = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
        s.fill(self.colors[color_key])
        self.screen.blit(s, (x, y))
        
        glow_rect = pygame.Rect(x, y, self.square_size, self.square_size)
        pygame.draw.rect(self.screen, self.colors[color_key][:3] + (100,), glow_rect, 4)
    
    def draw_legal_moves(self, moves):
        """Draw circles and rings on legal move squares."""
        for move in moves:
            file = chess.square_file(move.to_square)
            rank = chess.square_rank(move.to_square)
            x = self.board_offset_x + file * self.square_size + self.square_size // 2
            y = self.board_offset_y + (7 - rank) * self.square_size + self.square_size // 2
            
            radius = self.square_size // 6
            s = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
            
            pygame.draw.circle(s, self.colors['legal_move'], 
                             (self.square_size // 2, self.square_size // 2), radius)
            
            pygame.draw.circle(s, (255, 255, 255, 80), 
                             (self.square_size // 2, self.square_size // 2), radius, 2)
            
            self.screen.blit(s, (x - self.square_size // 2, y - self.square_size // 2))
    
    def draw_pieces(self, board, exclude_square=None):
        """Draw all pieces with realistic 3D rendering."""
        for square in chess.SQUARES:
            if square == exclude_square:
                continue
            piece = board.piece_at(square)
            if piece:
                x, y = self.square_to_pixel(square)
                self.piece_renderer.draw_piece(self.screen, piece, x, y)
    
    def draw_info_panel(self, game_info):
        """Draw beautiful information panel."""
        panel_rect = pygame.Rect(0, self.panel_y, self.width, self.height - self.panel_y)
        pygame.draw.rect(self.screen, self.colors['panel_bg'], panel_rect)
        pygame.draw.line(self.screen, (100, 85, 70), (0, self.panel_y), (self.width, self.panel_y), 3)
        
        y_offset = self.panel_y + 20
        x_left = 40
        x_right = self.width // 2 + 40
        
        turn_color = (255, 215, 0) if game_info.get('turn') == chess.WHITE else (200, 200, 220)
        turn_text = f"{'⬜ WHITE' if game_info.get('turn') == chess.WHITE else '⬛ BLACK'} TO MOVE"
        turn_surface = self.font_large.render(turn_text, True, turn_color)
        self.screen.blit(turn_surface, (x_left, y_offset))
        
        if game_info.get('status'):
            status_color = (255, 100, 100) if 'CHECK' in game_info['status'] else (150, 255, 150)
            status_surface = self.font_medium.render(game_info['status'], True, status_color)
            self.screen.blit(status_surface, (x_left, y_offset + 60))
        
        if game_info.get('last_move'):
            move_surface = self.font_small.render(f"Last Move: {game_info['last_move']}", 
                                                  True, (180, 180, 180))
            self.screen.blit(move_surface, (x_right, y_offset))
        
        if game_info.get('mode'):
            mode_surface = self.font_small.render(f"Mode: {game_info['mode']}", 
                                                  True, (160, 200, 240))
            self.screen.blit(mode_surface, (x_right, y_offset + 40))
        
        help_text = "Click piece → See moves | Drag to move | U: Undo | R: Reset | ESC/F11: Exit Fullscreen"
        help_surface = self.font_small.render(help_text, True, (120, 120, 120))
        help_x = (self.width - help_surface.get_width()) // 2
        self.screen.blit(help_surface, (help_x, self.panel_y + 150))
    
    def draw(self, board, game_info=None):
        """Main draw function."""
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
