# Atomic

An experimental atomic-chess engine and proof solver.

The first implementation is written in Python to make the rules, proof model,
and search heuristics easy to inspect. Once those interfaces are stable, the
performance-critical engine will be ported to Rust.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
```

The current milestone implements bitboard and explosion primitives, compact
moves, FEN I/O, and pseudo-legal move generation. Atomic king safety and fully
legal move generation remain separate forthcoming layers. Pseudo-legal moves
can already be applied with complete atomic explosion semantics.

See [`docs/bitboards.md`](docs/bitboards.md) and
[`docs/specification.md`](docs/specification.md) for the conventions and rule
invariants.
