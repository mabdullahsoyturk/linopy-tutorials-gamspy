"""Dispatch of two generators with their own fuel curves, section 7 (piecewise-linear-constraints-tutorial.ipynb)."""

import gamspy as gp
import numpy as np


def solve():
    m = gp.Container()
    g = gp.Set(m, "g", records=["gas", "coal"], description="generators")
    t = gp.Set(m, "t", records=[1, 2, 3], description="time")
    b = gp.Set(m, "b", records=[f"b{n}" for n in range(4)], description="breakpoints")
    x_pts = gp.Parameter(m, "x_pts", [g, b], records=np.array([[0, 30, 60, 100], [0, 50, 100, 150]]))
    y_pts = gp.Parameter(m, "y_pts", [g, b], records=np.array([[0, 40, 90, 180], [0, 55, 130, 225]]))
    demand = gp.Parameter(m, "demand", t, records=np.array([80, 120, 50]))

    power = gp.Variable(m, "power", "positive", [g, t])
    power.up[g, t] = 150
    fuel = gp.Variable(m, "fuel", "positive", [g, t])
    weight = gp.Variable(m, "weight", "sos2", [g, t, b])

    convexity = gp.Equation(m, "convexity", domain=[g, t])
    convexity[g, t] = gp.Sum(b, weight[g, t, b]) == 1
    link_power = gp.Equation(m, "link_power", domain=[g, t])
    link_power[g, t] = power[g, t] == gp.Sum(b, x_pts[g, b] * weight[g, t, b])
    link_fuel = gp.Equation(m, "link_fuel", domain=[g, t])
    link_fuel[g, t] = fuel[g, t] == gp.Sum(b, y_pts[g, b] * weight[g, t, b])
    meet_demand = gp.Equation(m, "meet_demand", domain=t)
    meet_demand[t] = gp.Sum(g, power[g, t]) == demand[t]

    model = gp.Model(
        m, "fleet", equations=m.getEquations(), problem="MIP", sense="min", objective=gp.Sum((g, t), fuel[g, t])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {
        "objective": model.objective_value,
        "power": power.pivot().to_dict("index"),
        "fuel": fuel.pivot().to_dict("index"),
    }


if __name__ == "__main__":
    print(solve())
