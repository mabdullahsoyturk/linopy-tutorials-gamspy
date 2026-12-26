"""Run the code cells of the upstream notebooks and record their results in oracle/expected.json.

    PYTHONPATH=<checkout> PYTHONHASHSEED=0 python oracle/run_reference.py <checkout of PyPSA/linopy>

The cells are executed unmodified, in order, with the linopy version of the checkout.
Plots go to a non-interactive backend. linopy.Model.solve is wrapped to record the
objective, the solution and the duals of every solve.
"""

import json
import os
import re
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import linopy  # noqa: E402
import numpy as np  # noqa: E402

warnings.simplefilter("ignore")
ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = Path(sys.argv[1]).resolve()
assert Path(linopy.__file__).is_relative_to(UPSTREAM), "put the checkout on PYTHONPATH"
assert os.environ.get("PYTHONHASHSEED") == "0", "energy-resource-build seeds its random data with hash()"

solves = []
original_solve = linopy.Model.solve


def recording_solve(self, *args, **kwargs):
    result = original_solve(self, *args, **kwargs)
    optimal = self.termination_condition == "optimal"
    solves.append(
        {
            "status": self.termination_condition,
            "objective": float(self.objective.value) if optimal else None,
            "solution": {k: v.copy(deep=True) for k, v in self.solution.items()} if optimal else {},
            "dual": {k: v.copy(deep=True) for k, v in self.dual.items()} if optimal and len(self.dual) else {},
        }
    )
    return result


linopy.Model.solve = recording_solve


def run(notebook, stop=None):
    """Execute the code cells of a notebook and return its namespace and its solves."""
    solves.clear()
    cells = json.loads((UPSTREAM / "doc" / notebook).read_text())["cells"]
    ns = {"display": lambda *args: None, "__name__": "notebook"}
    for number, cell in enumerate(cells[:stop]):
        source = "".join(cell["source"])
        if cell["cell_type"] == "code":
            exec(compile(source, f"{notebook}[{number}]", "exec"), ns)
    return ns, list(solves)


def snippet(document, heading):
    """Execute the first python block below a heading of a markdown page."""
    solves.clear()
    text = (UPSTREAM / "doc" / document).read_text()
    block = re.search(r"```python\n(.*?)```", text[text.index(heading) :], re.S).group(1)
    ns = {}
    exec("import linopy\nimport numpy as np\nimport pandas as pd\nimport xarray as xr\n" + block, ns)
    return ns, list(solves)


def record(array):
    """DataArray to a nested dict with string labels."""
    if array.ndim == 0:
        return float(array)
    label = array.dims[0]
    if np.issubdtype(array[label].dtype, np.datetime64):
        names = array[label].dt.strftime("%Y-%m-%d %H:%M").values
    else:
        names = array[label].values
    return {str(name): record(array.isel({label: n}, drop=True)) for n, name in enumerate(names)}


cases = {}


def case(model, source, expected, kind="executed", **extra):
    cases[f"models/{model}.py"] = {"source": f"doc/{source}", "kind": kind, **extra, "expected": expected}
    print(model, str(expected)[:300], flush=True)


def values(solve, *names):
    return {"objective": solve["objective"], **{n: record(solve["solution"][n]) for n in names}}


