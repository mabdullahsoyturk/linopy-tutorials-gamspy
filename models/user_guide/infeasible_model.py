"""An infeasible LP and an irreducible set of conflicting constraints (infeasible-model.ipynb).

The notebook asks Gurobi for an irreducible infeasible subsystem. Here it is found with
a deletion filter: drop one constraint after the other and put it back if
the remaining model becomes feasible.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    time = gp.Set(m, "time", records=range(10))
    con = gp.Set(m, "con", records=["x_max", "y_max", "sum_min"])
    active = gp.Parameter(m, "active", [con, time], description="1 if the constraint is part of the model")
    active[con, time] = 1
    x = gp.Variable(m, "x", "positive", time)
    y = gp.Variable(m, "y", "positive", time)

    x_max = gp.Equation(m, "x_max", domain=time)
    x_max[time].where[active["x_max", time]] = x[time] <= 5
    y_max = gp.Equation(m, "y_max", domain=time)
    y_max[time].where[active["y_max", time]] = y[time] <= 5
    sum_min = gp.Equation(m, "sum_min", domain=time)
    sum_min[time].where[active["sum_min", time]] = x[time] + y[time] >= 12

    model = gp.Model(
        m, "infeasible", equations=m.getEquations(), problem="LP", sense="min", objective=gp.Sum(time, 0 * x[time])
    )

    def feasible():
        model.solve()
        return model.status == gp.ModelStatus.OptimalGlobal

    result = {"feasible": feasible()}
    conflict = []
    for c in con.toList():
        for t in time.toList():
            active[c, t] = 0
            if feasible():
                active[c, t] = 1
                conflict.append((c, t))
    return {**result, "conflict_size": len(conflict), "conflict": conflict}


if __name__ == "__main__":
    print(solve())
