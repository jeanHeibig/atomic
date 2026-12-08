import pytest

from atomic.bitboard import parse_square
from atomic.move import Move, MoveKind
from atomic.position import PieceType


@pytest.mark.parametrize("uci", ["e2e4", "g1f3", "e1g1", "a7a8q", "h2h1n"])
def test_uci_round_trip(uci: str) -> None:
    assert Move.from_uci(uci).uci() == uci


def test_move_fields_round_trip_through_packed_value() -> None:
    move = Move.create(
        parse_square("a7"),
        parse_square("a8"),
        kind=MoveKind.PROMOTION,
        promotion=PieceType.QUEEN,
    )
    restored = Move(int(move))
    assert restored.from_square == parse_square("a7")
    assert restored.to_square == parse_square("a8")
    assert restored.kind is MoveKind.PROMOTION
    assert restored.promotion is PieceType.QUEEN
    assert 0 <= int(restored) <= 0xFFFF


def test_special_move_kinds_are_encoded() -> None:
    castle = Move.from_uci("e1g1", kind=MoveKind.CASTLING)
    en_passant = Move.from_uci("e5d6", kind=MoveKind.EN_PASSANT)
    assert castle.kind is MoveKind.CASTLING
    assert en_passant.kind is MoveKind.EN_PASSANT
    assert castle != Move.from_uci("e1g1")


@pytest.mark.parametrize("uci", ["e2e9", "e2e4x", "e7e8k", "abc", "e2e4qq"])
def test_invalid_uci_is_rejected(uci: str) -> None:
    with pytest.raises(ValueError):
        Move.from_uci(uci)


def test_promotion_metadata_is_consistent() -> None:
    with pytest.raises(ValueError, match="requires"):
        Move.from_uci("a7a8", kind=MoveKind.PROMOTION)
    with pytest.raises(ValueError, match="non-promotion"):
        Move.create(0, 1, promotion=PieceType.QUEEN)
