import pygame
from const import *

class Menu:
    """Main menu for selecting game mode"""

    def __init__(self, screen):
        self.screen = screen
        self.font_large = pygame.font.SysFont('monospace', 48, bold=True)
        self.font_medium = pygame.font.SysFont('monospace', 32, bold=True)
        self.font_small = pygame.font.SysFont('monospace', 20, bold=True)

        # Menu options
        self.options = [
            {'text': 'Single Player', 'mode': 'single'},
            {'text': 'Two Players', 'mode': 'multi'}
        ]

        self.selected = 0

    def show(self):
        """Display the menu and return selected game mode"""
        clock = pygame.time.Clock()

        while True:
            # Background
            self.screen.fill((30, 30, 30))

            # Title
            title = self.font_large.render("CHESS GAME", True, (255, 255, 255))
            title_rect = title.get_rect(center=(WIDTH // 2, 150))
            self.screen.blit(title, title_rect)

            # Menu options
            for i, option in enumerate(self.options):
                color = (255, 215, 0) if i == self.selected else (200, 200, 200)
                text = self.font_medium.render(option['text'], True, color)
                text_rect = text.get_rect(center=(WIDTH // 2, 300 + i * 80))
                self.screen.blit(text, text_rect)

                # Highlight selected
                if i == self.selected:
                    pygame.draw.rect(self.screen, (255, 215, 0), text_rect.inflate(20, 10), 3)

            # Instructions
            inst_text = "Use Arrow Keys to select, Enter to start"
            inst = self.font_small.render(inst_text, True, (150, 150, 150))
            inst_rect = inst.get_rect(center=(WIDTH // 2, 500))
            self.screen.blit(inst, inst_rect)

            # Controls
            controls_text = "Controls: T - Change Theme | R - Restart | U - Undo"
            controls = self.font_small.render(controls_text, True, (120, 120, 120))
            controls_rect = controls.get_rect(center=(WIDTH // 2, 550))
            self.screen.blit(controls, controls_rect)

            pygame.display.update()

            # Event handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected = (self.selected - 1) % len(self.options)
                    elif event.key == pygame.K_DOWN:
                        self.selected = (self.selected + 1) % len(self.options)
                    elif event.key == pygame.K_RETURN:
                        return self.options[self.selected]['mode']
                    elif event.key == pygame.K_ESCAPE:
                        return None

            clock.tick(60)


class PromotionDialog:
    """Dialog for pawn promotion piece selection"""

    def __init__(self, screen, color):
        self.screen = screen
        self.color = color
        self.font = pygame.font.SysFont('monospace', 24, bold=True)
        self.pieces = ['queen', 'rook', 'bishop', 'knight']
        self.selected = 0

    def show(self):
        """Display promotion dialog and return selected piece"""
        from piece import Queen, Rook, Bishop, Knight

        clock = pygame.time.Clock()

        while True:
            # Semi-transparent overlay
            overlay = pygame.Surface((BOARD_WIDTH, BOARD_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))

            # Dialog background
            dialog_rect = pygame.Rect(200, 250, 400, 300)
            pygame.draw.rect(self.screen, (50, 50, 50), dialog_rect)
            pygame.draw.rect(self.screen, (255, 215, 0), dialog_rect, 3)

            # Title
            title = self.font.render("Promote Pawn to:", True, (255, 255, 255))
            title_rect = title.get_rect(center=(400, 300))
            self.screen.blit(title, title_rect)

            # Piece options
            piece_names = {'queen': 'Queen', 'rook': 'Rook', 'bishop': 'Bishop', 'knight': 'Knight'}

            for i, piece in enumerate(self.pieces):
                y_pos = 360 + i * 40
                color = (255, 215, 0) if i == self.selected else (200, 200, 200)
                text = self.font.render(piece_names[piece], True, color)
                text_rect = text.get_rect(center=(400, y_pos))
                self.screen.blit(text, text_rect)

                if i == self.selected:
                    pygame.draw.rect(self.screen, (255, 215, 0), text_rect.inflate(20, 10), 2)

            # Instructions
            inst = self.font.render("Arrow Keys + Enter", True, (150, 150, 150))
            inst_rect = inst.get_rect(center=(400, 520))
            self.screen.blit(inst, inst_rect)

            pygame.display.update()

            # Event handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return Queen(self.color)  # Default to queen

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected = (self.selected - 1) % len(self.pieces)
                    elif event.key == pygame.K_DOWN:
                        self.selected = (self.selected + 1) % len(self.pieces)
                    elif event.key == pygame.K_RETURN:
                        piece_name = self.pieces[self.selected]
                        if piece_name == 'queen':
                            return Queen(self.color)
                        elif piece_name == 'rook':
                            return Rook(self.color)
                        elif piece_name == 'bishop':
                            return Bishop(self.color)
                        elif piece_name == 'knight':
                            return Knight(self.color)

            clock.tick(60)
