"""A Lights Out solver - built from scratch - treats the puzzle as
a system of linear equations over GF(2) (the two-element field
where addition is XOR) and solves it with Gaussian elimination,
rather than searching through button-press combinations.

## Why this is a linear-algebra problem, not a search problem

Pressing a button toggles it and its orthogonal neighbors; pressing
the same button twice cancels out, so only whether each button is
pressed an odd or even number of times matters - a single bit per
button. Each light's final state is the XOR of its initial state
with the presses of every button that affects it. That makes the
whole puzzle exactly one system of linear equations over GF(2): one
equation per light, one unknown (press or don't) per button, and
the "effect matrix" (which buttons affect which lights) is fixed by
the grid's adjacency and never depends on the puzzle's current
lit/unlit pattern.

## Gaussian elimination over GF(2)

The elimination itself works exactly like ordinary Gaussian
elimination, except every arithmetic operation is XOR instead of
subtraction, since addition and subtraction are the same operation
in GF(2). For each column in turn: find a row below the current
pivot row with a 1 in that column, swap it into position, then XOR
it into every other row that also has a 1 there - which clears that
column everywhere except the pivot row, the same row-reduction
process used for solving real-valued linear systems.

## Why some puzzles have no solution

Not every lit/unlit pattern is reachable by any combination of
presses - the effect matrix is fixed, so it spans only part of the
space of all possible light patterns. If elimination produces a row
that says `0 = 1` (every coefficient became zero but the equation's
right-hand side did not), the given pattern is outside what any
combination of presses could ever produce, and there is genuinely
no solution.
"""

from __future__ import annotations

__all__ = ["solve"]

_NEIGHBOR_OFFSETS = [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)]


def _build_system(lights, size):
    num_cells = size * size
    rows = []
    for r in range(size):
        for c in range(size):
            row = [0] * num_cells
            for dr, dc in _NEIGHBOR_OFFSETS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < size and 0 <= nc < size:
                    row[nr * size + nc] = 1
            row.append(lights[r][c])
            rows.append(row)
    return rows


def _gaussian_eliminate_gf2(rows, num_vars):
    """Reduces `rows` (each a list of `num_vars` coefficients plus
    a trailing right-hand-side bit) to row-echelon form in place.
    Returns the list of pivot columns, in the order their rows
    appear."""
    pivot_columns = []
    pivot_row = 0

    for col in range(num_vars):
        pivot = None
        for r in range(pivot_row, len(rows)):
            if rows[r][col] == 1:
                pivot = r
                break
        if pivot is None:
            continue

        rows[pivot_row], rows[pivot] = rows[pivot], rows[pivot_row]

        for r in range(len(rows)):
            if r != pivot_row and rows[r][col] == 1:
                rows[r] = [a ^ b for a, b in zip(rows[r], rows[pivot_row])]

        pivot_columns.append(col)
        pivot_row += 1

    return pivot_columns


def solve(lights, size: int | None = None):
    """`lights` is an NxN grid (list of lists) of `0`/`1`. Returns
    a set of `(row, col)` button presses that turns every light
    off, or `None` if the pattern is unsolvable."""
    size = size if size is not None else len(lights)
    rows = _build_system(lights, size)
    num_vars = size * size

    pivot_columns = _gaussian_eliminate_gf2(rows, num_vars)

    for row in rows:
        if all(value == 0 for value in row[:num_vars]) and row[num_vars] == 1:
            return None

    solution = [0] * num_vars
    for pivot_row, col in enumerate(pivot_columns):
        solution[col] = rows[pivot_row][num_vars]

    return {(index // size, index % size) for index, value in enumerate(solution) if value == 1}
