# linopy tutorials in GAMSPy

GAMSPy translations of the models in the documentation notebooks of
[linopy](https://github.com/PyPSA/linopy): the first LPs, the transport problem,
sudoku, capacity expansion, piecewise-linear curves, storage, sparse and
long-form data, model changes with duals, scaling and infeasibility analysis.

Translated from `PyPSA/linopy` at commit `1cb77425685bc58da35aa2bb0ff3ac10650f00a0` (linopy 1.0 development version).
This is an independent adaptation, not affiliated with the linopy authors.

## Usage

```sh
uv sync
uv run gamspy install solver highs --use-uv
uv run python models/examples/transport_tutorial.py   # run one model
uv run pytest -n 4                                    # compare every model with its reference value
```

## How the translations are checked

Each model defines `solve()`, which returns its results. The test suite compares
them with `oracle/expected.json`, which was recorded by running the unmodified code
cells of the notebooks with the linopy version of the same commit:

```sh
PYTHONPATH=<checkout> PYTHONHASHSEED=0 python oracle/run_reference.py <checkout of PyPSA/linopy>
```

The script needs HiGHS, Gurobi (the size-limited license is enough) and mathspec 0.5.0a2.
Where a model has several optimal solutions, only the objective is compared.
`migrating_from_pyomo` has no objective upstream; the reference is the upstream model with an added objective.

## Known upstream issue

`examples/energy-resource-build.ipynb` says that all capacity built in the first month is paid for.
Under the arithmetic rules of linopy 1.0 the first difference `build_out - build_out.shift(datetime=1)` is absent,
so the notebook as written has an optimal cost of zero. The translation solves both the model of the text and
the model as written, see the note in `oracle/expected.json`.

## Models

| Model | Description | Translated from | Reference value |
|---|---|---|---|
| [examples/energy_resource_build](models/examples/energy_resource_build.py) | Least-cost build-out of wind and solar capacity over 120 months (energy-resource-build.ipynb). | `doc/examples/energy-resource-build.ipynb` | executed |
| [examples/sudoku](models/examples/sudoku.py) | Sudoku with one binary per row, column and digit (sudoku.ipynb). | `doc/examples/sudoku.ipynb` | executed |
| [examples/transport_tutorial](models/examples/transport_tutorial.py) | Dantzig's transport problem (transport-tutorial.ipynb). | `doc/examples/transport-tutorial.ipynb` | executed |
| [home/create_a_model](models/home/create_a_model.py) | A first LP with two variables (create-a-model.ipynb). | `doc/home/create-a-model.ipynb` | executed |
| [home/create_a_model_with_coordinates](models/home/create_a_model_with_coordinates.py) | The two-variable LP repeated over ten time steps (create-a-model-with-coordinates.ipynb). | `doc/home/create-a-model-with-coordinates.ipynb` | executed |
| [user_guide/building_models_from_specs/dispatch](models/user_guide/building_models_from_specs/dispatch.py) | Least-cost dispatch of a generator fleet, sections 1 to 4 and 9 (building-models-from-specs.ipynb). | `doc/user-guide/building-models-from-specs.ipynb` | executed |
| [user_guide/building_models_from_specs/grouped_imports](models/user_guide/building_models_from_specs/grouped_imports.py) | Import limits per bus from generator capacities, section 6 (building-models-from-specs.ipynb). | `doc/user-guide/building-models-from-specs.ipynb` | executed |
| [user_guide/building_models_from_specs/sparse_data](models/user_guide/building_models_from_specs/sparse_data.py) | Constraint coefficients with a missing value, section 5 (building-models-from-specs.ipynb). | `doc/user-guide/building-models-from-specs.ipynb` | executed |
| [user_guide/building_models_from_specs/storage](models/user_guide/building_models_from_specs/storage.py) | A battery that shifts cheap energy into expensive hours, section 7 (building-models-from-specs.ipynb). | `doc/user-guide/building-models-from-specs.ipynb` | executed |
| [user_guide/infeasible_model](models/user_guide/infeasible_model.py) | An infeasible LP and an irreducible set of conflicting constraints (infeasible-model.ipynb). | `doc/user-guide/infeasible-model.ipynb` | executed |
| [user_guide/long_form_inputs](models/user_guide/long_form_inputs.py) | Three-country dispatch with links and emission caps from long-form tables (long-form-inputs.ipynb). | `doc/user-guide/long-form-inputs.ipynb` | executed |
| [user_guide/manipulating_models](models/user_guide/manipulating_models.py) | Changing bounds, constraints and the objective of a solved model (manipulating-models.ipynb). | `doc/user-guide/manipulating-models.ipynb` | executed |
| [user_guide/migrating_from_pyomo](models/user_guide/migrating_from_pyomo.py) | Constraints whose form depends on the index (migrating-from-pyomo.ipynb). | `doc/user-guide/migrating-from-pyomo.ipynb` | derived |
| [user_guide/numerical_scaling](models/user_guide/numerical_scaling.py) | Scale factors for badly scaled LPs (numerical-scaling.ipynb). | `doc/user-guide/numerical-scaling.ipynb` | executed |
| [user_guide/piecewise_inequality_bounds](models/user_guide/piecewise_inequality_bounds.py) | A convex lower bound on fuel in three equivalent formulations (piecewise-inequality-bounds-tutorial.ipynb). | `doc/user-guide/piecewise-inequality-bounds-tutorial.ipynb` | executed |
| [user_guide/piecewise_linear_constraints/chp_plant](models/user_guide/piecewise_linear_constraints/chp_plant.py) | Power, fuel and heat of a CHP plant on one curve, section 6 (piecewise-linear-constraints-tutorial). | `doc/user-guide/piecewise-linear-constraints-tutorial.ipynb` | executed |
| [user_guide/piecewise_linear_constraints/disjunctive_segments](models/user_guide/piecewise_linear_constraints/disjunctive_segments.py) | Two pumps with a forbidden zone between their operating bands, section 3 (piecewise-linear-constraints-tutorial). | `doc/user-guide/piecewise-linear-constraints-tutorial.ipynb` | executed |
| [user_guide/piecewise_linear_constraints/generator_fleet](models/user_guide/piecewise_linear_constraints/generator_fleet.py) | Dispatch of two generators with their own fuel curves, section 7 (piecewise-linear-constraints-tutorial.ipynb). | `doc/user-guide/piecewise-linear-constraints-tutorial.ipynb` | executed |
| [user_guide/piecewise_linear_constraints/getting_started](models/user_guide/piecewise_linear_constraints/getting_started.py) | Fuel use on a convex heat-rate curve, sections 1 and 2 (piecewise-linear-constraints-tutorial.ipynb). | `doc/user-guide/piecewise-linear-constraints-tutorial.ipynb` | executed |
| [user_guide/piecewise_linear_constraints/inequality_bounds](models/user_guide/piecewise_linear_constraints/inequality_bounds.py) | Fuel bounded below by a convex curve as a pure LP, section 4 (piecewise-linear-constraints-tutorial.ipynb). | `doc/user-guide/piecewise-linear-constraints-tutorial.ipynb` | executed |
| [user_guide/piecewise_linear_constraints/slopes](models/user_guide/piecewise_linear_constraints/slopes.py) | A fuel curve given by its slopes instead of its values, section 8 (piecewise-linear-constraints-tutorial.ipynb). | `doc/user-guide/piecewise-linear-constraints-tutorial.ipynb` | executed |
| [user_guide/piecewise_linear_constraints/unit_commitment](models/user_guide/piecewise_linear_constraints/unit_commitment.py) | A piecewise-linear fuel curve switched by a commitment binary, section 5 (piecewise-linear-constraints-tutorial). | `doc/user-guide/piecewise-linear-constraints-tutorial.ipynb` | executed |
| [user_guide/solve_on_remote](models/user_guide/solve_on_remote.py) | The LP of the remote solving example (solve-on-remote.ipynb). | `doc/user-guide/solve-on-remote.ipynb` | executed |
| [user_guide/sos_constraints](models/user_guide/sos_constraints.py) | Facility choice with SOS1 and a piecewise-linear square with SOS2 (sos-constraints.md, examples 1 and 2). | `doc/user-guide/sos-constraints.md` | executed |
| [user_guide/sparse_models](models/user_guide/sparse_models.py) | Dispatch of six generators on a three-bus network (sparse-models.ipynb). | `doc/user-guide/sparse-models.ipynb` | executed |
| [user_guide/using_solvers](models/user_guide/using_solvers.py) | The introductory LP and a small SOS1 model (using-solvers.ipynb). | `doc/user-guide/using-solvers.ipynb` | executed |

## Not translated

These notebooks explain the linopy API and contain no complete model:

- `user-guide/coordinate-alignment.ipynb`, `creating-variables.ipynb`, `creating-expressions.ipynb`,
  `creating-constraints.ipynb`: xarray alignment and construction of single objects.
- `user-guide/testing-framework.ipynb`: assertions that compare linopy objects.
- `user-guide/solve-on-remote.ipynb`: the model is translated, the SSH connection is not (GAMSPy has GAMS Engine for this).
- `user-guide/building-models-from-specs.ipynb`: the models are translated; YAML parsing, error messages for missing data,
  typesetting, synthetic data and the netCDF round trip are linopy features.
- `user-guide/piecewise-inequality-bounds-tutorial.ipynb`, last part: shows which method linopy picks for other curves
  and solves nothing.
- `user-guide/piecewise-linear-constraints.md`, `sos-constraints.md` after example 2: reference pages with code fragments.
- `benchmarks/`: generated performance benchmarks, not tutorials.

## License

MIT, as the original. The copyright notice of the PyPSA developers is kept in [LICENSE](LICENSE).
The models were rewritten for GAMSPy; data and problem statements come from the linopy documentation.
