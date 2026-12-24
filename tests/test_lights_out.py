import random

from lights_out_solver import solve


def _apply_presses(lights, size, presses):
    result = [row[:] for row in lights]
    for (pr, pc) in presses:
        for dr, dc in [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = pr + dr, pc + dc
            if 0 <= nr < size and 0 <= nc < size:
                result[nr][nc] ^= 1
    return result


def _all_off(lights):
    return all(value == 0 for row in lights for value in row)


def _brute_force_solvable(lights, size):
    n = size * size
    for mask in range(2 ** n):
        presses = {(i // size, i % size) for i in range(n) if (mask >> i) & 1}
        if _all_off(_apply_presses(lights, size, presses)):
            return True
    return False


class TestBasicSolving:
    def test_an_already_off_board_is_solvable(self):
        lights = [[0] * 3 for _ in range(3)]
        presses = solve(lights, 3)
        assert presses is not None
        assert _all_off(_apply_presses(lights, 3, presses))

    def test_a_single_lit_cell_is_solvable_and_the_solution_works(self):
        lights = [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
        presses = solve(lights, 3)
        assert presses is not None
        assert _all_off(_apply_presses(lights, 3, presses))


class TestAgainstBruteForce:
    def test_the_solver_agrees_with_brute_force_across_random_boards(self):
        """The core correctness property: for a random 3x3 board,
        the Gaussian-elimination solver must find a working
        solution whenever any of the 2^9 possible press
        combinations would work, and report unsolvable only when
        none of them would."""
        rng = random.Random(3)
        for _ in range(15):
            lights = [[rng.randint(0, 1) for _ in range(3)] for _ in range(3)]
            presses = solve(lights, 3)
            brute_solvable = _brute_force_solvable(lights, 3)

            if presses is None:
                assert not brute_solvable
            else:
                assert brute_solvable
                assert _all_off(_apply_presses(lights, 3, presses))
