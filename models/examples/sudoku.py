"""Sudoku with one binary per row, column and digit (sudoku.ipynb)."""

import gamspy as gp
import numpy as np

HINTS = [  # (row, column, digit)
    (1, 7, 2), (2, 2, 8), (2, 6, 7), (2, 8, 9), (3, 1, 6), (3, 3, 2), (3, 7, 5), (4, 2, 7), (4, 5, 6), (5, 4, 9),
    (5, 6, 1), (6, 5, 2), (6, 8, 4), (7, 3, 5), (7, 7, 6), (7, 9, 3), (8, 2, 9), (8, 4, 4), (8, 8, 7), (9, 3, 6),
]  # fmt: skip


def solve():
    m = gp.Container()
    digits = range(1, 10)
    row = gp.Set(m, "row", records=digits)
    column = gp.Set(m, "column", records=digits)
    digit = gp.Set(m, "digit", records=digits)
    square = gp.Set(m, "square", records=digits)
    in_square = gp.Set(m, "in_square", [square, row, column], description="cells of each 3x3 square")
    in_square[square, row, column] = (
        square.val == 3 * gp.math.floor((row.val - 1) / 3) + gp.math.floor((column.val - 1) / 3) + 1
    )
    hints = gp.Set(m, "hints", [row, column, digit], records=HINTS)

    sudoku = gp.Variable(m, "sudoku", "binary", [row, column, digit])

    row_digit = gp.Equation(m, "row_digit", domain=[row, digit])
    row_digit[row, digit] = gp.Sum(column, sudoku[row, column, digit]) == 1
    column_digit = gp.Equation(m, "column_digit", domain=[column, digit])
    column_digit[column, digit] = gp.Sum(row, sudoku[row, column, digit]) == 1
    row_column = gp.Equation(m, "row_column", domain=[row, column])
    row_column[row, column] = gp.Sum(digit, sudoku[row, column, digit]) == 1
    square_digit = gp.Equation(m, "square_digit", domain=[square, digit])
    square_digit[square, digit] = gp.Sum(in_square[square, row, column], sudoku[row, column, digit]) == 1
    given = gp.Equation(m, "given", domain=[row, column, digit])
    given[hints[row, column, digit]] = sudoku[row, column, digit] == 1

    # The constraints determine the solution. The objective is a constant, as in the notebook.
    model = gp.Model(
        m,
        "sudoku_model",
        equations=m.getEquations(),
        problem="MIP",
        sense="max",
        objective=gp.Sum((row, column, digit), sudoku[row, column, digit]),
    )
    model.solve()
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    grid = np.rint(sudoku.toDense()).argmax(axis=2) + 1
    return {"objective": model.objective_value, "grid": ["".join(map(str, line)) for line in grid]}


if __name__ == "__main__":
    print(solve())