def main():
    # home
    _, s = run("home/create-a-model.ipynb")
    case("home/create_a_model", "home/create-a-model.ipynb", values(s[0], "x", "y"))
    _, s = run("home/create-a-model-with-coordinates.ipynb")
    case("home/create_a_model_with_coordinates", "home/create-a-model-with-coordinates.ipynb", values(s[0], "x", "y"))

    # examples
    _, s = run("examples/transport-tutorial.ipynb")
    case(
        "examples/transport_tutorial",
        "examples/transport-tutorial.ipynb",
        {"objective": s[0]["objective"]},
        note="Alternative optima: New York can be served from either plant at the same cost.",
    )
    ns, s = run("examples/sudoku.ipynb")
    case(
        "examples/sudoku",
        "examples/sudoku.ipynb",
        {"objective": s[0]["objective"], "grid": ["".join(map(str, row)) for row in ns["result"].to_numpy()]},
    )
    ns, s = run("examples/energy-resource-build.ipynb")
    as_written = s[0]["objective"]
    first_month = ns["build_out"].isel(datetime=[0]) * ns["unit_cost_profiles_xr"].isel(datetime=[0])
    ns["m"].objective = ns["total_cost"] + first_month.sum()
    ns["m"].solve(solver_name="highs", output_flag=False)
    case(
        "examples/energy_resource_build",
        "examples/energy-resource-build.ipynb",
        {"objective": solves[-1]["objective"], "objective_first_month_free": as_written},
        note="Upstream bug: the text says that the capacity of the first month is charged, but under linopy 1.0 "
        "arithmetic the shifted term is absent there and drops it from the objective, so the notebook as written has "
        "the optimum 0. The first-month cost was added for `objective`; linopy 0.10.1, where the shift counts as "
        "zero, gives the same 33.525585 with the unmodified notebook. Upstream seeds its random profiles with "
        "hash(), so the data of the run with PYTHONHASHSEED=0 are stored.",
    )
    for name, frame in {
        "energy_needs": ns["dummy_energy_needs_df"][["energy_needs_aMW"]],
        "resource_profiles": ns["df_profiles"],
        "unit_costs": ns["df_unit_cost_profiles"],
    }.items():
        frame = frame.copy()
        frame.index = frame.index.strftime("%Y-%m")
        frame.to_csv(ROOT / "data" / f"{name}.csv", index_label="month")

    # user guide
    ns, s = run("user-guide/infeasible-model.ipynb")
    case(
        "user_guide/infeasible_model",
        "user-guide/infeasible-model.ipynb",
        {"feasible": s[0]["status"] != "infeasible", "conflict_size": len(ns["labels"])},
    )

    ns, s = run("user-guide/migrating-from-pyomo.ipynb")
    ns["m"].add_objective(ns["x"].sum())
    ns["m"].solve(solver_name="highs", output_flag=False)
    case(
        "user_guide/migrating_from_pyomo",
        "user-guide/migrating-from-pyomo.ipynb",
        values(solves[-1], "x"),
        kind="derived",
        note="The notebook builds the model without objective and does not solve it. The sum of x was minimized here.",
    )

    x_pts = "user-guide/piecewise-linear-constraints-tutorial.ipynb"
    _, s = run(x_pts)
    assert len(s) == 10
    folder = "user_guide/piecewise_linear_constraints/"
    first = values(s[0], "power", "fuel")
    assert all(record(s[n]["solution"]["fuel"]) == first["fuel"] for n in (1, 2, 3))
    case(folder + "getting_started", x_pts, first)
    case(folder + "disjunctive_segments", x_pts, {"objective": s[4]["objective"]}, note="The two pumps are identical.")
    case(folder + "inequality_bounds", x_pts, values(s[5], "power", "fuel"))
    case(folder + "unit_commitment", x_pts, values(s[6], "commit", "power", "fuel", "backup"))
    case(folder + "chp_plant", x_pts, values(s[7], "power", "fuel", "heat"))
    case(folder + "generator_fleet", x_pts, values(s[8], "power", "fuel"))
    case(folder + "slopes", x_pts, values(s[9], "power", "fuel"))

    source = "user-guide/piecewise-inequality-bounds-tutorial.ipynb"
    _, s = run(source)
    methods = {k: v["objective"] for k, v in zip(("lp", "sos2", "incremental"), s, strict=True)}
    case("user_guide/piecewise_inequality_bounds", source, methods)

    source = "user-guide/building-models-from-specs.ipynb"
    ns, s = run(source)
    folder = "user_guide/building_models_from_specs/"
    case(
        folder + "dispatch",
        source,
        {
            "objective": s[0]["objective"],
            "p": record(s[0]["solution"]["p"].transpose("generator", "snapshot")),
            "spend": ns["results"]["spend"].values.tolist(),
            "usage": ns["results"]["usage"].transpose("generator", "snapshot").values.tolist(),
            "objective_doubled_cost": float(ns["edited"].objective.value),
        },
    )
    case(
        folder + "sparse_data",
        source,
        {"objective_where": float(ns["wm"].objective.value), "objective_filled": float(ns["fm2"].objective.value)},
    )
    case(
        folder + "grouped_imports",
        source,
        {"objective": float(ns["gm"].objective.value), "imports": record(ns["gm"].solution["imports"])},
    )
    case(folder + "storage", source, {"objective": float(ns["bm"].objective.value)}, note="Alternative optima.")

    _, s = run("user-guide/sparse-models.ipynb")
    case("user_guide/sparse_models", "user-guide/sparse-models.ipynb", {"objective": s[0]["objective"]})

    ns, s = run("user-guide/long-form-inputs.ipynb")
    case(
        "user_guide/long_form_inputs",
        "user-guide/long-form-inputs.ipynb",
        {
            "objective": s[0]["objective"],
            "co2_cap_dual": record(s[0]["dual"]["co2_cap"]),
            "revenue": record((ns["price"] * ns["p"].solution).sum("snapshot")),
        },
    )

    _, s = run("user-guide/manipulating-models.ipynb")
    case(
        "user_guide/manipulating_models",
        "user-guide/manipulating-models.ipynb",
        {
            "objectives": [x["objective"] for x in s],
            "con1_dual": record(s[-1]["dual"]["con1"]),
        },
    )

    ns, s = run("user-guide/numerical-scaling.ipynb")
    two = []
    for scales in ({}, {"scale_small": 1e3, "scale_big": 1e-3}):
        two_model = ns["two_generators"](**scales)
        two_model.solve(solver_name="highs", output_flag=False)
        two.append(float(two_model.objective.value))
    case(
        "user_guide/numerical_scaling",
        "user-guide/numerical-scaling.ipynb",
        {
            "unscaled": ns["unscaled"],
            "scaled": ns["scaled"],
            "ranges": {
                k: ns["ranges"](ns["stages"][stage]).loc["matrix", ["min", "max"]].tolist()
                for k, stage in {"unscaled": "unscaled", "scaled": "cost in k€"}.items()
            },
            "two_generators": two[0],
            "two_generators_scaled": two[1],
        },
    )

    ns, s = run("user-guide/using-solvers.ipynb")
    case(
        "user_guide/using_solvers",
        "user-guide/using-solvers.ipynb",
        {"objective": s[0]["objective"], "sos1_objective": float(ns["m"].objective.value)},
    )

    ns, _ = run("user-guide/solve-on-remote.ipynb", stop=4)
    ns["m"].solve(solver_name="highs", output_flag=False)
    case("user_guide/solve_on_remote", "user-guide/solve-on-remote.ipynb", {"objective": solves[-1]["objective"]})

    facility, _ = snippet("user-guide/sos-constraints.md", "### Example 1")
    square, _ = snippet("user-guide/sos-constraints.md", "### Example 2")
    case(
        "user_guide/sos_constraints",
        "user-guide/sos-constraints.md",
        {
            "facility_objective": float(facility["m"].objective.value),
            "facility_chosen": [str(facility["selected_location"])],
            "square_objective": float(square["m"].objective.value),
        },
    )

    (ROOT / "oracle" / "expected.json").write_text(json.dumps(cases, indent=2) + "\n")


main()
