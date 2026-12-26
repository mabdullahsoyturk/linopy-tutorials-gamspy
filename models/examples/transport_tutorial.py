"""Dantzig's transport problem (transport-tutorial.ipynb)."""

import gamspy as gp
import numpy as np


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=["seattle", "san-diego"], description="canning plants")
    j = gp.Set(m, "j", records=["new-york", "chicago", "topeka"], description="markets")
    a = gp.Parameter(m, "a", i, records=np.array([350, 600]), description="capacity of plant i in cases")
    b = gp.Parameter(m, "b", j, records=np.array([325, 300, 275]), description="demand at market j in cases")
    d = gp.Parameter(
        m,
        "d",
        [i, j],
        records=np.array([[2.5, 1.7, 1.8], [2.5, 1.8, 1.4]]),
        description="distance in thousands of miles",
    )
    f = 90  # freight in dollars per case per thousand miles
    c = gp.Parameter(m, "c", [i, j], description="transport cost in thousands of dollars per case")
    c[i, j] = f * d[i, j] / 1000

    x = gp.Variable(m, "x", "positive", [i, j], description="shipment quantities in cases")

    supply = gp.Equation(m, "supply", domain=i, description="observe supply limit at plant i")
    supply[i] = gp.Sum(j, x[i, j]) <= a[i]
    demand = gp.Equation(m, "demand", domain=j, description="satisfy demand at market j")
    demand[j] = gp.Sum(i, x[i, j]) >= b[j]

    transport = gp.Model(
        m,
        "transport",
        equations=[supply, demand],
        problem="LP",
        sense="min",
        objective=gp.Sum((i, j), c[i, j] * x[i, j]),
    )
    transport.solve()
    assert transport.status == gp.ModelStatus.OptimalGlobal
    return {"objective": transport.objective_value, "x": x.pivot().to_dict("index")}


if __name__ == "__main__":
    print(solve())
