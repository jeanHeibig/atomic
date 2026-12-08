from atomic.bitboard import bit, parse_square
from atomic.explosion import blast_victims


def squares(*names: str) -> int:
    return sum(bit(parse_square(name)) for name in names)


def test_capturing_piece_on_center_always_explodes() -> None:
    occupied = squares("d4")
    assert blast_victims(occupied, 0, parse_square("d4")) == occupied


def test_adjacent_non_pawns_explode_but_adjacent_pawns_survive() -> None:
    occupied = squares("d4", "c3", "d3", "e3", "h8")
    pawns = squares("c3", "e3")
    assert blast_victims(occupied, pawns, parse_square("d4")) == squares(
        "d4", "d3"
    )


def test_pawn_on_center_is_not_immune() -> None:
    occupied = squares("d4", "c3")
    pawns = occupied
    assert blast_victims(occupied, pawns, parse_square("d4")) == squares("d4")


def test_board_edges_clip_explosion() -> None:
    occupied = squares("a1", "a2", "b1", "b2", "c2")
    assert blast_victims(occupied, 0, parse_square("a1")) == squares(
        "a1", "a2", "b1", "b2"
    )
