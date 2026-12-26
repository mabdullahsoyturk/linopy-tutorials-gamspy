"""Import limits per bus from generator capacities, section 6 (building-models-from-specs.ipynb).

The bus `south` has no generators, so its limit is an empty sum, that is zero.
"""

import gamspy as gp
import numpy as np


def solve():
    m = gp.Container()
    bus = gp.Set(m, "bus", records=["north", "south"])
    g = gp.Set(m, "g", records=["g1", "g2"], description="generators")
    at_bus = gp.Set(m, "at_bus", [g, bus], records=[("g1", "north"), ("g2", "north")])
    capacity = gp.Parameter(m, "capacity", g, records=np.array([3, 4]))

    imports = gp.Variable(m, "imports", "positive", bus)
    imports.up[bus] = 100
    import_limit = gp.Equation(m, "import_limit", domain=bus)
    import_limit[bus] = imports[bus] <= gp.Sum(at_bus[g, bus], capacity[g])

    model = gp.Model(
        m, "grouped", equations=[import_limit], problem="LP", sense="max", objective=gp.Sum(bus, imports[bus])
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "imports": dict(imports.toList())}


if __name__ == "__main__":
    print(solve())
