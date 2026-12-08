from atomic.attacks import bishop_attacks, queen_attacks, rook_attacks
from atomic.bitboard import bit, iter_bits, parse_square


def names(board: int) -> set[str]:
    files = "abcdefgh"
    return {f"{files[square % 8]}{square // 8 + 1}" for square in iter_bits(board)}


def test_rook_attacks_stop_at_first_blocker() -> None:
    occupied = bit(parse_square("d6")) | bit(parse_square("b4"))
    assert names(rook_attacks(parse_square("d4"), occupied)) == {
        "d1",
        "d2",
        "d3",
        "b4",
        "c4",
        "e4",
        "f4",
        "g4",
        "h4",
        "d5",
        "d6",
    }


def test_bishop_attacks_do_not_wrap_edges() -> None:
    assert names(bishop_attacks(parse_square("a1"), 0)) == {
        "b2",
        "c3",
        "d4",
        "e5",
        "f6",
        "g7",
        "h8",
    }


def test_queen_is_union_of_rook_and_bishop() -> None:
    square = parse_square("e5")
    occupied = bit(parse_square("e7")) | bit(parse_square("g7"))
    assert queen_attacks(square, occupied) == (
        rook_attacks(square, occupied) | bishop_attacks(square, occupied)
    )
