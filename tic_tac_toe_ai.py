"""
tic_tac_toe_ai.py
=================
Advanced part: Tic-Tac-Toe (3x3) vs the computer using
Minimax and Minimax with Alpha-Beta Pruning. No GUI.

Usage from the GUI:
    from tic_tac_toe_ai import TicTacToe, AIPlayer, HUMAN, AI

    game = TicTacToe()
    ai = AIPlayer(depth=9, use_alpha_beta=True)
    game.make_move(4, HUMAN)               # human plays cell 4
    move, stats = ai.get_best_move(game)   # AI picks a cell
    game.make_move(move, AI)

Cells are numbered 0-8:     0 | 1 | 2
                            ---------
                            3 | 4 | 5
                            ---------
                            6 | 7 | 8
"""

import time

HUMAN = "X"      # human piece (the MIN player)
AI = "O"         # computer piece (the MAX player)
EMPTY = " "

# The 8 possible winning lines: 3 rows, 3 columns, 2 diagonals
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8),
         (0, 3, 6), (1, 4, 7), (2, 5, 8),
         (0, 4, 8), (2, 4, 6)]

WIN_SCORE = 100   # score of a won position


# ----------------------------------------------------------------------
# Problem modelling
#   State         : the 9 cells (X, O or empty)
#   Initial state : all cells empty
#   Actions       : place a piece in any empty cell
#   Goal test     : 3 in a row, or board full (draw)
#   Utility       : +100 AI wins, -100 human wins, 0 draw
# ----------------------------------------------------------------------
class TicTacToe:
    def __init__(self):
        self.board = [EMPTY] * 9

    def get_valid_moves(self):
        """Empty cells, center first (helps Alpha-Beta prune more)."""
        order = [4, 0, 2, 6, 8, 1, 3, 5, 7]
        return [i for i in order if self.board[i] == EMPTY]

    def make_move(self, cell, player):
        """Place a piece. Returns False if the cell is taken."""
        if self.board[cell] != EMPTY:
            return False
        self.board[cell] = player
        return True

    def undo_move(self, cell):
        """Remove a piece (the AI tries a move, then takes it back)."""
        self.board[cell] = EMPTY

    def winner(self):
        """Return 'X' or 'O' if someone has 3 in a row, else None."""
        for a, b, c in LINES:
            if self.board[a] != EMPTY and self.board[a] == self.board[b] == self.board[c]:
                return self.board[a]
        return None

    def is_full(self):
        return EMPTY not in self.board

    def is_game_over(self):
        return self.winner() is not None or self.is_full()

    def __str__(self):
        b = self.board
        return (f" {b[0]} | {b[1]} | {b[2]}\n---+---+---\n"
                f" {b[3]} | {b[4]} | {b[5]}\n---+---+---\n"
                f" {b[6]} | {b[7]} | {b[8]}")


# ----------------------------------------------------------------------
# Evaluation function (used when the depth limit is reached)
# Idea: a line is "open" for a player if the opponent has no piece in it.
#   open line for AI    -> good  (+1, plus 1 for each AI piece in it)
#   open line for human -> bad   (-1, minus 1 for each human piece in it)
# Positive = good for AI, negative = good for human.
# ----------------------------------------------------------------------
def evaluate(game):
    score = 0
    for line in LINES:
        cells = [game.board[i] for i in line]
        if HUMAN not in cells:
            score += 1 + cells.count(AI)
        if AI not in cells:
            score -= 1 + cells.count(HUMAN)
    return score


