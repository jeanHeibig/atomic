import pytest

from atomic.bitboard import bit, parse_square
from atomic.position import Color, PieceType, Position, piece_index


def test_position_occupancies_are_derived() -> None:
    pieces = [0] * 12
    pieces[piece_index(Color.WHITE, PieceType.KING)] = bit(parse_square("e1"))
    pieces[piece_index(Color.BLACK, PieceType.KING)] = bit(parse_square("e8"))
    pieces[piece_index(Color.WHITE, PieceType.PAWN)] = bit(parse_square("a2"))
    position = Position(tuple(pieces))

    assert position.occupied.bit_count() == 3
    assert position.color_occupancy(Color.WHITE).bit_count() == 2
    assert position.color_occupancy(Color.BLACK).bit_count() == 1
    assert position.pawns == bit(parse_square("a2"))


def test_position_rejects_overlapping_pieces() -> None:
    pieces = [0] * 12
    pieces[0] = bit(0)
    pieces[1] = bit(0)
    with pytest.raises(ValueError, match="disjoint"):
        Position(tuple(pieces))


def test_position_normalises_color_enum() -> None:
    position = Position(side_to_move=1)
    assert position.side_to_move is Color.BLACK
