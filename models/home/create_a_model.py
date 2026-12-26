"""A first LP with two variables (create-a-model.ipynb)."""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x", "positive")
    y = gp.Variable(m, "y", "positive")

    first = gp.Equation(m, "first")
    first[...] = 3 * x + 7 * y >= 10
    second = gp.Equation(m, "second")
    second[...] = 5 * x + 2 * y >= 3

    model = gp.Model(m, "basic", equations=[first, second], problem="LP", sense="min", objective=x + 2 * y)
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": x.toValue(), "y": y.toValue()}


if __name__ == "__main__":
    print(solve())
