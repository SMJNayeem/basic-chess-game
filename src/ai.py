import copy
import random
from const import *
from piece import Pawn, Knight, Bishop, Rook, Queen, King

class ChessAI:
    """Simple AI using minimax with alpha-beta pruning"""

    def __init__(self, depth=3):
        self.depth = depth
        self.positions_evaluated = 0

    def get_best_move(self, board, color):
        """Get the best move for the given color"""
        self.positions_evaluated = 0
        best_move = None
        best_value = float('-inf')
        alpha = float('-inf')
        beta = float('inf')

        # Get all possible moves
        possible_moves = self.get_all_moves(board, color)

        if not possible_moves:
            return None

        # Shuffle to add variety
        random.shuffle(possible_moves)

        for piece, move, row, col in possible_moves:
            # Make a copy and try the move
            temp_board = copy.deepcopy(board)
            temp_piece = temp_board.squares[row][col].piece
            temp_board.move(temp_piece, move, testing=True)

            # Evaluate position
            value = self.minimax(temp_board, self.depth - 1, alpha, beta, False, color)

            if value > best_value:
                best_value = value
                best_move = (piece, move, row, col)

            alpha = max(alpha, value)

        return best_move

    def minimax(self, board, depth, alpha, beta, maximizing, ai_color):
        """Minimax algorithm with alpha-beta pruning"""
        self.positions_evaluated += 1

        if depth == 0:
            return self.evaluate_board(board, ai_color)

        opponent_color = 'white' if ai_color == 'black' else 'black'

        if maximizing:
            max_eval = float('-inf')
            moves = self.get_all_moves(board, ai_color)

            if not moves:
                if board.is_checkmate(ai_color):
                    return -10000
                return 0

            for piece, move, row, col in moves:
                temp_board = copy.deepcopy(board)
                temp_piece = temp_board.squares[row][col].piece
                temp_board.move(temp_piece, move, testing=True)

                eval = self.minimax(temp_board, depth - 1, alpha, beta, False, ai_color)
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)

                if beta <= alpha:
                    break

            return max_eval
        else:
            min_eval = float('inf')
            moves = self.get_all_moves(board, opponent_color)

            if not moves:
                if board.is_checkmate(opponent_color):
                    return 10000
                return 0

            for piece, move, row, col in moves:
                temp_board = copy.deepcopy(board)
                temp_piece = temp_board.squares[row][col].piece
                temp_board.move(temp_piece, move, testing=True)

                eval = self.minimax(temp_board, depth - 1, alpha, beta, True, ai_color)
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)

                if beta <= alpha:
                    break

            return min_eval

    def get_all_moves(self, board, color):
        """Get all possible moves for a color"""
        moves = []

        for row in range(ROWS):
            for col in range(COLS):
                if board.squares[row][col].has_team_piece(color):
                    piece = board.squares[row][col].piece
                    board.calc_moves(piece, row, col, bool=True)

                    for move in piece.moves:
                        moves.append((piece, move, row, col))

        return moves

    def evaluate_board(self, board, ai_color):
        """Evaluate the board position"""
        score = 0

        # Material evaluation
        for row in range(ROWS):
            for col in range(COLS):
                if board.squares[row][col].has_piece():
                    piece = board.squares[row][col].piece
                    piece_value = self.get_piece_value(piece, row, col)

                    if piece.color == ai_color:
                        score += piece_value
                    else:
                        score -= piece_value

        # Mobility evaluation (number of legal moves)
        ai_moves = len(self.get_all_moves(board, ai_color))
        opponent_color = 'white' if ai_color == 'black' else 'black'
        opponent_moves = len(self.get_all_moves(board, opponent_color))
        score += (ai_moves - opponent_moves) * 0.1

        return score

    def get_piece_value(self, piece, row, col):
        """Get the value of a piece including positional bonuses"""
        base_value = abs(piece.value)

        # Positional bonuses
        position_bonus = 0

        if isinstance(piece, Pawn):
            # Pawns are more valuable as they advance
            if piece.color == 'white':
                position_bonus = (7 - row) * 0.1
            else:
                position_bonus = row * 0.1

        elif isinstance(piece, Knight):
            # Knights are better in the center
            center_distance = abs(row - 3.5) + abs(col - 3.5)
            position_bonus = (7 - center_distance) * 0.05

        elif isinstance(piece, Bishop):
            # Bishops are better in the center
            center_distance = abs(row - 3.5) + abs(col - 3.5)
            position_bonus = (7 - center_distance) * 0.03

        elif isinstance(piece, King):
            # King safety (prefer corners/edges in endgame)
            position_bonus = 0

        return base_value + position_bonus
