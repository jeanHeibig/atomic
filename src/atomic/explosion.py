"""Atomic-capture explosion primitives."""

from __future__ import annotations

from .bitboard import BLAST_MASKS, bit


def blast_victims(occupied: int, pawns: int, center: int) -> int:
    """Return pieces destroyed by an explosion on ``center``.

    ``occupied`` and ``pawns`` describe the board at the instant of explosion:
    the captured piece has been removed and the capturing piece occupies the
    centre. Pawns adjacent to the centre are immune; a pawn on the centre is
    not. The result is a subset of ``occupied``.
    """
    center_mask = bit(center)
    adjacent = BLAST_MASKS[center] ^ center_mask
    vulnerable = center_mask | (adjacent & ~pawns)
    return occupied & vulnerable
