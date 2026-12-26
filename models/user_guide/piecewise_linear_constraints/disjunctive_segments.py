"""Two pumps with a forbidden zone between their operating bands, section 3 (piecewise-linear-constraints-tutorial)."""

import gamspy as gp
import numpy as np


def solve():
    m = gp.Container()
    p = gp.Set(m, "p", records=["p1", "p2"], description="pumps")
    t = gp.Set(m, "t", records=[1, 2, 3], description="time")
    s = gp.Set(m, "s", records=["low", "high"], description="operating bands")
    end = gp.Set(m, "end", records=["from", "to"], description="end points of a band")
    flow_pts = gp.Parameter(m, "flow_pts", [s, end], records=np.array([[5, 25], [40, 100]]))
    power_pts = gp.Parameter(m, "power_pts", [s, end], records=np.array([[1, 7], [15, 50]]))
    demand = gp.Parameter(m, "demand", t, records=np.array([30, 75, 150]))

    flow = gp.Variable(m, "flow", "positive", [p, t])
    flow.up[p, t] = 100
    power = gp.Variable(m, "power", "positive", [p, t])
    band = gp.Variable(m, "band", "binary", [p, t, s], description="1 if the pump runs in the band")
    weight = gp.Variable(m, "weight", "positive", [p, t, s, end])

    one_band = gp.Equation(m, "one_band", domain=[p, t])
    one_band[p, t] = gp.Sum(s, band[p, t, s]) == 1
    convexity = gp.Equation(m, "convexity", domain=[p, t, s])
    convexity[p, t, s] = gp.Sum(end, weight[p, t, s, end]) == band[p, t, s]
    link_flow = gp.Equation(m, "link_flow", domain=[p, t])
    link_flow[p, t] = flow[p, t] == gp.Sum((s, end), flow_pts[s, end] * weight[p, t, s, end])
    link_power = gp.Equation(m, "link_power", domain=[p, t])
    link_power[p, t] = power[p, t] == gp.Sum((s, end), power_pts[s, end] * weight[p, t, s, end])
    meet_demand = gp.Equation(m, "meet_demand", domain=t)
    meet_demand[t] = gp.Sum(p, flow[p, t]) == demand[t]

    model = gp.Model(
        m, "pumps", equations=m.getEquations(), problem="MIP", sense="min", objective=gp.Sum((p, t), power[p, t])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {
        "objective": model.objective_value,
        "flow": flow.pivot().to_dict("index"),
        "power": power.pivot().to_dict("index"),
    }


if __name__ == "__main__":
    print(solve())
