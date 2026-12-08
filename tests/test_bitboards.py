import pytest

from atomic.bitboard import (
    BLAST_MASKS,
    KING_ATTACKS,
    KNIGHT_ATTACKS,
    PAWN_ATTACKS,
    bit,
    iter_bits,
    parse_square,
    square_name,
)


@pytest.mark.parametrize("name", ["a1", "h1", "a8", "h8", "d4", "e5"])
def test_square_round_trip(name: str) -> None:
    assert square_name(parse_square(name)) == name


def test_standard_square_indices() -> None:
    assert parse_square("a1") == 0
    assert parse_square("h1") == 7
    assert parse_square("a8") == 56
    assert parse_square("h8") == 63


def test_corner_and_central_masks() -> None:
    assert KING_ATTACKS[parse_square("a1")].bit_count() == 3
    assert KING_ATTACKS[parse_square("d4")].bit_count() == 8
    assert BLAST_MASKS[parse_square("a1")].bit_count() == 4
    assert BLAST_MASKS[parse_square("d4")].bit_count() == 9
    assert KNIGHT_ATTACKS[parse_square("a1")].bit_count() == 2
    assert KNIGHT_ATTACKS[parse_square("d4")].bit_count() == 8


def test_pawn_attack_direction_and_edges() -> None:
    d4 = parse_square("d4")
    assert set(iter_bits(PAWN_ATTACKS[0][d4])) == {
        parse_square("c5"),
        parse_square("e5"),
    }
    assert set(iter_bits(PAWN_ATTACKS[1][d4])) == {
        parse_square("c3"),
        parse_square("e3"),
    }
    assert PAWN_ATTACKS[0][parse_square("a8")] == 0
    assert PAWN_ATTACKS[1][parse_square("h1")] == 0


def test_iter_bits_is_lsb_first() -> None:
    board = bit(63) | bit(0) | bit(17)
    assert list(iter_bits(board)) == [0, 17, 63]
