"""Atomic chess engine prototype."""

from .bitboard import bit, parse_square, square_name
from .explosion import blast_victims
from .position import Color, PieceType, Position

__all__ = [
    "Color",
    "PieceType",
    "Position",
    "bit",
    "blast_victims",
    "parse_square",
    "square_name",
]
