"""Dispatch of six generators on a three-bus network (sparse-models.ipynb)."""

import gamspy as gp


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(4), description="time")
    g = gp.Set(m, "g", records=[f"g{i}" for i in range(6)], description="generators")
    line = gp.Set(m, "line", records=["l1", "l2"])
    bus = gp.Set(m, "bus", records=["a", "b", "c"])
    at_bus = gp.Set(m, "at_bus", [g, bus], records=list(zip([f"g{i}" for i in range(6)], "aabccc")))
    incidence = gp.Parameter(
        m, "incidence", [bus, line], records=[("a", "l1", 1), ("b", "l1", -1), ("b", "l2", 1), ("c", "l2", -1)]
    )
    demand = 2

    p = gp.Variable(m, "p", "positive", [g, t])
    p.up[g, t] = 5
    f = gp.Variable(m, "f", domain=[line, t], description="flow")
    f.lo[line, t] = -3
    f.up[line, t] = 3

    balance = gp.Equation(m, "balance", domain=[bus, t])
    balance[bus, t] = gp.Sum(at_bus[g, bus], p[g, t]) - gp.Sum(line, incidence[bus, line] * f[line, t]) == demand

    model = gp.Model(
        m,
        "network",
        equations=[balance],
        problem="LP",
        sense="min",
        objective=gp.Sum((g, t), (g.ord - 1) * p[g, t]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "p": p.pivot().to_dict("index")}


if __name__ == "__main__":
    print(solve())
