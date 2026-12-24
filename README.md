# Star Battle Blitz

[![make.fun](https://make.fun/badge/u-anhtan7d123-star-battle-blitz-fastest-exact-solver-d68e3e45.svg)](https://make.fun/bounty/u-anhtan7d123-star-battle-blitz-fastest-exact-solver-d68e3e45)
[![Rank](https://make.fun/badge/u-anhtan7d123-star-battle-blitz-fastest-exact-solver-d68e3e45/Tisitan/star-battle-blitz-solver/rank.svg)](https://make.fun/bounty/u-anhtan7d123-star-battle-blitz-fastest-exact-solver-d68e3e45)
[![Reward](https://make.fun/badge/u-anhtan7d123-star-battle-blitz-fastest-exact-solver-d68e3e45/Tisitan/star-battle-blitz-solver/reward.svg)](https://make.fun/bounty/u-anhtan7d123-star-battle-blitz-fastest-exact-solver-d68e3e45)

An exact, deterministic Star Battle solver for Python 3.13 for [make.fun](https://make.fun/bounty/u-anhtan7d123-star-battle-blitz-fastest-exact-solver-d68e3e45). It uses only the
standard library and follows the make.fun single-file batch contract.

Run `python3.13 -P -s main.py`. The program reads the sole `<id>.in` in
`/input` and writes `/output/<id>.out`. For local runs, set
`MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` to existing directories.

The input starts with the puzzle count. Each puzzle gives `N S` followed by
N rows of N region IDs. The output contains N rows per solution, with `*`
for stars and `.` for empty cells, in input order without separators.

## Search

Each bit in an integer represents a cell. The solver tracks available cells,
placed stars, and the remaining quota in each row, column, and region.
It picks a constrained unit and enumerates every non-touching way to fill
its quota. It caches these patterns by available cells and quota within
the puzzle. Each placement clears neighboring cells and completed units.

Every solution must use one of the enumerated patterns. The search rejects
quota violations and backtracks without a guess limit. Ordering heuristics
only affect which branch it tries first.

With one star per unit, each placement completes three units immediately.
For `N = 4S`, the competition specifies only two possible placements before
region constraints. The solver constructs one and uses its reflection if
the region counts fail. The input contract guarantees a unique solution.
