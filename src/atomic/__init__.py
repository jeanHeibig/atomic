"""Atomic chess engine prototype."""

from .apply import apply_move
from .attacks import bishop_attacks, queen_attacks, rook_attacks
from .bitboard import bit, parse_square, square_name
from .explosion import blast_victims
from .fen import START_FEN, parse_fen, to_fen
from .move import Move, MoveKind
from .movegen import generate_pseudo_legal
from .position import Color, PieceType, Position

__all__ = [
    "START_FEN",
    "Color",
    "Move",
    "MoveKind",
    "PieceType",
    "Position",
    "apply_move",
    "bishop_attacks",
    "bit",
    "blast_victims",
    "generate_pseudo_legal",
    "parse_fen",
    "parse_square",
    "queen_attacks",
    "rook_attacks",
    "square_name",
    "to_fen",
]
