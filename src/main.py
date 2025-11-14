import pygame
import sys
import copy

from const import *
from game import Game
from square import Square
from move import Move
from menu import Menu, PromotionDialog
from ai import ChessAI
from piece import Pawn, King

class Main:

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('Chess')
        self.game = Game()
        self.ai = ChessAI(depth=3)
        self.board_states = []  # For undo functionality
        self.pending_promotion = None  # (piece, move, final)

    def mainloop(self):
        # Show menu to select game mode
        menu = Menu(self.screen)
        game_mode = menu.show()

        if game_mode is None:
            pygame.quit()
            sys.exit()

        self.game.game_mode = game_mode

        screen = self.screen
        game = self.game
        board = self.game.board
        dragger = self.game.dragger

        while True:
            # Show methods
            game.show_bg(screen)
            game.show_last_move(screen)
            game.show_moves(screen)
            game.show_pieces(screen)
            game.show_hover(screen)
            game.show_status(screen)
            game.show_move_history(screen)

            if dragger.dragging:
                dragger.update_blit(screen)

            # Show game over screen if game ended
            if game.game_over:
                game.show_game_over(screen)

            # Handle events
            for event in pygame.event.get():

                # Mouse click
                if event.type == pygame.MOUSEBUTTONDOWN:
                    # Don't allow moves if game is over or if it's AI's turn
                    if game.game_over:
                        continue

                    if game.game_mode == 'single' and game.next_player == game.ai_color:
                        continue

                    dragger.update_mouse(event.pos)

                    clicked_row = dragger.mouseY // SQSIZE
                    clicked_col = dragger.mouseX // SQSIZE

                    # Check if click is within board bounds
                    if clicked_row < 0 or clicked_row >= ROWS or clicked_col < 0 or clicked_col >= COLS:
                        continue

                    # If clicked square has a piece?
                    if board.squares[clicked_row][clicked_col].has_piece():
                        piece = board.squares[clicked_row][clicked_col].piece
                        # Valid piece (color)?
                        if piece.color == game.next_player:
                            board.calc_moves(piece, clicked_row, clicked_col, bool=True)
                            dragger.save_initial(event.pos)
                            dragger.drag_piece(piece)
                            # Show methods
                            game.show_bg(screen)
                            game.show_last_move(screen)
                            game.show_moves(screen)
                            game.show_pieces(screen)
                            game.show_status(screen)

                # Mouse motion
                elif event.type == pygame.MOUSEMOTION:
                    motion_row = event.pos[1] // SQSIZE
                    motion_col = event.pos[0] // SQSIZE

                    if motion_row >= 0 and motion_row < ROWS and motion_col >= 0 and motion_col < COLS:
                        game.set_hover(motion_row, motion_col)

                    if dragger.dragging:
                        dragger.update_mouse(event.pos)
                        # Show methods
                        game.show_bg(screen)
                        game.show_last_move(screen)
                        game.show_moves(screen)
                        game.show_pieces(screen)
                        game.show_hover(screen)
                        game.show_status(screen)
                        game.show_move_history(screen)
                        dragger.update_blit(screen)

                # Mouse button release
                elif event.type == pygame.MOUSEBUTTONUP:

                    if dragger.dragging:
                        dragger.update_mouse(event.pos)

                        released_row = dragger.mouseY // SQSIZE
                        released_col = dragger.mouseX // SQSIZE

                        # Check if release is within board bounds
                        if released_row < 0 or released_row >= ROWS or released_col < 0 or released_col >= COLS:
                            dragger.undrag_piece()
                            continue

                        # Create possible move
                        initial = Square(dragger.initial_row, dragger.initial_col)
                        final = Square(released_row, released_col)
                        move = Move(initial, final)

                        # Valid move?
                        if board.valid_move(dragger.piece, move):
                            # Save board state for undo
                            self.save_board_state()

                            # Check for capture
                            captured_piece = board.squares[released_row][released_col].piece
                            if captured_piece:
                                game.captured_pieces[dragger.piece.color].append(captured_piece.name)

                            # Normal capture
                            captured = board.squares[released_row][released_col].has_piece()
                            board.move(dragger.piece, move)

                            # Check for pawn promotion
                            if isinstance(dragger.piece, Pawn) and board.check_promotion(dragger.piece, final):
                                promotion_dialog = PromotionDialog(screen, dragger.piece.color)
                                promoted_piece = promotion_dialog.show()
                                board.promote_pawn(final, promoted_piece)

                            board.set_true_en_passant(dragger.piece)

                            # Record the move
                            game.record_move(dragger.piece, move, captured_piece)

                            # Sounds
                            game.play_sound(captured)

                            # Show methods
                            game.show_bg(screen)
                            game.show_last_move(screen)
                            game.show_pieces(screen)
                            game.show_status(screen)
                            game.show_move_history(screen)

                            # Next turn
                            game.next_turn()

                            # Check game over
                            game.check_game_over()

                    dragger.undrag_piece()

                # Key press
                elif event.type == pygame.KEYDOWN:

                    # Change theme
                    if event.key == pygame.K_t:
                        game.change_theme()

                    # Restart game
                    if event.key == pygame.K_r:
                        self.game = Game()
                        game = self.game
                        board = self.game.board
                        dragger = self.game.dragger
                        self.board_states = []

                        # Show menu again
                        menu = Menu(self.screen)
                        game_mode = menu.show()
                        if game_mode is None:
                            pygame.quit()
                            sys.exit()
                        self.game.game_mode = game_mode

                    # Undo move
                    if event.key == pygame.K_u:
                        if not game.game_over and len(self.board_states) > 0:
                            self.undo_move()
                            game = self.game
                            board = self.game.board

                # Quit application
                elif event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            # AI move (if single player and AI's turn)
            if (game.game_mode == 'single' and
                game.next_player == game.ai_color and
                not game.game_over and
                not dragger.dragging):

                pygame.time.wait(500)  # Small delay for better UX

                ai_move = self.ai.get_best_move(board, game.ai_color)

                if ai_move:
                    piece, move, row, col = ai_move

                    # Save board state for undo
                    self.save_board_state()

                    # Get the actual piece from the board
                    actual_piece = board.squares[row][col].piece

                    # Check for capture
                    captured_piece = board.squares[move.final.row][move.final.col].piece
                    if captured_piece:
                        game.captured_pieces[actual_piece.color].append(captured_piece.name)

                    # Make the move
                    board.move(actual_piece, move)

                    # Check for pawn promotion
                    if isinstance(actual_piece, Pawn) and board.check_promotion(actual_piece, move.final):
                        from piece import Queen
                        promoted_piece = Queen(actual_piece.color)
                        board.promote_pawn(move.final, promoted_piece)

                    board.set_true_en_passant(actual_piece)

                    # Record the move
                    game.record_move(actual_piece, move, captured_piece)

                    # Play sound
                    game.play_sound(captured_piece is not None)

                    # Next turn
                    game.next_turn()

                    # Check game over
                    game.check_game_over()

            pygame.display.update()

    def save_board_state(self):
        """Save current board state for undo"""
        state = {
            'board': copy.deepcopy(self.game.board),
            'next_player': self.game.next_player,
            'move_history': copy.deepcopy(self.game.move_history),
            'captured_pieces': copy.deepcopy(self.game.captured_pieces),
            'position_history': copy.deepcopy(self.game.position_history),
            'halfmove_clock': self.game.halfmove_clock
        }
        self.board_states.append(state)

    def undo_move(self):
        """Undo the last move"""
        if len(self.board_states) == 0:
            return

        # In single player, undo two moves (player + AI)
        if self.game.game_mode == 'single' and len(self.board_states) >= 2:
            self.board_states.pop()  # Remove AI move
            state = self.board_states.pop()  # Remove player move
        else:
            state = self.board_states.pop()

        # Restore state
        self.game.board = state['board']
        self.game.next_player = state['next_player']
        self.game.move_history = state['move_history']
        self.game.captured_pieces = state['captured_pieces']
        self.game.position_history = state['position_history']
        self.game.halfmove_clock = state['halfmove_clock']


if __name__ == '__main__':
    main = Main()
    main.mainloop()
