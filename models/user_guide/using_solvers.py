"""The introductory LP and a small SOS1 model (using-solvers.ipynb)."""

import gamspy as gp


def small_lp(solver):
    m = gp.Container()
    x = gp.Variable(m, "x", "positive")
    y = gp.Variable(m, "y", "positive")
    first = gp.Equation(m, "first")
    first[...] = 3 * x + 7 * y >= 10
    second = gp.Equation(m, "second")
    second[...] = 5 * x + 2 * y >= 3
    model = gp.Model(m, "small", equations=[first, second], problem="LP", sense="min", objective=x + 2 * y)
    model.solve(solver=solver)
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def sos1_model():
    """At most one of three variables may be nonzero."""
    m = gp.Container()
    i = gp.Set(m, "i", records=range(3))
    x = gp.Variable(m, "x", "sos1", i)
    x.up[i] = 1
    limit = gp.Equation(m, "limit", description="an SOS variable must appear in an equation; never binding")
    limit[...] = gp.Sum(i, x[i]) <= gp.Card(i)
    model = gp.Model(m, "sos", equations=[limit], problem="MIP", sense="max", objective=gp.Sum(i, x[i]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return model.objective_value


def solve():
    return {"objective": small_lp("HIGHS"), "sos1_objective": sos1_model()}


if __name__ == "__main__":
    print(solve())
