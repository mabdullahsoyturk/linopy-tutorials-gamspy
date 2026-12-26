"""A piecewise-linear fuel curve switched by a commitment binary, section 5 (piecewise-linear-constraints-tutorial)."""

import gamspy as gp
import numpy as np


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=[1, 2, 3], description="time")
    b = gp.Set(m, "b", records=[f"b{n}" for n in range(3)], description="breakpoints")
    x_pts = gp.Parameter(m, "x_pts", b, records=np.array([30, 60, 100]))
    y_pts = gp.Parameter(m, "y_pts", b, records=np.array([40, 90, 170]))
    demand = gp.Parameter(m, "demand", t, records=np.array([15, 80, 40]))

    power = gp.Variable(m, "power", "positive", t)
    power.up[t] = 100
    fuel = gp.Variable(m, "fuel", "positive", t)
    backup = gp.Variable(m, "backup", "positive", t)
    commit = gp.Variable(m, "commit", "binary", t)
    weight = gp.Variable(m, "weight", "sos2", [t, b])

    active = gp.Equation(m, "active", domain=t, description="an uncommitted unit has neither output nor fuel use")
    active[t] = gp.Sum(b, weight[t, b]) == commit[t]
    link_power = gp.Equation(m, "link_power", domain=t)
    link_power[t] = power[t] == gp.Sum(b, x_pts[b] * weight[t, b])
    link_fuel = gp.Equation(m, "link_fuel", domain=t)
    link_fuel[t] = fuel[t] == gp.Sum(b, y_pts[b] * weight[t, b])
    meet_demand = gp.Equation(m, "meet_demand", domain=t)
    meet_demand[t] = power[t] + backup[t] == demand[t]

    model = gp.Model(
        m,
        "commitment",
        equations=m.getEquations(),
        problem="MIP",
        sense="min",
        objective=gp.Sum(t, fuel[t] + 50 * commit[t] + 200 * backup[t]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    variables = {"commit": commit, "power": power, "fuel": fuel, "backup": backup}
    return {"objective": model.objective_value, **{name: dict(v.toList()) for name, v in variables.items()}}


if __name__ == "__main__":
    print(solve())
