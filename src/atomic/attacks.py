"""Occupancy-dependent sliding attacks."""

from __future__ import annotations

from .bitboard import bit, file_of, make_square, rank_of

_ORTHOGONAL_DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))
_DIAGONAL_DIRECTIONS = ((1, 1), (1, -1), (-1, 1), (-1, -1))


def _sliding_attacks(
    square: int, occupied: int, directions: tuple[tuple[int, int], ...]
) -> int:
    attacks = 0
    origin_file = file_of(square)
    origin_rank = rank_of(square)
    for file_step, rank_step in directions:
        target_file = origin_file + file_step
        target_rank = origin_rank + rank_step
        while 0 <= target_file < 8 and 0 <= target_rank < 8:
            target = make_square(target_file, target_rank)
            target_mask = bit(target)
            attacks |= target_mask
            if occupied & target_mask:
                break
            target_file += file_step
            target_rank += rank_step
    return attacks


def rook_attacks(square: int, occupied: int) -> int:
    return _sliding_attacks(square, occupied, _ORTHOGONAL_DIRECTIONS)


def bishop_attacks(square: int, occupied: int) -> int:
    return _sliding_attacks(square, occupied, _DIAGONAL_DIRECTIONS)


def queen_attacks(square: int, occupied: int) -> int:
    return rook_attacks(square, occupied) | bishop_attacks(square, occupied)
