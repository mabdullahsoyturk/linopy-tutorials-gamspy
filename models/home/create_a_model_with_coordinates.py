"""The two-variable LP repeated over ten time steps (create-a-model-with-coordinates.ipynb)."""

import gamspy as gp


def solve():
    m = gp.Container()
    time = gp.Set(m, "time", records=range(10))
    x = gp.Variable(m, "x", "positive", time)
    y = gp.Variable(m, "y", "positive", time)

    con1 = gp.Equation(m, "con1", domain=time)
    con1[time] = 3 * x[time] + 7 * y[time] >= 10 * time.val
    con2 = gp.Equation(m, "con2", domain=time)
    con2[time] = 5 * x[time] + 2 * y[time] >= 3 * time.val

    model = gp.Model(
        m,
        "coordinates",
        equations=[con1, con2],
        problem="LP",
        sense="min",
        objective=gp.Sum(time, x[time] + 2 * y[time]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": dict(x.toList()), "y": dict(y.toList())}


if __name__ == "__main__":
    print(solve())
