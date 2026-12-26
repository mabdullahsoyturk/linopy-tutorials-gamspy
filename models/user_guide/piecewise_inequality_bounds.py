"""A convex lower bound on fuel in three equivalent formulations (piecewise-inequality-bounds-tutorial.ipynb).

`lp` uses one inequality per segment, `sos2` interpolation weights and `incremental`
segment fractions with binaries. In the last two only the fuel link is an inequality.
"""

import gamspy as gp
import numpy as np

POWER_POINTS = [0, 30, 60, 100]
FUEL_POINTS = [0, 36, 84, 170]


def lp(m, b, x, y, power, fuel):
    chord = gp.Equation(m, "chord", domain=b)
    chord[b].where[~b.first] = fuel >= y[b] + (y[b] - y[b.lag(1)]) / (x[b] - x[b.lag(1)]) * (power - x[b])


def sos2(m, b, x, y, power, fuel):
    weight = gp.Variable(m, "weight", "sos2", b)
    convexity = gp.Equation(m, "convexity")
    convexity[...] = gp.Sum(b, weight[b]) == 1
    link_power = gp.Equation(m, "link_power")
    link_power[...] = power == gp.Sum(b, x[b] * weight[b])
    link_fuel = gp.Equation(m, "link_fuel")
    link_fuel[...] = fuel >= gp.Sum(b, y[b] * weight[b])


def incremental(m, b, x, y, power, fuel):
    # Element b stands for the segment that ends in breakpoint b, so the first element is unused.
    fill = gp.Variable(m, "fill", "positive", b)
    fill.up[b] = 1
    full = gp.Variable(m, "full", "binary", b)
    link_power = gp.Equation(m, "link_power")
    link_power[...] = power == POWER_POINTS[0] + gp.Sum(b.where[~b.first], (x[b] - x[b.lag(1)]) * fill[b])
    link_fuel = gp.Equation(m, "link_fuel")
    link_fuel[...] = fuel >= FUEL_POINTS[0] + gp.Sum(b.where[~b.first], (y[b] - y[b.lag(1)]) * fill[b])
    before = gp.Equation(m, "before", domain=b)
    before[b].where[~b.first & ~b.last] = full[b] <= fill[b]
    after = gp.Equation(m, "after", domain=b)
    after[b].where[b.ord > 2] = fill[b] <= full[b.lag(1)]


def fuel_at(formulation, power_value):
    m = gp.Container()
    b = gp.Set(m, "b", records=[f"b{n}" for n in range(len(POWER_POINTS))], description="breakpoints")
    x = gp.Parameter(m, "x", b, records=np.array(POWER_POINTS))
    y = gp.Parameter(m, "y", b, records=np.array(FUEL_POINTS))
    power = gp.Variable(m, "power", "positive")
    power.up = 100
    fuel = gp.Variable(m, "fuel", "positive")
    fuel.up = 200
    formulation(m, b, x, y, power, fuel)
    fix_power = gp.Equation(m, "fix_power")
    fix_power[...] = power == power_value

    problem = "LP" if formulation is lp else "MIP"
    model = gp.Model(m, "bound", equations=m.getEquations(), problem=problem, sense="min", objective=fuel)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return model.objective_value


def solve():
    return {formulation.__name__: fuel_at(formulation, 60) for formulation in (lp, sos2, incremental)}


if __name__ == "__main__":
    print(solve())
