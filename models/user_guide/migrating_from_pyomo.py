"""Constraints whose form depends on the index (migrating-from-pyomo.ipynb).

The notebook writes the constraints with a Pyomo-like rule function: a lower bound for
odd rows and an equation for even rows. It has no objective; the sum of all variables
is minimized here to get a definite solution. The rule for row 0 is `0 == 0` and is left out.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(10))
    j = gp.Set(m, "j", records=["a", "b"])
    odd = gp.Set(m, "odd", i, description="rows with an odd number")
    odd[i] = gp.math.mod(i.val, 2)

    x = gp.Variable(m, "x", domain=[i, j])
    x.lo[i, j] = 0
    x.up[i, j] = 100

    bound_odd = gp.Equation(m, "bound_odd", domain=[i, j])
    bound_odd[odd[i], j] = i.val / 2 * x[i, j] >= i.val
    fix_even = gp.Equation(m, "fix_even", domain=[i, j])
    fix_even[i, j].where[~odd[i] & (i.val > 0)] = i.val * x[i, j] == 0

    model = gp.Model(
        m, "rules", equations=m.getEquations(), problem="LP", sense="min", objective=gp.Sum((i, j), x[i, j])
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": x.pivot().to_dict("index")}


if __name__ == "__main__":
    print(solve())
