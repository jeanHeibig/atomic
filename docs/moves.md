# Move encoding

Moves use a stable 16-bit representation shared by search, transposition
tables, proof certificates, SQLite storage, and the future Rust engine.

| Bits | Meaning |
|---:|---|
| 0--5 | origin square |
| 6--11 | destination square |
| 12--13 | promotion piece (`N`, `B`, `R`, `Q`) |
| 14--15 | normal, promotion, en-passant, or castling |

Capture status is deliberately not encoded. It is inferred from the position.
An atomic capture therefore uses the same move value as an ordinary capture;
the explosion belongs to move application, not move identity.

UCI coordinate notation does not by itself distinguish an ordinary move from
en-passant or castling. Parsing a move outside a position may therefore require
an explicit move kind. Once legal move generation exists, position-aware UCI
parsing will resolve this by matching the text against the legal move list.
