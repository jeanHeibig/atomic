# Atomic move application

`apply_move(position, move)` is a deterministic transition for structurally
valid pseudo-legal moves. It handles:

- quiet moves and double-pawn en-passant targets;
- ordinary atomic captures;
- capture promotions (the promoted capturer immediately explodes);
- en-passant, where the captured pawn is removed and the explosion is centred
  on the capturing pawn's destination;
- castling;
- castling rights, move clocks, and side to move.

The function intentionally does **not** decide atomic legality. It can return a
position in which the moving king was exploded. Keeping transition mechanics
separate from legality makes explosions directly testable and permits the next
layer to reject self-explosions and unresolved atomic checks in one place.
