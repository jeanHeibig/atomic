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
moves, and FEN I/O. It does not yet claim to generate every legal atomic-chess
move.

See [`docs/bitboards.md`](docs/bitboards.md) and
[`docs/specification.md`](docs/specification.md) for the conventions and rule
invariants.
