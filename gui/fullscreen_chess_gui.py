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
            display_info = pygame.display.Info()
            flags = pygame.RESIZABLE
            if hasattr(pygame, 'WINDOWMAXIMIZED'):
                flags |= pygame.WINDOWMAXIMIZED
            self.screen = pygame.display.set_mode((int(display_info.current_w*0.9), int(display_info.current_h*0.9)), flags)
            # Use the ACTUAL window size for layout to avoid misalignment
            screen_width = self.screen.get_width()
            screen_height = self.screen.get_height()
        
        pygame.display.set_caption("Multi-Agent Chess AI - 3D Fullscreen")
        
        panel_height = 200
        self.board_area_height = screen_height - panel_height
        
        self.width = screen_width
        self.height = screen_height
        self.panel_y = self.board_area_height
        self.left_panel_width = max(240, int(screen_width * 0.18))
        self.right_panel_width = max(240, int(screen_width * 0.18))
        # Compute board size and offsets within central play area
        self._recompute_board_layout(screen_width, self.board_area_height)
        
        self.colors = {
            'light_square': (240, 217, 181),
            'dark_square': (181, 136, 99),
            'light_wood': (222, 184, 135),
            'dark_wood': (139, 90, 43),
            'selected': (186, 202, 68, 180),
            'legal_move': (100, 180, 255, 140),
            'text': (255, 255, 255),
            'panel_bg': (40, 35, 30),
            'board_frame': (101, 67, 33),
            'last_move': (120, 170, 255, 100),
            'in_check': (255, 90, 90, 120)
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
        
        self.fullscreen = fullscreen
        self.vignette = self._create_vignette(self.width, self.height)
        
        # UI state and elements
        self.ui_buttons = {}
        self.new_game_open = False
        self.new_game_mode = 'human_vs_ai'
        self.new_game_human_color = True  # True=White, False=Black
        self.new_game_difficulty = 'medium'
        
        # Animation state
        self.animating = False
        self.anim_start = 0
        self.anim_duration = 200  # ms
        self.anim_from_px = None
        self.anim_to_px = None
        self.anim_piece = None
        self.anim_to_square = None
        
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

        if self.vignette:
            self.screen.blit(self.vignette, (0, 0))
        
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
    
    def draw_legal_moves(self, moves, board):
        """Draw indicators for legal moves: dot for quiet moves, red ring/overlay for captures."""
        for move in moves:
            file = chess.square_file(move.to_square)
            rank = chess.square_rank(move.to_square)
            cell_x = self.board_offset_x + file * self.square_size
            cell_y = self.board_offset_y + (7 - rank) * self.square_size
            center_x = cell_x + self.square_size // 2
            center_y = cell_y + self.square_size // 2
            
            is_cap = board.is_capture(move)
            s = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
            if is_cap:
                # Semi-transparent red overlay with ring to indicate capture
                overlay = (255, 80, 80, 70)
                ring_color = (255, 120, 120, 200)
                pygame.draw.rect(s, overlay, pygame.Rect(0, 0, self.square_size, self.square_size))
                pygame.draw.rect(s, ring_color, pygame.Rect(3, 3, self.square_size - 6, self.square_size - 6), 4)
            else:
                # Small filled circle for quiet moves
                radius = max(4, self.square_size // 7)
                pygame.draw.circle(s, self.colors['legal_move'], 
                                   (self.square_size // 2, self.square_size // 2), radius)
                pygame.draw.circle(s, (255, 255, 255, 80), 
                                   (self.square_size // 2, self.square_size // 2), radius, 2)
            self.screen.blit(s, (cell_x, cell_y))
    
    def draw_pieces(self, board, exclude_square=None):
        """Draw all pieces with realistic 3D rendering."""
        for square in chess.SQUARES:
            if square == exclude_square:
                continue
            piece = board.piece_at(square)
            if piece:
                x, y = self.square_to_pixel(square)
                # draw a soft per-square floor shadow
                self._draw_piece_shadow(x, y)
                # avoid drawing static piece if it is currently animating to this square
                if not (self.animating and self.anim_to_square is not None and square == self.anim_to_square):
                    self.piece_renderer.draw_piece(self.screen, piece, x, y)

    def _draw_piece_shadow(self, x, y):
        s = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
        w = int(self.square_size * 0.8)
        h = int(self.square_size * 0.28)
        ox = (self.square_size - w) // 2
        oy = int(self.square_size * 0.6)
        pygame.draw.ellipse(s, (0, 0, 0, 35), (ox, oy, w, h))
        self.screen.blit(s, (x, y))

    def start_move_animation(self, from_px, to_px, piece, to_square=None):
        self.animating = True
        self.anim_start = pygame.time.get_ticks()
        self.anim_from_px = from_px
        self.anim_to_px = to_px
        self.anim_piece = piece
        self.anim_to_square = to_square
    
    def is_animating(self):
        return self.animating
    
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
        if 'human_color' in game_info:
            hc = 'White' if game_info['human_color'] == chess.WHITE else 'Black'
            hc_surface = self.font_small.render(f"Human plays as: {hc}", True, (200, 200, 160))
            self.screen.blit(hc_surface, (x_right, y_offset + 70))
        if 'difficulty' in game_info:
            diff_surface = self.font_small.render(f"Difficulty: {game_info['difficulty']}", True, (200, 220, 200))
            self.screen.blit(diff_surface, (x_right, y_offset + 100))
        if 'winner' in game_info and game_info['winner']:
            win_surface = self.font_medium.render(f"Result: {game_info['winner']}", True, (255, 215, 0))
            self.screen.blit(win_surface, (x_left, y_offset + 100))
        
        help_text = "Click piece → See moves | Drag to move | U: Undo | R: Reset | ESC/F11: Exit Fullscreen"
        help_surface = self.font_small.render(help_text, True, (120, 120, 120))
        help_x = (self.width - help_surface.get_width()) // 2
        self.screen.blit(help_surface, (help_x, self.panel_y + 150))
    
    def draw(self, board, game_info=None):
        """Main draw function."""
        self.draw_board()
        self.draw_left_panel()
        self.draw_right_panel(game_info if game_info else {}, board)
        
        if self.selected_square is not None:
            self.highlight_square(self.selected_square, 'selected')

        # Visual cues: last move and check status
        self.highlight_last_move(board)
        self.highlight_king_in_check(board)

        if self.legal_moves:
            self.draw_legal_moves(self.legal_moves, board)
        
        exclude = self.selected_square if self.dragging_piece else None
        # During animation, exclude the destination square so we can draw moving piece over it
        self.draw_pieces(board, exclude_square=exclude)
        
        if self.dragging_piece and self.drag_pos:
            piece = board.piece_at(self.selected_square)
            if piece:
                x, y = self.drag_pos
                offset = self.square_size // 2
                self.piece_renderer.draw_piece(self.screen, piece, x - offset, y - offset)
        
        # Draw animation on top
        if self.animating and self.anim_piece and self.anim_from_px and self.anim_to_px:
            t = (pygame.time.get_ticks() - self.anim_start) / max(1, self.anim_duration)
            if t >= 1.0:
                t = 1.0
                self.animating = False
            # smoothstep
            tt = t * t * (3 - 2 * t)
            x = int(self.anim_from_px[0] + (self.anim_to_px[0] - self.anim_from_px[0]) * tt)
            y = int(self.anim_from_px[1] + (self.anim_to_px[1] - self.anim_from_px[1]) * tt)
            # center the piece around square
            self.piece_renderer.draw_piece(self.screen, self.anim_piece, x, y)
        
        if game_info is None:
            game_info = {}
        self.draw_info_panel(game_info)
        
        pygame.display.flip()

    def _recompute_board_layout(self, screen_width, board_area_height):
        # central area width between side panels
        play_width = max(200, screen_width - self.left_panel_width - self.right_panel_width)
        board_size = min(play_width, board_area_height)
        self.square_size = max(20, board_size // 8)
        self.board_size = self.square_size * 8
        # center inside play area
        self.board_offset_x = self.left_panel_width + (play_width - self.board_size) // 2
        self.board_offset_y = (board_area_height - self.board_size) // 2
        self.width = screen_width
        self.panel_y = board_area_height

    def draw_left_panel(self):
        x = 0
        w = self.left_panel_width
        h = self.panel_y
        panel_rect = pygame.Rect(x, 0, w, h)
        pygame.draw.rect(self.screen, (28, 24, 20), panel_rect)
        pygame.draw.line(self.screen, (80, 70, 60), (w, 0), (w, h), 2)
        title = self.font_medium.render("Controls", True, (220, 200, 180))
        self.screen.blit(title, (x + 20, 20))
        
        btn_y = 70
        self.ui_buttons.clear()
        self._draw_button(x + 20, btn_y, w - 40, 44, "exit_game", "Exit Game", base=(180,60,60))
        btn_y += 60
        self._draw_button(x + 20, btn_y, w - 40, 44, "new_game", "New Game", base=(90,150,230))
        btn_y += 60
        
        if self.new_game_open:
            self._draw_new_game_form(x + 20, btn_y)

    def draw_right_panel(self, game_info, board):
        w = self.right_panel_width
        x = self.width - w
        h = self.panel_y
        panel_rect = pygame.Rect(x, 0, w, h)
        pygame.draw.rect(self.screen, (28, 24, 20), panel_rect)
        pygame.draw.line(self.screen, (80, 70, 60), (x, 0), (x, h), 2)
        title = self.font_medium.render("Agents", True, (220, 200, 180))
        self.screen.blit(title, (x + 20, 20))
        # Decision card
        decision = game_info.get('arbiter_decision') or {}
        cy = 60
        self._draw_card(x + 16, cy, w - 32, 110, "Last Decision",
                        [f"Agent: {decision.get('selected_agent','-')}",
                         f"Move: {decision.get('move','-')}",
                         f"Proposals: {decision.get('proposals',0)}"])
        cy += 120
        # Bars for agents, sorted by selection rate desc then name
        stats = game_info.get('agent_stats', {}) or {}
        items = []
        for name, data in stats.items():
            props = max(0, data.get('proposals', 0))
            sel = max(0, data.get('selected', 0))
            rate = (sel / props) if props > 0 else 0.0
            items.append((name, props, sel, rate))
        items.sort(key=lambda t: (-t[3], t[0]))
        # Dynamic layout to fit panel (account for name label + bar)
        available_h = h - (cy + 20)
        if available_h <= 0:
            return
        max_items = max(1, len(items))
        base_bar_h = 22
        name_h = self.font_small.get_height()
        base_gap = 10
        # Each item takes name_h + bar_h + gap
        needed = max_items * (name_h + base_bar_h + base_gap)
        if needed > available_h:
            # scale down bar height and gap, but keep minimums
            scale = available_h / needed
            bar_h = max(14, int(base_bar_h * scale))
            gap = max(4, int(base_gap * scale))
        else:
            bar_h = base_bar_h
            gap = base_gap
        # Draw
        for name, props, sel, rate in items:
            # Name label above
            name_surf = self.font_small.render(name, True, (230, 230, 230))
            self.screen.blit(name_surf, (x + 20, cy))
            cy += name_h + 4
            # Bar with percentage and counts inside
            pct = int(rate * 100)
            self._draw_progress(x + 20, cy, w - 40, bar_h, pct, None, sel, props)
            cy += bar_h + gap

    def _draw_progress(self, x, y, w, h, pct, label, selected=None, proposals=None):
        # background bar
        pygame.draw.rect(self.screen, (60, 55, 50), (x, y, w, h), border_radius=8)
        # fill
        pct_clamped = max(0, min(100, pct))
        fill_w = int(w * pct_clamped / 100)
        pygame.draw.rect(self.screen, (100, 170, 120), (x, y, fill_w, h), border_radius=8)
        # Text inside bar: percentage and optional (sel/props)
        center_text = f"{pct_clamped}%"
        if selected is not None and proposals is not None:
            center_text += f"  ({selected}/{proposals})"
        txt_surf = self.font_small.render(center_text, True, (20, 20, 20))
        self.screen.blit(txt_surf, (x + (w - txt_surf.get_width()) // 2, y + (h - txt_surf.get_height()) // 2))

    def _truncate_text(self, text, max_width):
        # Simple ellipsis truncation based on rendered width
        surf = self.font_small.render(text, True, (0, 0, 0))
        if surf.get_width() <= max_width:
            return text
        ell = '...'
        for cut in range(len(text), 0, -1):
            t = text[:cut] + ell
            if self.font_small.render(t, True, (0, 0, 0)).get_width() <= max_width:
                return t
        return ell

    def _draw_card(self, x, y, w, h, title, lines):
        # Card background with subtle shadow/border
        shadow = pygame.Rect(x + 2, y + 3, w, h)
        pygame.draw.rect(self.screen, (0, 0, 0, 40), shadow, border_radius=10)
        rect = pygame.Rect(x, y, w, h)
        pygame.draw.rect(self.screen, (45, 40, 35), rect, border_radius=10)
        pygame.draw.rect(self.screen, (80, 70, 60), rect, 1, border_radius=10)
        t = self.font_small.render(title, True, (220, 210, 190))
        self.screen.blit(t, (x + 10, y + 8))
        ly = y + 32
        for line in lines:
            lsurf = self.font_small.render(line, True, (200, 195, 185))
            self.screen.blit(lsurf, (x + 10, ly))
            ly += 20

    def _draw_button(self, x, y, w, h, key, text, base=(120,120,120)):
        # 3D style button
        top = tuple(min(255, int(c * 1.15)) for c in base)
        bottom = tuple(max(0, int(c * 0.7)) for c in base)
        rect = pygame.Rect(x, y, w, h)
        for i in range(h):
            t = i / max(1, h-1)
            color = (
                int(top[0] * (1 - t) + bottom[0] * t),
                int(top[1] * (1 - t) + bottom[1] * t),
                int(top[2] * (1 - t) + bottom[2] * t),
            )
            pygame.draw.line(self.screen, color, (x, y + i), (x + w, y + i))
        pygame.draw.rect(self.screen, (0,0,0), rect, 2, border_radius=8)
        label = self.font_small.render(text, True, (20, 20, 20))
        self.screen.blit(label, (x + (w - label.get_width()) // 2, y + (h - label.get_height()) // 2))
        self.ui_buttons[key] = rect

    def _draw_toggle_group(self, x, y, w, label, options, current_key):
        lbl = self.font_small.render(label, True, (220, 200, 180))
        self.screen.blit(lbl, (x, y))
        y += 28
        btn_w = (w - 10) // 2
        for idx, (key, text) in enumerate(options):
            bx = x + (idx % 2) * (btn_w + 10)
            by = y + (idx // 2) * 46
            active = (current_key == key)
            base = (90, 180, 120) if active else (100, 100, 100)
            self._draw_button(bx, by, btn_w, 38, f"opt_{label}_{key}", text, base)
        return y + ((len(options) + 1) // 2) * 46

    def _draw_new_game_form(self, x, y):
        w = self.left_panel_width - 40
        # Mode
        y = self._draw_toggle_group(x, y, w, "Mode", [("human_vs_ai","Human vs AI"),("ai_vs_ai","AI vs AI")], self.new_game_mode)
        y += 8
        # Color
        y = self._draw_toggle_group(x, y, w, "Human Plays", [("white","White"),("black","Black")], 'white' if self.new_game_human_color else 'black')
        y += 8
        # Difficulty
        y = self._draw_toggle_group(x, y, w, "Difficulty", [("easy","Easy"),("medium","Medium"),("hard","Hard"),("extreme","Extreme")], self.new_game_difficulty)
        y += 12
        # Apply/Cancel
        self._draw_button(x, y, (w - 10)//2, 40, "apply_new_game", "Start", base=(90,200,120))
        self._draw_button(x + (w + 10)//2, y, (w - 10)//2, 40, "cancel_new_game", "Cancel", base=(180,100,100))

    def handle_ui_click(self, pos):
        # Check button hits
        for key, rect in self.ui_buttons.items():
            if rect.collidepoint(pos):
                if key == 'exit_game':
                    return {'type': 'exit_game'}
                if key == 'new_game':
                    self.new_game_open = True
                    return {'type': 'open_new_game'}
                if key.startswith('opt_Mode_'):
                    self.new_game_mode = key.split('_')[-1]
                    return None
                if key.startswith('opt_Human Plays_'):
                    self.new_game_human_color = (key.split('_')[-1] == 'white')
                    return None
                if key.startswith('opt_Difficulty_'):
                    self.new_game_difficulty = key.split('_')[-1]
                    return None
                if key == 'apply_new_game':
                    self.new_game_open = False
                    return {'type': 'apply_new_game', 'mode': self.new_game_mode, 'human_color': self.new_game_human_color, 'difficulty': self.new_game_difficulty}
                if key == 'cancel_new_game':
                    self.new_game_open = False
                    return {'type': 'cancel_new_game'}
        return None

    def highlight_last_move(self, board):
        """Highlight from and to squares of the last move."""
        if len(board.move_stack) == 0:
            return
        last = board.move_stack[-1]
        for sq in [last.from_square, last.to_square]:
            file = chess.square_file(sq)
            rank = chess.square_rank(sq)
            x = self.board_offset_x + file * self.square_size
            y = self.board_offset_y + (7 - rank) * self.square_size
            s = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
            s.fill(self.colors['last_move'])
            self.screen.blit(s, (x, y))

    def highlight_king_in_check(self, board):
        """Highlight king square if the side to move is in check."""
        if not board.is_check():
            return
        king_square = board.king(board.turn)
        if king_square is None:
            return
        file = chess.square_file(king_square)
        rank = chess.square_rank(king_square)
        x = self.board_offset_x + file * self.square_size
        y = self.board_offset_y + (7 - rank) * self.square_size
        s = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
        s.fill(self.colors['in_check'])
        pygame.draw.rect(s, (255, 120, 120, 200), pygame.Rect(3, 3, self.square_size - 6, self.square_size - 6), 4)
        self.screen.blit(s, (x, y))

    def _create_vignette(self, width, height):
        """Create a subtle dark vignette around screen edges."""
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        edge = max(20, min(width, height) // 10)
        # Draw multiple expanding rectangles with increasing alpha for gradient effect
        steps = 6
        for i in range(steps):
            alpha = int(20 + (i / (steps - 1)) * 60)
            inset = int((i + 1) * (edge / steps))
            rect = pygame.Rect(inset, inset, width - 2 * inset, height - 2 * inset)
            pygame.draw.rect(surf, (0, 0, 0, alpha), rect, width=0, border_radius=20)
        return surf
    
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
    
    def handle_window_resize(self, width, height):
        """Recalculate layout and surfaces when window size changes."""
        if self.fullscreen:
            return
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)
        panel_height = 200
        self.board_area_height = height - panel_height
        self.left_panel_width = max(240, int(width * 0.18))
        self.right_panel_width = max(240, int(width * 0.18))
        self._recompute_board_layout(width, self.board_area_height)
        self.piece_renderer = RealisticPieceRenderer(self.square_size)
        self.font_large = pygame.font.Font(None, int(48 * (height / 900)))
        self.font_medium = pygame.font.Font(None, int(36 * (height / 900)))
        self.font_small = pygame.font.Font(None, int(28 * (height / 900)))
        self.board_texture = self._create_board_texture()
        self.vignette = self._create_vignette(self.width, self.height)
    
    def toggle_fullscreen(self):
        """Toggle between fullscreen and resizable windowed mode."""
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            self.width = self.screen.get_width()
            self.height = self.screen.get_height()
        else:
            self.width = max(800, min(self.width, 3840))
            self.height = max(600, min(self.height, 2160))
            self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
        panel_height = 200
        self.board_area_height = self.height - panel_height
        self.left_panel_width = max(240, int(self.width * 0.18))
        self.right_panel_width = max(240, int(self.width * 0.18))
        self._recompute_board_layout(self.width, self.board_area_height)
        self.piece_renderer = RealisticPieceRenderer(self.square_size)
        self.font_large = pygame.font.Font(None, int(48 * (self.height / 900)))
        self.font_medium = pygame.font.Font(None, int(36 * (self.height / 900)))
        self.font_small = pygame.font.Font(None, int(28 * (self.height / 900)))
        self.board_texture = self._create_board_texture()
        self.vignette = self._create_vignette(self.width, self.height)
