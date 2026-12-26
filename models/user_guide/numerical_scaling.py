"""Scale factors for badly scaled LPs (numerical-scaling.ipynb).

linopy multiplies a variable or row by its `scaling`; the GAMS attribute `scale` divides by it, so the factors
are reciprocal. Levels and marginals are reported in the original units in both cases. GAMS has no scale factor for
an objective, so the objective is multiplied by 1e-3 and its value and duals are converted back here.
`ranges` holds the smallest and largest absolute matrix coefficient that the solver receives.
"""

import gamspy as gp
import numpy as np


def capacity_model(scale_p=1.0, scale_e=1.0, scale_link=1.0, scale_demand=1.0, scale_obj=1.0):
    """A generator with its capacity p in GW and its energy e in MWh."""
    m = gp.Container()
    p = gp.Variable(m, "p", "positive")
    p.up = 1e-3
    p.scale = 1 / scale_p
    e = gp.Variable(m, "e", "positive")
    e.scale = 1 / scale_e
    link = gp.Equation(m, "link")
    link[...] = 1e6 * p - e == 0
    link.scale = 1 / scale_link
    demand = gp.Equation(m, "demand")
    demand[...] = e >= 500
    demand.scale = 1 / scale_demand

    objective = scale_obj * (3e5 * p + 2 * e)
    model = gp.Model(m, "capacity", equations=[link, demand], problem="LP", sense="min", objective=objective)
    options = gp.Options(enable_scaling=True)
    model.solve(options=options)
    assert model.status == gp.ModelStatus.OptimalGlobal
    jacobian = model.getModelInstance(options).jacobian.reset_index()
    matrix = jacobian.loc[jacobian["equation"].isin(["link", "demand"]), "coefficient"].abs()
    return {
        "p": p.toValue(),
        "e": e.toValue(),
        "objective": model.objective_value / scale_obj,
        "link_dual": link.toValue("marginal") / scale_obj,
        "demand_dual": demand.toValue("marginal") / scale_obj,
    }, [float(matrix.min()), float(matrix.max())]


def two_generators(scale_small=1.0, scale_big=1.0):
    m = gp.Container()
    i = gp.Set(m, "i", records=["small", "big"])
    upper = gp.Parameter(m, "upper", i, records=np.array([2e-3, 2e3]))
    cost = gp.Parameter(m, "cost", i, records=np.array([5, 30]))
    x = gp.Variable(m, "x", "positive", i)
    x.up[i] = upper[i]
    x.scale["small"] = 1 / scale_small
    x.scale["big"] = 1 / scale_big
    balance = gp.Equation(m, "balance")
    balance[...] = gp.Sum(i, x[i]) >= 1e3
    model = gp.Model(
        m, "generators", equations=[balance], problem="LP", sense="min", objective=gp.Sum(i, cost[i] * x[i])
    )
    model.solve(options=gp.Options(enable_scaling=True))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    unscaled, unscaled_range = capacity_model()
    scaled, scaled_range = capacity_model(1e3, 1e-3, 1e-3, 1e-3, 1e-3)
    return {
        "unscaled": unscaled,
        "scaled": scaled,
        "ranges": {"unscaled": unscaled_range, "scaled": scaled_range},
        "two_generators": two_generators(),
        "two_generators_scaled": two_generators(1e3, 1e-3),
    }


if __name__ == "__main__":
    print(solve())
