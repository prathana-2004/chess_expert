import pygame
import chess

class PieceRenderer:
    def __init__(self, square_size=80):
        self.square_size = square_size
        self.piece_size = int(square_size * 0.7)
        self.cache = {}
        
    def draw_piece(self, surface, piece, x, y):
        """Draw a chess piece at the given position using geometric shapes."""
        piece_key = (piece.symbol(), self.square_size)
        
        if piece_key not in self.cache:
            self.cache[piece_key] = self._create_piece_surface(piece)
        
        piece_surface = self.cache[piece_key]
        offset = (self.square_size - self.piece_size) // 2
        surface.blit(piece_surface, (x + offset, y + offset))
    
    def _create_piece_surface(self, piece):
        """Create a surface with the drawn piece."""
        surface = pygame.Surface((self.piece_size, self.piece_size), pygame.SRCALPHA)
        center_x = self.piece_size // 2
        center_y = self.piece_size // 2
        
        is_white = piece.color == chess.WHITE
        main_color = (240, 240, 240) if is_white else (60, 60, 60)
        outline_color = (100, 100, 100) if is_white else (20, 20, 20)
        
        piece_type = piece.piece_type
        
        if piece_type == chess.PAWN:
            self._draw_pawn(surface, center_x, center_y, main_color, outline_color)
        elif piece_type == chess.KNIGHT:
            self._draw_knight(surface, center_x, center_y, main_color, outline_color)
        elif piece_type == chess.BISHOP:
            self._draw_bishop(surface, center_x, center_y, main_color, outline_color)
        elif piece_type == chess.ROOK:
            self._draw_rook(surface, center_x, center_y, main_color, outline_color)
        elif piece_type == chess.QUEEN:
            self._draw_queen(surface, center_x, center_y, main_color, outline_color)
        elif piece_type == chess.KING:
            self._draw_king(surface, center_x, center_y, main_color, outline_color)
        
        return surface
    
    def _draw_pawn(self, surface, cx, cy, color, outline):
        radius = self.piece_size // 4
        pygame.draw.circle(surface, outline, (cx, cy - radius // 2), radius + 2)
        pygame.draw.circle(surface, color, (cx, cy - radius // 2), radius)
        base_rect = pygame.Rect(cx - radius, cy + radius // 2, radius * 2, radius)
        pygame.draw.rect(surface, outline, base_rect.inflate(4, 4))
        pygame.draw.rect(surface, color, base_rect)
    
    def _draw_knight(self, surface, cx, cy, color, outline):
        points = [
            (cx - 15, cy + 20),
            (cx - 10, cy - 15),
            (cx + 5, cy - 20),
            (cx + 15, cy - 10),
            (cx + 10, cy + 20)
        ]
        pygame.draw.polygon(surface, outline, points, 0)
        pygame.draw.polygon(surface, color, [(p[0]-1, p[1]-1) for p in points], 0)
        pygame.draw.circle(surface, color, (cx + 8, cy - 8), 6)
    
    def _draw_bishop(self, surface, cx, cy, color, outline):
        points = [
            (cx, cy - 25),
            (cx - 12, cy + 20),
            (cx + 12, cy + 20)
        ]
        pygame.draw.polygon(surface, outline, points, 0)
        pygame.draw.polygon(surface, color, [(p[0], p[1]-1) for p in points], 0)
        pygame.draw.circle(surface, outline, (cx, cy - 22), 7)
        pygame.draw.circle(surface, color, (cx, cy - 22), 5)
        pygame.draw.line(surface, outline, (cx - 10, cy - 8), (cx + 10, cy - 8), 3)
    
    def _draw_rook(self, surface, cx, cy, color, outline):
        body_rect = pygame.Rect(cx - 12, cy - 10, 24, 30)
        pygame.draw.rect(surface, outline, body_rect.inflate(4, 4))
        pygame.draw.rect(surface, color, body_rect)
        
        for i, x_off in enumerate([-10, 0, 10]):
            rect = pygame.Rect(cx + x_off - 4, cy - 24, 8, 12)
            pygame.draw.rect(surface, outline if i % 2 == 0 else color, rect)
    
    def _draw_queen(self, surface, cx, cy, color, outline):
        body_points = [
            (cx, cy - 20),
            (cx - 15, cy + 20),
            (cx + 15, cy + 20)
        ]
        pygame.draw.polygon(surface, outline, body_points, 0)
        pygame.draw.polygon(surface, color, body_points, 0)
        
        crown_positions = [
            (cx - 12, cy - 18),
            (cx - 6, cy - 22),
            (cx, cy - 24),
            (cx + 6, cy - 22),
            (cx + 12, cy - 18)
        ]
        for pos in crown_positions:
            pygame.draw.circle(surface, outline, pos, 5)
            pygame.draw.circle(surface, color, pos, 3)
    
    def _draw_king(self, surface, cx, cy, color, outline):
        body_points = [
            (cx, cy - 15),
            (cx - 15, cy + 20),
            (cx + 15, cy + 20)
        ]
        pygame.draw.polygon(surface, outline, body_points, 0)
        pygame.draw.polygon(surface, color, body_points, 0)
        
        cross_size = 12
        pygame.draw.line(surface, outline, (cx - cross_size, cy - 20), (cx + cross_size, cy - 20), 4)
        pygame.draw.line(surface, outline, (cx, cy - 28), (cx, cy - 12), 4)
        pygame.draw.line(surface, color, (cx - cross_size, cy - 20), (cx + cross_size, cy - 20), 2)
        pygame.draw.line(surface, color, (cx, cy - 28), (cx, cy - 12), 2)
