"""The LP of the remote solving example (solve-on-remote.ipynb).

Only the model is translated. To solve it on a remote machine, GAMSPy uses GAMS Engine:
`model.solve(backend="engine", client=EngineClient(...))` instead of an SSH connection.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(10))
    j = gp.Alias(m, "j", i)
    x = gp.Variable(m, "x", domain=[i, j])
    y = gp.Variable(m, "y", domain=[i, j])

    difference = gp.Equation(m, "difference", domain=[i, j])
    difference[i, j] = x[i, j] - y[i, j] >= i.val
    total = gp.Equation(m, "total", domain=[i, j])
    total[i, j] = x[i, j] + y[i, j] >= 0

    model = gp.Model(
        m,
        "remote",
        equations=[difference, total],
        problem="LP",
        sense="min",
        objective=gp.Sum((i, j), 2 * x[i, j] + y[i, j]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
