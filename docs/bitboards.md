# Bitboard conventions

The engine uses unsigned 64-bit bitboards. Python integers are masked with
`FULL_BOARD` at public boundaries so that the prototype has the same semantics
as the future Rust implementation.

Squares use the little-endian rank-file convention:

```text
56 57 58 59 60 61 62 63    a8 ... h8
48 49 50 51 52 53 54 55
             ...
 8  9 10 11 12 13 14 15
 0  1  2  3  4  5  6  7    a1 ... h1
```

Equivalently,

```text
a1 = 0, b1 = 1, ..., h1 = 7, a2 = 8, ..., h8 = 63.
```

A position owns twelve disjoint piece bitboards, indexed by colour and piece
type. Colour occupancy, total occupancy, and empty squares are derived values.

The following geometry is precomputed for every square:

- king attacks;
- knight attacks;
- pawn attacks for each colour;
- atomic blast masks (the centre and its king-neighbourhood).

Sliding attacks will initially use transparent ray traversal. The Python
prototype may later compare several techniques; the Rust port can use magic
bitboards or PEXT without changing the position interface.

## Atomic masks around a king

`BLAST_MASKS[king_square]` is the geometric 3x3 zone in which an explosion
would destroy the king. This mask alone does not mean that every square is an
immediate threat: legality, occupancy, pawn immunity, and whether a capture is
available still have to be checked.

We therefore do not store a mutable "king danger bitboard" in `Position`.
Danger information is derived from the canonical bitboards and may be cached
inside search nodes.
