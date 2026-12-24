# lights-out-solver

A Lights Out solver - built entirely from scratch - treats the
puzzle as a system of linear equations over GF(2) (the field where
addition is XOR) and solves it with Gaussian elimination, rather
than searching through button-press combinations.

## Decisions worth knowing

- **Why this is linear algebra, not search**: pressing a button
  twice cancels out, so only odd-or-even presses matter - one bit
  per button. Each light's final state is the XOR of its initial
  state with the presses of every button that affects it, which is
  exactly one linear system over GF(2): fixed effect matrix (from
  grid adjacency), one unknown per button.
- **Elimination over GF(2)**: identical to ordinary Gaussian
  elimination except every operation is XOR instead of subtraction,
  since the two coincide in a two-element field.
- **Why some patterns are unsolvable**: the fixed effect matrix only
  spans part of the space of possible light patterns. A row that
  reduces to `0 = 1` means the given pattern sits outside anything
  any combination of presses could produce - not a search failure,
  a genuine mathematical impossibility for that board size.

## Usage

```python
from lights_out_solver import solve

board = [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
solve(board, 3)   # a set of (row, col) presses, or None if unsolvable
```

## Tests

`pytest` (3 tests, including a cross-check against brute force
across random 3x3 boards) plus an end-to-end demo: a scrambled 5x5
board too large to brute-force, and a confirmed-unsolvable 4x4
pattern.

- `test_the_solver_agrees_with_brute_force_across_random_boards`
  is the strongest available correctness check - for every random
  board, Gaussian elimination must agree with trying all 2^9
  possible press combinations, both on whether a solution exists
  and on whether the solver's own answer actually works.

## Known limitations

- Whether a given lit/unlit pattern is solvable genuinely depends
  on the board size (a mathematical property of the effect matrix,
  not a solver weakness) - a single lit corner is solvable on some
  board sizes and provably not on others, confirmed here by brute
  force on a 4x4 board.
- When a solution exists, the one returned uses whichever of
  possibly several equally valid solutions the elimination's free
  variables (set to 0) happen to produce - not necessarily the one
  using the fewest button presses.
