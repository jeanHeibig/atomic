"""Bitboard primitives and precomputed non-sliding attack geometry."""

from __future__ import annotations

from collections.abc import Iterator

BOARD_SIZE = 8
SQUARE_COUNT = 64
FULL_BOARD = (1 << SQUARE_COUNT) - 1

FILE_A = sum(1 << (8 * rank) for rank in range(8))
FILE_H = FILE_A << 7
RANK_1 = (1 << 8) - 1
RANK_8 = RANK_1 << 56


def bit(square: int) -> int:
    """Return the one-bit mask for ``square``."""
    if not 0 <= square < SQUARE_COUNT:
        raise ValueError(f"square out of range: {square}")
    return 1 << square


def file_of(square: int) -> int:
    if not 0 <= square < SQUARE_COUNT:
        raise ValueError(f"square out of range: {square}")
    return square & 7


def rank_of(square: int) -> int:
    if not 0 <= square < SQUARE_COUNT:
        raise ValueError(f"square out of range: {square}")
    return square >> 3


def make_square(file_index: int, rank_index: int) -> int:
    if not (0 <= file_index < 8 and 0 <= rank_index < 8):
        raise ValueError(f"invalid coordinates: {(file_index, rank_index)}")
    return rank_index * 8 + file_index


def parse_square(name: str) -> int:
    if len(name) != 2 or name[0] not in "abcdefgh" or name[1] not in "12345678":
        raise ValueError(f"invalid square: {name!r}")
    return make_square(ord(name[0]) - ord("a"), ord(name[1]) - ord("1"))


def square_name(square: int) -> str:
    return f"{chr(ord('a') + file_of(square))}{rank_of(square) + 1}"


def iter_bits(board: int) -> Iterator[int]:
    """Yield occupied square indices from least to most significant bit."""
    board &= FULL_BOARD
    while board:
        least = board & -board
        yield least.bit_length() - 1
        board ^= least


def _leaper_mask(square: int, deltas: tuple[tuple[int, int], ...]) -> int:
    origin_file = file_of(square)
    origin_rank = rank_of(square)
    result = 0
    for file_delta, rank_delta in deltas:
        target_file = origin_file + file_delta
        target_rank = origin_rank + rank_delta
        if 0 <= target_file < 8 and 0 <= target_rank < 8:
            result |= bit(make_square(target_file, target_rank))
    return result


_KING_DELTAS = tuple(
    (df, dr)
    for df in (-1, 0, 1)
    for dr in (-1, 0, 1)
    if (df, dr) != (0, 0)
)
_KNIGHT_DELTAS = (
    (-2, -1),
    (-2, 1),
    (-1, -2),
    (-1, 2),
    (1, -2),
    (1, 2),
    (2, -1),
    (2, 1),
)

KING_ATTACKS = tuple(_leaper_mask(square, _KING_DELTAS) for square in range(64))
KNIGHT_ATTACKS = tuple(
    _leaper_mask(square, _KNIGHT_DELTAS) for square in range(64)
)
BLAST_MASKS = tuple(KING_ATTACKS[square] | bit(square) for square in range(64))

# White pawns move towards increasing ranks; black pawns towards decreasing ranks.
PAWN_ATTACKS = (
    tuple(_leaper_mask(square, ((-1, 1), (1, 1))) for square in range(64)),
    tuple(_leaper_mask(square, ((-1, -1), (1, -1))) for square in range(64)),
)
