import pygame
import chess
import math
import random
import os

class RealisticPieceRenderer:
    """Renders 3D-style chess pieces with shading, gradients, and realistic effects."""
    
    def __init__(self, square_size=100):
        self.square_size = square_size
        self.piece_size = int(square_size * 0.9)
        self.cache = {}
        self.assets_dir = os.path.join(os.path.dirname(__file__), 'pieces')
        self.light_dir = (-1, -1)  # up-left light for directional shadow
        
    def draw_piece(self, surface, piece, x, y):
        """Draw a realistic 3D chess piece."""
        piece_key = (piece.symbol(), self.square_size)
        
        if piece_key not in self.cache:
            self.cache[piece_key] = self._create_piece_surface(piece)
        
        piece_surface = self.cache[piece_key]
        offset = (self.square_size - self.piece_size) // 2
        surface.blit(piece_surface, (x + offset, y + offset))
    
    def _create_gradient(self, size, base_color, is_white):
        """Create a radial gradient for 3D effect."""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        
        for r in range(size // 2, 0, -1):
            factor = r / (size // 2)
            if is_white:
                color = (
                    min(255, int(base_color[0] * (0.6 + 0.4 * factor))),
                    min(255, int(base_color[1] * (0.6 + 0.4 * factor))),
                    min(255, int(base_color[2] * (0.6 + 0.4 * factor)))
                )
            else:
                color = (
                    int(base_color[0] * (0.3 + 0.7 * factor)),
                    int(base_color[1] * (0.3 + 0.7 * factor)),
                    int(base_color[2] * (0.3 + 0.7 * factor))
                )
            pygame.draw.circle(surface, color, (center, center), r)
        
        return surface
    
    def _create_piece_surface(self, piece):
        """Create a realistic 3D surface for the piece."""
        img = self._try_load_image(piece)
        if img is not None:
            surface = pygame.Surface((self.piece_size, self.piece_size), pygame.SRCALPHA)
            surface.blit(img, (0, 0))
            self._add_directional_shadow(surface, piece.color == chess.WHITE)
            return surface
        surface = pygame.Surface((self.piece_size, self.piece_size), pygame.SRCALPHA)
        center_x = self.piece_size // 2
        center_y = self.piece_size // 2
        
        is_white = piece.color == chess.WHITE
        
        if is_white:
            base_color = (245, 245, 235)
            shadow_color = (180, 180, 170)
            highlight_color = (255, 255, 250)
        else:
            base_color = (45, 35, 30)
            shadow_color = (15, 10, 8)
            highlight_color = (80, 70, 65)
        
        piece_type = piece.piece_type
        
        if piece_type == chess.PAWN:
            self._draw_pawn_3d(surface, center_x, center_y, base_color, shadow_color, highlight_color, is_white)
        elif piece_type == chess.KNIGHT:
            self._draw_knight_3d(surface, center_x, center_y, base_color, shadow_color, highlight_color, is_white)
        elif piece_type == chess.BISHOP:
            self._draw_bishop_3d(surface, center_x, center_y, base_color, shadow_color, highlight_color, is_white)
        elif piece_type == chess.ROOK:
            self._draw_rook_3d(surface, center_x, center_y, base_color, shadow_color, highlight_color, is_white)
        elif piece_type == chess.QUEEN:
            self._draw_queen_3d(surface, center_x, center_y, base_color, shadow_color, highlight_color, is_white)
        elif piece_type == chess.KING:
            self._draw_king_3d(surface, center_x, center_y, base_color, shadow_color, highlight_color, is_white)
        
        self._add_shadow(surface, is_white)
        
        return surface

    def _try_load_image(self, piece):
        code_map = {
            chess.PAWN: 'p', chess.KNIGHT: 'n', chess.BISHOP: 'b',
            chess.ROOK: 'r', chess.QUEEN: 'q', chess.KING: 'k'
        }
        prefix = 'w' if piece.color == chess.WHITE else 'b'
        code = code_map.get(piece.piece_type)
        if code is None:
            return None
        filename = f"{prefix}{code}.png"
        path = os.path.join(self.assets_dir, filename)
        if not os.path.exists(path):
            return None
        try:
            img = pygame.image.load(path).convert_alpha()
            img = pygame.transform.smoothscale(img, (self.piece_size, self.piece_size))
            return img
        except Exception:
            return None
    
    def _add_shadow(self, surface, is_white):
        """Add a ground shadow beneath the piece."""
        shadow_surface = pygame.Surface((self.piece_size, self.piece_size // 6), pygame.SRCALPHA)
        shadow_color = (0, 0, 0, 60) if is_white else (0, 0, 0, 80)
        
        for i in range(self.piece_size):
            alpha = int(40 * (1 - abs(i - self.piece_size // 2) / (self.piece_size // 2)))
            pygame.draw.line(shadow_surface, (0, 0, 0, alpha), (i, 0), (i, shadow_surface.get_height()))
        
        surface.blit(shadow_surface, (0, self.piece_size - shadow_surface.get_height()))
    
    def _draw_gradient_circle(self, surface, cx, cy, radius, base_color, is_white):
        """Draw a sphere-like circle with gradient."""
        light_offset_x = -radius // 3
        light_offset_y = -radius // 3
        
        for r in range(radius, 0, -1):
            dist = math.sqrt(light_offset_x**2 + light_offset_y**2)
            factor = 1 - (r / radius) * 0.4
            
            if is_white:
                color = (
                    min(255, int(base_color[0] * (0.7 + 0.3 * factor))),
                    min(255, int(base_color[1] * (0.7 + 0.3 * factor))),
                    min(255, int(base_color[2] * (0.7 + 0.3 * factor)))
                )
            else:
                color = (
                    max(0, int(base_color[0] * (0.5 + 0.5 * factor))),
                    max(0, int(base_color[1] * (0.5 + 0.5 * factor))),
                    max(0, int(base_color[2] * (0.5 + 0.5 * factor)))
                )
            
            pygame.draw.circle(surface, color, (cx, cy), r)
        
        highlight_radius = max(2, radius // 5)
        pygame.draw.circle(surface, (255, 255, 255, 150) if is_white else (100, 100, 100, 100), 
                          (cx + light_offset_x, cy + light_offset_y), highlight_radius)
    
    def _draw_pawn_3d(self, surface, cx, cy, color, shadow, highlight, is_white):
        """Draw a 3D pawn with realistic shading."""
        radius = self.piece_size // 5
        
        base_width = int(radius * 2.5)
        base_height = int(radius * 0.8)
        stem_width = int(radius * 1.2)
        stem_height = int(radius * 1.8)
        
        for i in range(base_height):
            factor = i / base_height
            shade = self._blend_color(shadow, color, factor)
            pygame.draw.ellipse(surface, shade, 
                              (cx - base_width // 2, cy + stem_height + i, base_width, base_height // 2))
        
        for i in range(stem_height):
            factor = i / stem_height
            shade = self._blend_color(color, shadow, factor * 0.5)
            width = stem_width + int((base_width - stem_width) * (i / stem_height))
            pygame.draw.ellipse(surface, shade, 
                              (cx - width // 2, cy + i, width, stem_width // 2))
        
        self._draw_gradient_circle(surface, cx, cy, radius, color, is_white)
    
    def _draw_knight_3d(self, surface, cx, cy, color, shadow, highlight, is_white):
        """Draw a 3D knight with horse head."""
        scale = self.piece_size / 100
        
        points_base = [
            (cx - 20 * scale, cy + 25 * scale),
            (cx - 18 * scale, cy - 5 * scale),
            (cx - 5 * scale, cy - 25 * scale),
            (cx + 10 * scale, cy - 20 * scale),
            (cx + 18 * scale, cy - 8 * scale),
            (cx + 15 * scale, cy + 25 * scale)
        ]
        
        points_shadow = [(p[0] + 2, p[1] + 2) for p in points_base]
        pygame.draw.polygon(surface, shadow, points_shadow)
        pygame.draw.polygon(surface, color, points_base)
        
        for i, point in enumerate(points_base[:-1]):
            next_point = points_base[i + 1]
            mid_color = self._blend_color(color, highlight, 0.3)
            pygame.draw.line(surface, mid_color, point, next_point, 2)
        
        eye_x, eye_y = int(cx + 10 * scale), int(cy - 10 * scale)
        pygame.draw.circle(surface, shadow, (eye_x, eye_y), int(3 * scale))
        
        ear_points = [(cx + 8 * scale, cy - 22 * scale), (cx + 12 * scale, cy - 18 * scale), 
                     (cx + 6 * scale, cy - 18 * scale)]
        pygame.draw.polygon(surface, highlight, ear_points)
    
    def _draw_bishop_3d(self, surface, cx, cy, color, shadow, highlight, is_white):
        """Draw a 3D bishop with miter."""
        scale = self.piece_size / 100
        base_width = int(30 * scale)
        
        for y in range(int(25 * scale)):
            factor = y / (25 * scale)
            width = int(base_width * (1 - 0.6 * factor))
            shade = self._blend_color(shadow, color, factor)
            pygame.draw.ellipse(surface, shade, 
                              (cx - width // 2, cy + y - 5 * scale, width, 8 * scale))
        
        points = [
            (cx, cy - 30 * scale),
            (cx - 18 * scale, cy + 25 * scale),
            (cx + 18 * scale, cy + 25 * scale)
        ]
        
        for i in range(len(points)):
            p1 = points[i]
            p2 = points[(i + 1) % len(points)]
            shade = self._blend_color(color, shadow if i % 2 == 0 else highlight, 0.3)
            pygame.draw.line(surface, shade, p1, p2, 3)
        
        pygame.draw.polygon(surface, color, points)
        
        self._draw_gradient_circle(surface, cx, int(cy - 28 * scale), int(6 * scale), highlight, is_white)
        pygame.draw.line(surface, shadow, (cx - 12 * scale, cy - 5 * scale), 
                        (cx + 12 * scale, cy - 5 * scale), 3)
    
    def _draw_rook_3d(self, surface, cx, cy, color, shadow, highlight, is_white):
        """Draw a 3D rook with castle battlements."""
        scale = self.piece_size / 100
        body_width = int(28 * scale)
        body_height = int(35 * scale)
        
        for y in range(body_height):
            factor = y / body_height
            width = int(body_width * (0.85 + 0.15 * factor))
            shade = self._blend_color(color, shadow, factor * 0.3)
            pygame.draw.rect(surface, shade, 
                           (cx - width // 2, cy - 15 * scale + y, width, 2))
        
        battlement_width = int(9 * scale)
        battlement_height = int(12 * scale)
        positions = [-15 * scale, -3 * scale, 9 * scale]
        
        for i, x_off in enumerate(positions):
            shade = color if i % 2 == 0 else highlight
            rect = pygame.Rect(cx + x_off, cy - 30 * scale, battlement_width, battlement_height)
            pygame.draw.rect(surface, shadow, rect.move(1, 1))
            pygame.draw.rect(surface, shade, rect)
            pygame.draw.rect(surface, highlight, rect, 1)
    
    def _draw_queen_3d(self, surface, cx, cy, color, shadow, highlight, is_white):
        """Draw a 3D queen with crown."""
        scale = self.piece_size / 100
        
        body_points = [
            (cx, cy - 25 * scale),
            (cx - 22 * scale, cy + 25 * scale),
            (cx + 22 * scale, cy + 25 * scale)
        ]
        
        for i in range(len(body_points)):
            p1 = body_points[i]
            p2 = body_points[(i + 1) % len(body_points)]
            shade = self._blend_color(color if i == 0 else shadow, highlight, 0.2)
            pygame.draw.line(surface, shade, p1, p2, 4)
        
        pygame.draw.polygon(surface, color, body_points)
        
        crown_positions = [
            (cx - 16 * scale, cy - 20 * scale),
            (cx - 8 * scale, cy - 28 * scale),
            (cx, cy - 32 * scale),
            (cx + 8 * scale, cy - 28 * scale),
            (cx + 16 * scale, cy - 20 * scale)
        ]
        
        for i, pos in enumerate(crown_positions):
            radius = int(6 * scale) if i == 2 else int(5 * scale)
            self._draw_gradient_circle(surface, int(pos[0]), int(pos[1]), radius, 
                                       highlight if i % 2 == 0 else color, is_white)
    
    def _draw_king_3d(self, surface, cx, cy, color, shadow, highlight, is_white):
        """Draw a 3D king with cross."""
        scale = self.piece_size / 100
        
        body_points = [
            (cx, cy - 20 * scale),
            (cx - 22 * scale, cy + 25 * scale),
            (cx + 22 * scale, cy + 25 * scale)
        ]
        
        pygame.draw.polygon(surface, shadow, [(p[0] + 1, p[1] + 1) for p in body_points])
        pygame.draw.polygon(surface, color, body_points)
        
        cross_size = int(15 * scale)
        cross_width = int(4 * scale)
        cross_y = cy - 28 * scale
        
        h_bar = pygame.Rect(cx - cross_size, cross_y - cross_width // 2, cross_size * 2, cross_width)
        v_bar = pygame.Rect(cx - cross_width // 2, cross_y - cross_size, cross_width, cross_size * 2)
        
        pygame.draw.rect(surface, shadow, h_bar.move(1, 1), border_radius=2)
        pygame.draw.rect(surface, shadow, v_bar.move(1, 1), border_radius=2)
        pygame.draw.rect(surface, highlight, h_bar, border_radius=2)
        pygame.draw.rect(surface, highlight, v_bar, border_radius=2)
        pygame.draw.rect(surface, color, h_bar.inflate(-2, -1), border_radius=1)
        pygame.draw.rect(surface, color, v_bar.inflate(-1, -2), border_radius=1)
    
    def _apply_texture(self, surface, is_white):
        w, h = surface.get_size()
        tex = pygame.Surface((w, h), pygame.SRCALPHA)
        rng = random.Random(1234 if is_white else 5678)
        dots = max(80, (w * h) // 60)
        for _ in range(dots):
            x = rng.randrange(w)
            y = rng.randrange(h)
            if is_white:
                c = (255, 255, 255, rng.randrange(10, 22))
            else:
                base = rng.randrange(40, 70)
                c = (base, base - 5, base - 8, rng.randrange(14, 28))
            tex.set_at((x, y), c)
        surface.blit(tex, (0, 0))

    def _add_rim_light(self, surface, is_white):
        w, h = surface.get_size()
        ring = pygame.Surface((w, h), pygame.SRCALPHA)
        color = (255, 255, 255, 70) if is_white else (180, 160, 140, 60)
        rx = int(w * 0.12)
        ry = int(h * 0.10)
        rw = int(w * 0.76)
        rh = int(h * 0.45)
        pygame.draw.ellipse(ring, color, (rx, ry, rw, rh), 2)
        surface.blit(ring, (0, 0))
    
    def _add_directional_shadow(self, surface, is_white):
        # softer, offset shadow based on a directional light
        w, h = surface.get_size()
        shadow = pygame.Surface((w, h), pygame.SRCALPHA)
        dx, dy = self.light_dir
        offset_x = int(-dx * 4)
        offset_y = int(-dy * 6)
        alpha = 60 if is_white else 80
        for i in range(6):
            a = max(0, alpha - i * 10)
            pygame.draw.ellipse(
                shadow,
                (0, 0, 0, a),
                (offset_x - i, h - h // 6 + offset_y + i, w, h // 6),
            )
        surface.blit(shadow, (0, 0))
    
    def _blend_color(self, color1, color2, factor):
        """Blend two colors based on factor (0-1)."""
        return (
            int(color1[0] * (1 - factor) + color2[0] * factor),
            int(color1[1] * (1 - factor) + color2[1] * factor),
            int(color1[2] * (1 - factor) + color2[2] * factor)
        )
