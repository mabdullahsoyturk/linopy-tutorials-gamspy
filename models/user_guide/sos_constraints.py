"""Facility choice with SOS1 and a piecewise-linear square with SOS2 (sos-constraints.md, examples 1 and 2)."""

import gamspy as gp
import numpy as np


def facility_location():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(4), description="locations")
    cost = gp.Parameter(m, "cost", i, records=np.array([100, 150, 120, 80]))
    benefit = gp.Parameter(m, "benefit", i, records=np.array([200, 300, 250, 180]))
    build = gp.Variable(m, "build", "sos1", i)
    build.up[i] = 1
    limit = gp.Equation(m, "limit", description="an SOS variable must appear in an equation; never binding")
    limit[...] = gp.Sum(i, build[i]) <= gp.Card(i)
    model = gp.Model(
        m,
        "location",
        equations=[limit],
        problem="MIP",
        sense="min",
        objective=-gp.Sum(i, (benefit[i] - cost[i]) * build[i]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    chosen = [location for location, level in build.toList() if level > 0.5]
    return model.objective_value, chosen


def piecewise_square():
    """Minimize the linear interpolation of x**2 on the breakpoints 0, 1, 2, 3 for x >= 1.5."""
    m = gp.Container()
    b = gp.Set(m, "b", records=range(4), description="breakpoints")
    weight = gp.Variable(m, "weight", "sos2", b)
    x = gp.Variable(m, "x", "positive")
    x.up = 3
    y = gp.Variable(m, "y", "positive")
    y.up = 9
    convexity = gp.Equation(m, "convexity")
    convexity[...] = gp.Sum(b, weight[b]) == 1
    x_interpolation = gp.Equation(m, "x_interpolation")
    x_interpolation[...] = x == gp.Sum(b, b.val * weight[b])
    y_interpolation = gp.Equation(m, "y_interpolation")
    y_interpolation[...] = y == gp.Sum(b, gp.math.sqr(b.val) * weight[b])
    x_minimum = gp.Equation(m, "x_minimum")
    x_minimum[...] = x >= 1.5
    model = gp.Model(m, "square", equations=m.getEquations(), problem="MIP", sense="min", objective=y)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return model.objective_value


def solve():
    objective, chosen = facility_location()
    return {"facility_objective": objective, "facility_chosen": chosen, "square_objective": piecewise_square()}


if __name__ == "__main__":
    print(solve())
