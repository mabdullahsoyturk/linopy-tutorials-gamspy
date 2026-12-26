"""Fuel use on a convex heat-rate curve, sections 1 and 2 (piecewise-linear-constraints-tutorial.ipynb).

The notebook solves the same model with several formulations of the curve. Here the curve is written
with an SOS2 variable, with the incremental formulation, and with the interval
formulation that ships with GAMSPy.
"""

import gamspy as gp
import numpy as np

POWER_POINTS = [0, 30, 60, 100]
FUEL_POINTS = [0, 36, 84, 170]


def sos2(m, t, power, fuel):
    b = gp.Set(m, "b", records=[f"b{n}" for n in range(len(POWER_POINTS))], description="breakpoints")
    x_pts = gp.Parameter(m, "x_pts", b, records=np.array(POWER_POINTS))
    y_pts = gp.Parameter(m, "y_pts", b, records=np.array(FUEL_POINTS))
    weight = gp.Variable(m, "weight", "sos2", [t, b])
    convexity = gp.Equation(m, "convexity", domain=t)
    convexity[t] = gp.Sum(b, weight[t, b]) == 1
    link_power = gp.Equation(m, "link_power", domain=t)
    link_power[t] = power[t] == gp.Sum(b, x_pts[b] * weight[t, b])
    link_fuel = gp.Equation(m, "link_fuel", domain=t)
    link_fuel[t] = fuel[t] == gp.Sum(b, y_pts[b] * weight[t, b])


def incremental(m, t, power, fuel):
    s = gp.Set(m, "s", records=range(1, len(POWER_POINTS)), description="segments")
    dx = gp.Parameter(m, "dx", s, records=np.array([b - a for a, b in zip(POWER_POINTS, POWER_POINTS[1:])]))
    dy = gp.Parameter(m, "dy", s, records=np.array([b - a for a, b in zip(FUEL_POINTS, FUEL_POINTS[1:])]))
    fill = gp.Variable(m, "fill", "positive", [t, s], description="filled fraction of a segment")
    fill.up[t, s] = 1
    full = gp.Variable(m, "full", "binary", [t, s], description="1 if the next segment may be used")
    link_power = gp.Equation(m, "link_power", domain=t)
    link_power[t] = power[t] == POWER_POINTS[0] + gp.Sum(s, dx[s] * fill[t, s])
    link_fuel = gp.Equation(m, "link_fuel", domain=t)
    link_fuel[t] = fuel[t] == FUEL_POINTS[0] + gp.Sum(s, dy[s] * fill[t, s])
    before = gp.Equation(m, "before", domain=[t, s])
    before[t, s].where[~s.last] = full[t, s] <= fill[t, s]
    after = gp.Equation(m, "after", domain=[t, s])
    after[t, s].where[~s.first] = fill[t, s] <= full[t, s.lag(1)]


def interval(m, t, power, fuel):
    curve = gp.formulations.PWLCurve(list(zip(POWER_POINTS, FUEL_POINTS)))
    y, _ = gp.formulations.pwlinear(power, curve, method="interval")
    link_fuel = gp.Equation(m, "link_fuel", domain=t)
    link_fuel[t] = fuel[t] == y[t]


def solve_with(formulation):
    m = gp.Container()
    t = gp.Set(m, "t", records=[1, 2, 3], description="time")
    demand = gp.Parameter(m, "demand", t, records=np.array([50, 80, 30]))
    power = gp.Variable(m, "power", "positive", t)
    power.up[t] = 100
    fuel = gp.Variable(m, "fuel", "positive", t)
    formulation(m, t, power, fuel)
    meet_demand = gp.Equation(m, "meet_demand", domain=t)
    meet_demand[t] = power[t] == demand[t]

    model = gp.Model(
        m, "heat_rate", equations=m.getEquations(), problem="MIP", sense="min", objective=gp.Sum(t, fuel[t])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value, "power": dict(power.toList()), "fuel": dict(fuel.toList())}


def solve():
    results = {f.__name__: solve_with(f) for f in (sos2, incremental, interval)}
    return {**results["sos2"], "methods": results}


if __name__ == "__main__":
    print(solve())
