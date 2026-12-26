"""Power, fuel and heat of a CHP plant on one curve, section 6 (piecewise-linear-constraints-tutorial)."""

import gamspy as gp
import numpy as np


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=[1, 2, 3], description="time")
    b = gp.Set(m, "b", records=[f"b{n}" for n in range(4)], description="breakpoints")
    q = gp.Set(m, "q", records=["power", "fuel", "heat"], description="linked quantities")
    pts = gp.Parameter(m, "pts", [q, b], records=np.array([[0, 30, 60, 100], [0, 40, 85, 160], [0, 25, 55, 95]]))
    given_fuel = gp.Parameter(m, "given_fuel", t, records=np.array([20, 100, 160]))

    level = gp.Variable(m, "level", "positive", [q, t])
    weight = gp.Variable(m, "weight", "sos2", [t, b])

    convexity = gp.Equation(m, "convexity", domain=t)
    convexity[t] = gp.Sum(b, weight[t, b]) == 1
    link = gp.Equation(m, "link", domain=[q, t])
    link[q, t] = level[q, t] == gp.Sum(b, pts[q, b] * weight[t, b])
    fix_fuel = gp.Equation(m, "fix_fuel", domain=t)
    fix_fuel[t] = level["fuel", t] == given_fuel[t]

    model = gp.Model(
        m, "chp", equations=m.getEquations(), problem="MIP", sense="min", objective=gp.Sum(t, level["power", t])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value, **level.pivot().to_dict("index")}


if __name__ == "__main__":
    print(solve())
