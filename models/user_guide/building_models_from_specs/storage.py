"""A battery that shifts cheap energy into expensive hours, section 7 (building-models-from-specs.ipynb).

The state of charge is cyclic: the first hour continues from the last one.
"""

import gamspy as gp
import numpy as np


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(6), description="hours")
    load = gp.Parameter(m, "load", t, records=np.array([10] * 6))
    price = gp.Parameter(m, "price", t, records=np.array([1, 1, 1, 9, 9, 9]))
    soc_max = 20

    gen = gp.Variable(m, "gen", "positive", t)
    gen.up[t] = 1000
    charge = gp.Variable(m, "charge", "positive", t)
    charge.up[t] = soc_max
    discharge = gp.Variable(m, "discharge", "positive", t)
    discharge.up[t] = soc_max
    soc = gp.Variable(m, "soc", "positive", t, description="state of charge")
    soc.up[t] = soc_max

    balance = gp.Equation(m, "balance", domain=t)
    balance[t] = gen[t] + discharge[t] - charge[t] == load[t]
    storage = gp.Equation(m, "storage", domain=t)
    storage[t] = soc[t] == soc[t.lag(1, "circular")] + charge[t] - discharge[t]

    model = gp.Model(
        m,
        "battery",
        equations=[balance, storage],
        problem="LP",
        sense="min",
        objective=gp.Sum(t, price[t] * gen[t]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "gen": dict(gen.toList()), "soc": dict(soc.toList())}


if __name__ == "__main__":
    print(solve())
