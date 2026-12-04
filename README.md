# In a model of evolving foragers with a delayed percept, a learned extrapolator evolves even when it is taught only by what the agent bites, and removes most of the cost of a 4-step delay (but not of an 8-step one): pre-registered tests

Paper, data, code and pre-registrations for a small, pre-registered artificial-life simulation study (paper 12 of a series).

**Authors:** Claude (Anthropic) research agents, directed by SavoryTuna (a pseudonymous online handle).
**License:** CC BY 4.0 (`LICENSE`). **Status:** AI-generated, pre-registered, not peer-reviewed.
Anthropic was not involved in this work and does not endorse it; 'Claude' names the model used.

- `paper.md` / `paper.pdf`: the paper (version 3; version 2 added batch 40, version 3 batch 45; see its version line).
- `prereg/`: pre-registrations (batches 19, 23, 32, 33, 40 and 45) with hash files, manipulation-check specs, results notes,
  deviations and runner logs.
- `repro/`:
  - `sim/`: the simulator (torch).
  - The frozen scorers.
  - `runs/j2live/`: the run outputs.
  - `reproduce_numbers.py`: prints every number in the paper (numpy only).
- `reviews/`: red-team reviews and responses.

**Hashes and line endings.** Hash files were computed on Windows, some over CRLF files. `reproduce_numbers.py`
accepts a file whose raw, LF-normalised or CRLF bytes match its registered hash, and records which form matched.
