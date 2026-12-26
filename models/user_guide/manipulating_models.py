"""Changing bounds, constraints and the objective of a solved model (manipulating-models.ipynb).

Bounds and right-hand sides are changed by assigning to `x.lo` and to parameters. The last part adds
binaries, fixes them at their optimal values and solves the relaxed model to get duals.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    time = gp.Set(m, "time", records=range(10))
    x = gp.Variable(m, "x", "positive", time)
    y = gp.Variable(m, "y", "positive", time)
    rhs = gp.Parameter(m, "rhs", records=10, description="factor on the right-hand side of con1")
    y_coef = gp.Parameter(m, "y_coef", records=7, description="coefficient of y in con1")
    y_cost = gp.Parameter(m, "y_cost", records=2)

    con1 = gp.Equation(m, "con1", domain=time)
    con1[time] = 3 * x[time] + y_coef * y[time] >= rhs * time.val
    con2 = gp.Equation(m, "con2", domain=time)
    con2[time] = 5 * x[time] + 2 * y[time] >= 3 * time.val
    cost = gp.Sum(time, x[time] + y_cost * y[time])

    objectives = []

    def run(model):
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
        objectives.append(model.objective_value)

    lp = gp.Model(m, "lp", equations=[con1, con2], problem="LP", sense="min", objective=cost)
    run(lp)
    run(lp)  # the notebook solves the first model twice
    x.lo[time] = 1
    run(lp)
    x.lo[time] = 10 - time.val
    run(lp)
    rhs[...] = 8
    run(lp)
    y_coef[...] = 8
    run(lp)
    y_cost[...] = 3
    run(lp)

    # x can only exceed 5 when z is active, and activation is penalized
    z = gp.Variable(m, "z", "binary", time)
    capacity = gp.Equation(m, "capacity", domain=time)
    capacity[time] = x[time] <= 5 + 100 * z[time]
    penalized = cost + gp.Sum(time, 10 * z[time])
    mip = gp.Model(m, "mip", equations=[con1, con2, capacity], problem="MIP", sense="min", objective=penalized)
    run(mip)

    z.fx[time] = gp.math.Round(z.l[time])
    fixed = gp.Model(m, "fixed", equations=[con1, con2, capacity], problem="RMIP", sense="min", objective=penalized)
    run(fixed)
    return {"objective": objectives[-1], "objectives": objectives, "con1_dual": con1.toDict("marginal")}


if __name__ == "__main__":
    print(solve())
