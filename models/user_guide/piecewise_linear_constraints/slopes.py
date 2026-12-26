"""A fuel curve given by its slopes instead of its values, section 8 (piecewise-linear-constraints-tutorial.ipynb)."""

import gamspy as gp
import numpy as np


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=[1, 2, 3], description="time")
    b = gp.Set(m, "b", records=[f"b{n}" for n in range(4)], description="breakpoints")
    k = gp.Alias(m, "k", b)
    x_pts = gp.Parameter(m, "x_pts", b, records=np.array([0, 30, 60, 100]))
    slope = gp.Parameter(
        m, "slope", b, records=np.array([0, 1.2, 1.6, 2.15]), description="slope of the segment that ends in b"
    )
    y0 = 0
    y_pts = gp.Parameter(m, "y_pts", b)
    y_pts[b] = y0 + gp.Sum(k.where[(k.ord <= b.ord) & (k.ord > 1)], slope[k] * (x_pts[k] - x_pts[k.lag(1)]))
    demand = gp.Parameter(m, "demand", t, records=np.array([50, 80, 30]))

    power = gp.Variable(m, "power", "positive", t)
    power.up[t] = 100
    fuel = gp.Variable(m, "fuel", "positive", t)
    weight = gp.Variable(m, "weight", "sos2", [t, b])

    convexity = gp.Equation(m, "convexity", domain=t)
    convexity[t] = gp.Sum(b, weight[t, b]) == 1
    link_power = gp.Equation(m, "link_power", domain=t)
    link_power[t] = power[t] == gp.Sum(b, x_pts[b] * weight[t, b])
    link_fuel = gp.Equation(m, "link_fuel", domain=t)
    link_fuel[t] = fuel[t] == gp.Sum(b, y_pts[b] * weight[t, b])
    meet_demand = gp.Equation(m, "meet_demand", domain=t)
    meet_demand[t] = power[t] == demand[t]

    model = gp.Model(
        m, "from_slopes", equations=m.getEquations(), problem="MIP", sense="min", objective=gp.Sum(t, fuel[t])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value, "power": dict(power.toList()), "fuel": dict(fuel.toList())}


if __name__ == "__main__":
    print(solve())
