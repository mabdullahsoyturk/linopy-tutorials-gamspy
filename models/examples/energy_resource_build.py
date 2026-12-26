"""Least-cost build-out of wind and solar capacity over 120 months (energy-resource-build.ipynb).

The variable is the cumulative capacity, which never decreases, and the capacity
added in a month is paid at the unit cost of that month.

The text of the notebook says that the whole capacity of the first month is
charged. Under the arithmetic rules of linopy 1.0, which the upstream commit
uses, `build_out - build_out.shift(datetime=1)` is absent in the first month, so
the notebook as written gives that capacity away for free and its optimum is zero.
`objective` is the optimum of the model described in the text,
`objective_first_month_free` is that of the code as written.
"""

from pathlib import Path

import gamspy as gp
import pandas as pd

DATA = Path(__file__).resolve().parent.parent.parent / "data"


def load(name):
    return pd.read_csv(DATA / f"{name}.csv", index_col="month")


def solve():
    m = gp.Container()
    profiles = load("resource_profiles")
    t = gp.Set(m, "t", records=profiles.index, description="months")
    r = gp.Set(m, "r", records=profiles.columns, description="resources")
    need = gp.Parameter(m, "need", t, records=load("energy_needs").reset_index())
    profile = gp.Parameter(m, "profile", [t, r], records=profiles.stack().reset_index())
    unit_cost = gp.Parameter(m, "unit_cost", [t, r], records=load("unit_costs").stack().reset_index())

    build_out = gp.Variable(m, "build_out", "positive", [t, r], description="cumulative installed capacity")

    increasing = gp.Equation(m, "increasing", domain=[t, r])
    increasing[t, r].where[~t.first] = build_out[t, r] >= build_out[t.lag(1), r]
    meet_energy_need = gp.Equation(m, "meet_energy_need", domain=t)
    meet_energy_need[t] = gp.Sum(r, profile[t, r] * build_out[t, r]) >= need[t]

    added = build_out[t, r] - build_out[t.lag(1), r]  # the lagged term does not exist in the first month
    results = {}
    for key, cost in {
        "objective": gp.Sum((t, r), unit_cost[t, r] * added),
        "objective_first_month_free": gp.Sum((t, r), (unit_cost[t, r] * added).where[~t.first]),
    }.items():
        model = gp.Model(m, key, equations=[increasing, meet_energy_need], problem="LP", sense="min", objective=cost)
        model.solve()
        assert model.status == gp.ModelStatus.OptimalGlobal
        results[key] = model.objective_value
    return results


if __name__ == "__main__":
    print(solve())
