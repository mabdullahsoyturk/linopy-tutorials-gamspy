"""Fuel bounded below by a convex curve as a pure LP, section 4 (piecewise-linear-constraints-tutorial.ipynb).

A convex curve used as a lower bound needs one linear inequality per segment and neither
binaries nor SOS2 variables.
"""

import gamspy as gp
import numpy as np

POWER_POINTS = [0, 30, 60, 100]
FUEL_POINTS = [0, 36, 84, 170]


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=[1, 2, 3], description="time")
    b = gp.Set(m, "b", records=[f"b{n}" for n in range(len(POWER_POINTS))], description="breakpoints")
    x = gp.Parameter(m, "x", b, records=np.array(POWER_POINTS))
    y = gp.Parameter(m, "y", b, records=np.array(FUEL_POINTS))
    slope = gp.Parameter(m, "slope", b, description="slope of the segment that ends in b")
    slope[b].where[~b.first] = (y[b] - y[b.lag(1)]) / (x[b] - x[b.lag(1)])
    demand = gp.Parameter(m, "demand", t, records=np.array([50, 80, 30]))

    power = gp.Variable(m, "power", "positive", t)
    power.up[t] = 100
    fuel = gp.Variable(m, "fuel", "positive", t)

    chord = gp.Equation(m, "chord", domain=[t, b])
    chord[t, b].where[~b.first] = fuel[t] >= y[b] + slope[b] * (power[t] - x[b])
    meet_demand = gp.Equation(m, "meet_demand", domain=t)
    meet_demand[t] = power[t] == demand[t]

    model = gp.Model(m, "epigraph", equations=m.getEquations(), problem="LP", sense="min", objective=gp.Sum(t, fuel[t]))
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "power": dict(power.toList()), "fuel": dict(fuel.toList())}


if __name__ == "__main__":
    print(solve())
