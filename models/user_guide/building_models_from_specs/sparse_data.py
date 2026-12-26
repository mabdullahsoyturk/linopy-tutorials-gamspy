"""Constraint coefficients with a missing value, section 5 (building-models-from-specs.ipynb).

The notebook shows how linopy refuses missing data and two ways to repair the model: to leave out the
constraint of the period without data, or to use an explicit zero. In GAMS a missing record is zero, so
the constraint `0 * x <= 0` holds either way and only the `where` condition decides whether the row exists.
"""

import gamspy as gp
import numpy as np


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=[0, 1, 2])
    c = gp.Parameter(m, "c", t, records=np.array([0, 4, 5]))
    w = gp.Parameter(m, "w", t, records=[(1, 1), (2, 1)], description="no record for period 0")

    x = gp.Variable(m, "x", "positive", t)
    x.up[t] = 10
    cap_where = gp.Equation(m, "cap_where", domain=t)
    cap_where[t].where[w[t]] = w[t] * x[t] <= c[t]
    cap_filled = gp.Equation(m, "cap_filled", domain=t)
    cap_filled[t] = w[t] * x[t] <= c[t]

    results = {}
    for name, cap in {"where": cap_where, "filled": cap_filled}.items():
        model = gp.Model(m, name, equations=[cap], problem="LP", sense="max", objective=gp.Sum(t, x[t]))
        model.solve()
        assert model.status == gp.ModelStatus.OptimalGlobal
        results[f"objective_{name}"] = model.objective_value
    return results


if __name__ == "__main__":
    print(solve())
