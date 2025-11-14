import pygame

from const import *
from board import Board
from dragger import Dragger
from config import Config
from square import Square

class Game:

    def __init__(self):
        self.next_player = 'white'
        self.hovered_sqr = None
        self.board = Board()
        self.dragger = Dragger()
        self.config = Config()
        self.game_over = False
        self.winner = None
        self.game_result = None  # 'checkmate', 'stalemate', 'insufficient_material', 'fifty_move', 'threefold'
        self.move_history = []  # List of (move, piece_name, captured, notation)
        self.captured_pieces = {'white': [], 'black': []}
        self.position_history = []  # For threefold repetition
        self.halfmove_clock = 0  # For 50-move rule
        self.game_mode = None  # 'single' or 'multi'
        self.ai_color = 'black'  # AI plays black in single player

    # blit methods

    def show_bg(self, surface):
        theme = self.config.theme
        
        for row in range(ROWS):
            for col in range(COLS):
                # color
                color = theme.bg.light if (row + col) % 2 == 0 else theme.bg.dark
                # rect
                rect = (col * SQSIZE, row * SQSIZE, SQSIZE, SQSIZE)
                # blit
                pygame.draw.rect(surface, color, rect)

                # row coordinates
                if col == 0:
                    # color
                    color = theme.bg.dark if row % 2 == 0 else theme.bg.light
                    # label
                    lbl = self.config.font.render(str(ROWS-row), 1, color)
                    lbl_pos = (5, 5 + row * SQSIZE)
                    # blit
                    surface.blit(lbl, lbl_pos)

                # col coordinates
                if row == 7:
                    # color
                    color = theme.bg.dark if (row + col) % 2 == 0 else theme.bg.light
                    # label
                    lbl = self.config.font.render(Square.get_alphacol(col), 1, color)
                    lbl_pos = (col * SQSIZE + SQSIZE - 20, HEIGHT - 20)
                    # blit
                    surface.blit(lbl, lbl_pos)

    def show_pieces(self, surface):
        for row in range(ROWS):
            for col in range(COLS):
                # piece ?
                if self.board.squares[row][col].has_piece():
                    piece = self.board.squares[row][col].piece
                    
                    # all pieces except dragger piece
                    if piece is not self.dragger.piece:
                        piece.set_texture(size=80)
                        img = pygame.image.load(piece.texture)
                        img_center = col * SQSIZE + SQSIZE // 2, row * SQSIZE + SQSIZE // 2
                        piece.texture_rect = img.get_rect(center=img_center)
                        surface.blit(img, piece.texture_rect)

    def show_moves(self, surface):
        theme = self.config.theme

        if self.dragger.dragging:
            piece = self.dragger.piece

            # loop all valid moves
            for move in piece.moves:
                # color
                color = theme.moves.light if (move.final.row + move.final.col) % 2 == 0 else theme.moves.dark
                # rect
                rect = (move.final.col * SQSIZE, move.final.row * SQSIZE, SQSIZE, SQSIZE)
                # blit
                pygame.draw.rect(surface, color, rect)

    def show_last_move(self, surface):
        theme = self.config.theme

        if self.board.last_move:
            initial = self.board.last_move.initial
            final = self.board.last_move.final

            for pos in [initial, final]:
                # color
                color = theme.trace.light if (pos.row + pos.col) % 2 == 0 else theme.trace.dark
                # rect
                rect = (pos.col * SQSIZE, pos.row * SQSIZE, SQSIZE, SQSIZE)
                # blit
                pygame.draw.rect(surface, color, rect)

    def show_hover(self, surface):
        if self.hovered_sqr:
            # color
            color = (180, 180, 180)
            # rect
            rect = (self.hovered_sqr.col * SQSIZE, self.hovered_sqr.row * SQSIZE, SQSIZE, SQSIZE)
            # blit
            pygame.draw.rect(surface, color, rect, width=3)

    # other methods

    def next_turn(self):
        self.next_player = 'white' if self.next_player == 'black' else 'black'

    def set_hover(self, row, col):
        self.hovered_sqr = self.board.squares[row][col]

    def change_theme(self):
        self.config.change_theme()

    def play_sound(self, captured=False):
        if captured:
            self.config.capture_sound.play()
        else:
            self.config.move_sound.play()

    def reset(self):
        self.__init__()

    def record_move(self, piece, move, captured_piece=None):
        """Record a move in the history"""
        notation = self.get_algebraic_notation(piece, move, captured_piece)
        self.move_history.append({
            'move': move,
            'piece': piece.name,
            'color': piece.color,
            'captured': captured_piece.name if captured_piece else None,
            'notation': notation
        })

        # Record position for threefold repetition
        position_key = self.get_position_key()
        self.position_history.append(position_key)

        # Update halfmove clock for 50-move rule
        if isinstance(piece, __import__('piece').Pawn) or captured_piece:
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1

    def get_algebraic_notation(self, piece, move, captured=None):
        """Generate algebraic notation for a move"""
        from piece import Pawn, King

        notation = ""

        # Piece letter (empty for pawns)
        if not isinstance(piece, Pawn):
            notation += piece.name[0].upper()

        # Capture notation
        if captured:
            if isinstance(piece, Pawn):
                notation += Square.get_alphacol(move.initial.col)
            notation += "x"

        # Destination square
        notation += Square.get_alphacol(move.final.col)
        notation += str(8 - move.final.row)

        # Castling
        if isinstance(piece, King) and abs(move.initial.col - move.final.col) == 2:
            if move.final.col == 6:
                notation = "O-O"
            else:
                notation = "O-O-O"

        return notation

    def get_position_key(self):
        """Generate a unique key for the current board position"""
        key = ""
        for row in range(8):
            for col in range(8):
                square = self.board.squares[row][col]
                if square.has_piece():
                    piece = square.piece
                    key += f"{piece.color[0]}{piece.name[0]}{row}{col};"
                else:
                    key += "."
        return key

    def check_game_over(self):
        """Check if the game is over and update game state"""
        if self.game_over:
            return True

        # Check for checkmate
        if self.board.is_checkmate(self.next_player):
            self.game_over = True
            self.winner = 'white' if self.next_player == 'black' else 'black'
            self.game_result = 'checkmate'
            return True

        # Check for stalemate
        if self.board.is_stalemate(self.next_player):
            self.game_over = True
            self.winner = None
            self.game_result = 'stalemate'
            return True

        # Check for insufficient material
        if self.board.is_insufficient_material():
            self.game_over = True
            self.winner = None
            self.game_result = 'insufficient_material'
            return True

        # Check for 50-move rule
        if self.halfmove_clock >= 100:  # 50 moves per player = 100 halfmoves
            self.game_over = True
            self.winner = None
            self.game_result = 'fifty_move'
            return True

        # Check for threefold repetition
        if len(self.position_history) > 0 and self.position_history.count(self.position_history[-1]) >= 3:
            self.game_over = True
            self.winner = None
            self.game_result = 'threefold'
            return True

        return False

    def show_game_over(self, surface):
        """Display game over message"""
        if not self.game_over:
            return

        # Semi-transparent overlay
        overlay = pygame.Surface((800, 800))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))

        # Game over text
        font_large = pygame.font.SysFont('monospace', 48, bold=True)
        font_small = pygame.font.SysFont('monospace', 24, bold=True)

        if self.game_result == 'checkmate':
            text = f"{self.winner.upper()} WINS!"
            subtext = "Checkmate"
        elif self.game_result == 'stalemate':
            text = "DRAW"
            subtext = "Stalemate"
        elif self.game_result == 'insufficient_material':
            text = "DRAW"
            subtext = "Insufficient Material"
        elif self.game_result == 'fifty_move':
            text = "DRAW"
            subtext = "Fifty Move Rule"
        elif self.game_result == 'threefold':
            text = "DRAW"
            subtext = "Threefold Repetition"
        else:
            text = "GAME OVER"
            subtext = ""

        # Render text
        text_surface = font_large.render(text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(400, 350))
        surface.blit(text_surface, text_rect)

        subtext_surface = font_small.render(subtext, True, (200, 200, 200))
        subtext_rect = subtext_surface.get_rect(center=(400, 410))
        surface.blit(subtext_surface, subtext_rect)

        # Instructions
        inst_surface = font_small.render("Press R to restart", True, (150, 150, 150))
        inst_rect = inst_surface.get_rect(center=(400, 470))
        surface.blit(inst_surface, inst_rect)

    def show_move_history(self, surface):
        """Display move history on the right side"""
        font = pygame.font.SysFont('monospace', 14, bold=True)

        # Panel background
        panel_rect = pygame.Rect(810, 0, 190, 800)
        pygame.draw.rect(surface, (40, 40, 40), panel_rect)

        # Title
        title = font.render("Move History", True, (255, 255, 255))
        surface.blit(title, (820, 10))

        # Display last 40 moves
        start_y = 40
        for i, move_data in enumerate(self.move_history[-40:]):
            move_num = len(self.move_history) - 40 + i + 1
            if move_num < 1:
                continue

            text = f"{move_num}. {move_data['notation']}"
            color = (255, 255, 255) if move_data['color'] == 'white' else (180, 180, 180)
            move_text = font.render(text, True, color)
            surface.blit(move_text, (820, start_y + i * 18))

    def show_captured_pieces(self, surface):
        """Display captured pieces"""
        from piece import Pawn, Knight, Bishop, Rook, Queen

        font = pygame.font.SysFont('monospace', 14, bold=True)

        # Title for white captures (black pieces captured)
        white_title = font.render("White Captured:", True, (255, 255, 255))
        surface.blit(white_title, (10, 810))

        # Display captured black pieces
        x_offset = 10
        for piece_name in self.captured_pieces['white']:
            piece_text = font.render(self.get_piece_symbol(piece_name), True, (100, 100, 100))
            surface.blit(piece_text, (x_offset, 830))
            x_offset += 25

        # Title for black captures (white pieces captured)
        black_title = font.render("Black Captured:", True, (255, 255, 255))
        surface.blit(black_title, (400, 810))

        # Display captured white pieces
        x_offset = 400
        for piece_name in self.captured_pieces['black']:
            piece_text = font.render(self.get_piece_symbol(piece_name), True, (200, 200, 200))
            surface.blit(piece_text, (x_offset, 830))
            x_offset += 25

    def get_piece_symbol(self, piece_name):
        """Get chess piece symbol"""
        symbols = {
            'pawn': '♟',
            'knight': '♞',
            'bishop': '♝',
            'rook': '♜',
            'queen': '♛',
            'king': '♚'
        }
        return symbols.get(piece_name, piece_name[0].upper())

    def show_status(self, surface):
        """Display current game status"""
        font = pygame.font.SysFont('monospace', 16, bold=True)

        # Current turn
        turn_text = f"Turn: {self.next_player.upper()}"
        turn_surface = font.render(turn_text, True, (255, 255, 255))

        # Check status
        if self.board.is_in_check(self.next_player):
            check_text = "CHECK!"
            check_surface = font.render(check_text, True, (255, 0, 0))
            surface.blit(check_surface, (350, 5))

        surface.blit(turn_surface, (10, 5))