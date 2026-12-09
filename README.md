# Intelligent Systems Mini Project: Smart Puzzle Solver

**Idea chosen:** Idea 4, Smart Puzzle Solver

---

## Advanced Part: Tic-Tac-Toe vs the Computer

File: `tic_tac_toe_ai.py`

The computer plays Tic-Tac-Toe (3x3) against the human using
**Minimax** and **Minimax with Alpha-Beta Pruning**, written from scratch
(no search libraries). The file has no GUI; the GUI calls it as a module.

### Problem modelling

| Element | Definition |
|---------|-----------|
| State | The 9 cells of the board, each `X`, `O` or empty |
| Initial state | All 9 cells empty |
| Actions | Place a piece in any empty cell |
| Goal test | A player has 3 in a row, or the board is full (draw) |
| Utility | +100 if the AI wins, -100 if the human wins, 0 for a draw |

### Algorithms

- **Minimax:** the AI (`O`, the MAX player) picks the highest score; the
  human (`X`, the MIN player) is assumed to pick the lowest. Every branch is
  searched up to the depth limit.
- **Alpha-Beta Pruning:** gives the same result as Minimax but stops
  searching a branch as soon as `alpha >= beta`, because the opponent would
  never allow that branch.
- **Depth limit:** `AIPlayer(depth=...)` sets how many moves ahead the AI
  looks. Depth 9 searches the whole game (perfect play); a lower depth gives
  an easier opponent. The GUI can expose it as a difficulty setting.
- **Move ordering:** cells are searched center first, then corners, then
  edges, so the strong moves are tried early and more branches are pruned.

### Evaluation function

Used when the depth limit is reached before the game ends. A line is *open*
for a player if the opponent has no piece in it.

- Each line open for the AI: `+1`, plus `+1` for every AI piece in it.
- Each line open for the human: `-1`, minus `1` for every human piece in it.

A positive score is good for the AI, a negative score is good for the human.
Terminal positions use the win/loss/draw utilities above; `+depth` is added
so the AI prefers faster wins and slower losses.

### Results: Minimax vs Alpha-Beta

Position: the human opened in a corner (cell 0). Both algorithms chose the
same move (the center, cell 4).

| Depth | Algorithm | Nodes expanded | Time (s) |
|------:|-----------|---------------:|---------:|
| 2 | Minimax | 64 | 0.0002 |
| 2 | Minimax + Alpha-Beta | 22 | 0.0000 |
| 4 | Minimax | 2,080 | 0.0035 |
| 4 | Minimax + Alpha-Beta | 189 | 0.0003 |
| 6 | Minimax | 24,424 | 0.0322 |
| 6 | Minimax + Alpha-Beta | 1,070 | 0.0013 |
| 9 | Minimax | 59,704 | 0.0579 |
| 9 | Minimax + Alpha-Beta | 1,606 | 0.0017 |

Times depend on the machine; node counts do not. Alpha-Beta reaches the same
decision with far fewer nodes.

### How to use it from the GUI

```python
from tic_tac_toe_ai import TicTacToe, AIPlayer, HUMAN, AI

game = TicTacToe()
ai = AIPlayer(depth=9, use_alpha_beta=True)   # depth = difficulty

game.make_move(4, HUMAN)                      # human plays cell 4
move, stats = ai.get_best_move(game)          # AI chooses a cell
game.make_move(move, AI)

game.winner()         # 'X', 'O' or None
game.is_full()        # True on a draw
game.is_game_over()   # True when the game has ended
# stats = {"nodes", "time", "score", "algorithm", "depth"}
```

Cells are numbered 0-8, left to right, top to bottom:

```
 0 | 1 | 2
---+---+---
 3 | 4 | 5
---+---+---
 6 | 7 | 8
```

---

## Installation and running

Requirements: Python 3.8 or newer. The Tic-Tac-Toe module uses only the
Python standard library, so there is nothing to install.

Run the project from the main file (_replace `main.py` with the team's main
file name_):

```
python main.py
```

To test the Tic-Tac-Toe AI on its own, without the GUI:

```
python tic_tac_toe_ai.py
```

Then choose `1` to play against the computer in the console, or `2` to print
the Minimax vs Alpha-Beta comparison table.

## Cited code

The Tic-Tac-Toe part was written by the team. Any public code used in other
parts must be listed here:

- _(none for this part; add other entries if your teammates used any)_
