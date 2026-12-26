"""Three-country dispatch with links and emission caps from long-form tables (long-form-inputs.ipynb).

GAMSPy symbols take records in long form directly, so the tables need no pivoting. Generators without an
availability record are always available.
"""

import gamspy as gp
import pandas as pd

SNAPSHOTS = ["2030-01-01 00:00", "2030-01-01 06:00", "2030-01-01 12:00", "2030-01-01 18:00"]
GENERATORS = pd.DataFrame(
    {
        "gen": ["coal_de", "wind_de", "solar_fr", "nuke_fr", "gas_nl"],
        "bus": ["DE", "DE", "FR", "FR", "NL"],
        "p_nom": [300, 200, 150, 400, 250],
        "cost": [30, 0, 0, 10, 50],
        "co2": [0.9, 0, 0, 0, 0.4],
    }
)
AVAILABILITY = {"wind_de": [0.8, 0.6, 0.3, 0.5], "solar_fr": [0.0, 0.7, 0.9, 0.1]}
LOAD = {"DE": [400, 450, 500, 420], "FR": [300, 350, 380, 320], "NL": [150, 200, 220, 180]}
PORTS = [  # link, bus, sign of the flow at the bus
    ("DE-FR", "DE", -1), ("DE-FR", "FR", 1), ("DE-NL", "DE", -1), ("DE-NL", "NL", 1), ("FR-NL", "FR", -1),
    ("FR-NL", "NL", 1),
]  # fmt: skip
ZONES = [("coal_de", "DE"), ("gas_nl", "NL")]
CAPS = {"DE": 800, "NL": 500}


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=SNAPSHOTS, description="snapshots")
    g = gp.Set(m, "g", records=GENERATORS["gen"], description="generators")
    bus = gp.Set(m, "bus", records=["DE", "FR", "NL"])
    link = gp.Set(m, "link", records=["DE-FR", "DE-NL", "FR-NL"])
    at_bus = gp.Set(m, "at_bus", [g, bus], records=GENERATORS[["gen", "bus"]])
    in_zone = gp.Set(m, "in_zone", [g, bus], records=ZONES, description="emission zone, only for emitting units")
    p_nom = gp.Parameter(m, "p_nom", g, records=GENERATORS[["gen", "p_nom"]])
    cost = gp.Parameter(m, "cost", g, records=GENERATORS[["gen", "cost"]])
    co2 = gp.Parameter(m, "co2", g, records=GENERATORS[["gen", "co2"]])
    long_availability = [(gen, s, v) for gen, series in AVAILABILITY.items() for s, v in zip(SNAPSHOTS, series)]
    variable_renewable = gp.Set(m, "variable_renewable", g, records=list(AVAILABILITY))
    availability = gp.Parameter(m, "availability", [g, t], records=long_availability)
    availability[g, t].where[~variable_renewable[g]] = 1
    load = gp.Parameter(
        m, "load", [bus, t], records=[(b, s, v) for b, series in LOAD.items() for s, v in zip(SNAPSHOTS, series)]
    )
    sign = gp.Parameter(m, "sign", [link, bus], records=PORTS)
    cap = gp.Parameter(m, "cap", bus, records=list(CAPS.items()))

    p = gp.Variable(m, "p", "positive", [g, t], description="dispatch")
    p.up[g, t] = p_nom[g] * availability[g, t]
    f = gp.Variable(m, "f", domain=[link, t], description="flow")
    f.lo[link, t] = -200
    f.up[link, t] = 200

    balance = gp.Equation(m, "balance", domain=[bus, t])
    balance[bus, t] = gp.Sum(at_bus[g, bus], p[g, t]) + gp.Sum(link, sign[link, bus] * f[link, t]) == load[bus, t]
    co2_cap = gp.Equation(m, "co2_cap", domain=bus)
    co2_cap[bus].where[cap[bus]] = gp.Sum((in_zone[g, bus], t), co2[g] * p[g, t]) <= cap[bus]

    model = gp.Model(
        m,
        "european_dispatch",
        equations=[balance, co2_cap],
        problem="LP",
        sense="min",
        objective=gp.Sum((g, t), cost[g] * p[g, t]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal

    revenue = gp.Parameter(m, "revenue", g, description="nodal price times output")
    revenue[g] = gp.Sum((at_bus[g, bus], t), balance.m[bus, t] * p.l[g, t])
    return {
        "objective": model.objective_value,
        "p": p.pivot().to_dict("index"),
        "co2_cap_dual": {zone: co2_cap.toDict("marginal")[zone] for zone in CAPS},
        "revenue": dict(revenue.toList()),
    }


if __name__ == "__main__":
    print(solve())
