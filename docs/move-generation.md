# Move-generation layers

Move generation is split into two independently testable layers.

1. **Pseudo-legal generation** handles piece geometry, occupancy, pawn movement,
   promotions, en-passant candidates, and occupancy-valid castling.
2. **Atomic legality** will reject moves that explode the moving king, leave an
   atomic check unresolved, or violate the atomic rules for kings and castling.

This split is intentional. A discrepancy against Fairy-Stockfish can first be
classified as a geometric omission/addition or as an atomic-legality error.

Sliding attacks currently use direct ray traversal. It is transparent and
sufficient for the Python specification prototype. Magic bitboards or PEXT can
replace it in Rust without changing the public interface.