class AIPlayer:
    def __init__(self, depth=9, use_alpha_beta=True):
        """
        depth          : how many moves ahead the AI looks (9 = whole game).
                         A lower depth = an easier opponent.
        use_alpha_beta : False -> plain Minimax, True -> with pruning.
        """
        self.depth = depth
        self.use_alpha_beta = use_alpha_beta
        self.nodes = 0          # number of positions visited

    # -------- plain Minimax --------
    def minimax(self, game, depth, is_max):
        self.nodes += 1
        win = game.winner()
        if win == AI:
            return WIN_SCORE + depth       # + depth: prefer faster wins
        if win == HUMAN:
            return -WIN_SCORE - depth      # slower losses are better
        if game.is_full():
            return 0                       # draw
        if depth == 0:
            return evaluate(game)          # depth limit reached

        if is_max:                         # AI's turn: take the highest score
            best = float("-inf")
            for m in game.get_valid_moves():
                game.make_move(m, AI)
                best = max(best, self.minimax(game, depth - 1, False))
                game.undo_move(m)
            return best
        else:                              # human's turn: take the lowest score
            best = float("inf")
            for m in game.get_valid_moves():
                game.make_move(m, HUMAN)
                best = min(best, self.minimax(game, depth - 1, True))
                game.undo_move(m)
            return best

    # -------- Minimax + Alpha-Beta Pruning --------
    def alphabeta(self, game, depth, alpha, beta, is_max):
        """
        alpha = best score MAX (AI) can already guarantee
        beta  = best score MIN (human) can already guarantee
        If alpha >= beta the rest of this branch cannot change the result,
        so we stop searching it (prune).
        """
        self.nodes += 1
        win = game.winner()
        if win == AI:
            return WIN_SCORE + depth
        if win == HUMAN:
            return -WIN_SCORE - depth
        if game.is_full():
            return 0
        if depth == 0:
            return evaluate(game)

        if is_max:
            best = float("-inf")
            for m in game.get_valid_moves():
                game.make_move(m, AI)
                best = max(best, self.alphabeta(game, depth - 1, alpha, beta, False))
                game.undo_move(m)
                alpha = max(alpha, best)
                if alpha >= beta:          # prune
                    break
            return best
        else:
            best = float("inf")
            for m in game.get_valid_moves():
                game.make_move(m, HUMAN)
                best = min(best, self.alphabeta(game, depth - 1, alpha, beta, True))
                game.undo_move(m)
                beta = min(beta, best)
                if alpha >= beta:          # prune
                    break
            return best

    # -------- choose the AI's move --------
    def get_best_move(self, game):
        """Try every legal move, score it, return (best_cell, stats)."""
        self.nodes = 0
        start = time.perf_counter()
        best_move, best_score = None, float("-inf")
        alpha, beta = float("-inf"), float("inf")

        for m in game.get_valid_moves():
            game.make_move(m, AI)
            if self.use_alpha_beta:
                score = self.alphabeta(game, self.depth - 1, alpha, beta, False)
            else:
                score = self.minimax(game, self.depth - 1, False)
            game.undo_move(m)
            if score > best_score:
                best_score, best_move = score, m
            alpha = max(alpha, best_score)

        stats = {"nodes": self.nodes,
                 "time": time.perf_counter() - start,
                 "score": best_score,
                 "algorithm": "Minimax + Alpha-Beta" if self.use_alpha_beta else "Minimax",
                 "depth": self.depth}
        return best_move, stats


# ----------------------------------------------------------------------
# Comparison for the report: Minimax vs Alpha-Beta
# ----------------------------------------------------------------------
def compare_algorithms(depths=(2, 4, 6, 9)):
    game = TicTacToe()
    game.make_move(0, HUMAN)               # human opens in a corner
    print(game, "\n")
    print(f"{'Depth':<6}{'Algorithm':<24}{'Nodes':>9}{'Time (s)':>11}{'Move':>6}")
    print("-" * 56)
    for d in depths:
        for use_ab in (False, True):
            move, s = AIPlayer(d, use_ab).get_best_move(game)
            print(f"{d:<6}{s['algorithm']:<24}{s['nodes']:>9}{s['time']:>11.4f}{move:>6}")
        print()


# ----------------------------------------------------------------------
# Console game (to test without a GUI)
# ----------------------------------------------------------------------
def play_in_console():
    game = TicTacToe()
    ai = AIPlayer(depth=9, use_alpha_beta=True)
    print("You are X. Enter a cell number 0-8.\n")
    while True:
        print(game, "\n")
        try:
            cell = int(input("Your move: "))
            if not (0 <= cell <= 8) or not game.make_move(cell, HUMAN):
                raise ValueError
        except ValueError:
            print("Invalid move.")
            continue
        if game.is_game_over():
            break
        move, s = ai.get_best_move(game)
        game.make_move(move, AI)
        print(f"Computer plays {move} ({s['nodes']} nodes)")
        if game.is_game_over():
            break
    print(game)
    w = game.winner()
    print("Draw!" if w is None else ("You win!" if w == HUMAN else "Computer wins!"))


if __name__ == "__main__":
    if input("1) Play   2) Compare algorithms : ").strip() == "2":
        compare_algorithms()
    else:
        play_in_console()
