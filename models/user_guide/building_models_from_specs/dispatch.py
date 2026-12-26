"""Least-cost dispatch of a generator fleet, sections 1 to 4 and 9 (building-models-from-specs.ipynb).

The notebook writes the model as a mathspec YAML program. `spend` and `usage` are its
named expressions, evaluated after the solve. The last result repeats the solve with doubled costs, as at the
end of the notebook.
"""

import gamspy as gp
import numpy as np


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=[0, 1, 2], description="dispatch periods")
    g = gp.Set(m, "g", records=["wind", "gas"], description="generating units")
    p_max = gp.Parameter(m, "p_max", g, records=np.array([100, 200]), description="installed capacity")
    load = gp.Parameter(m, "load", t, records=np.array([80, 150, 50]), description="demand to be met")
    cost = gp.Parameter(m, "cost", g, records=np.array([0, 50]), description="marginal cost")
    has_capacity = gp.Set(m, "has_capacity", g, description="units that can run")
    has_capacity[g] = p_max[g] > 0

    p = gp.Variable(m, "p", "positive", [g, t], description="output of a generator in a period")
    p.up[g, t] = p_max[g]
    power_balance = gp.Equation(m, "power_balance", domain=t)
    power_balance[t] = gp.Sum(has_capacity[g], p[g, t]) == load[t]

    model = gp.Model(
        m,
        "dispatch",
        equations=[power_balance],
        problem="LP",
        sense="min",
        objective=gp.Sum((has_capacity[g], t), cost[g] * p[g, t]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal

    spend = gp.Parameter(m, "spend", t)
    spend[t] = gp.Sum(g, cost[g] * p.l[g, t])
    usage = gp.Parameter(m, "usage", [g, t])
    usage[g, t] = p.l[g, t] / p_max[g]
    results = {
        "objective": model.objective_value,
        "p": p.pivot().to_dict("index"),
        "spend": spend.toDense().tolist(),
        "usage": usage.toDense().tolist(),
    }

    cost[g] = 2 * cost[g]
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {**results, "objective_doubled_cost": model.objective_value}


if __name__ == "__main__":
    print(solve())
