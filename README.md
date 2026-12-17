# Futoshiki Blitz Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Yalo-z/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Yalo-z/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

`main.py` (Python 3.13, standard library only) solves a batch of
Futoshiki puzzles from `/input/<id>.in` into `/output/<id>.out`.
Each cell carries a candidate bitmask; a propagation queue carries
inequality bounds through empty cells (a cell that must exceed
another loses every value at or below that cell's smallest
candidate, and symmetrically for below), settled cells clear their
value from row and column peers, and a bit-parallel hidden-singles
scan narrows any value that fits in only one cell of a row or
column. Branching picks the fewest-candidate cell (MRV, inequality
degree breaks ties) and copies the flat candidate list per branch.

MIT licensed; see `LICENSE`.
