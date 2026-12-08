"""Canonical board-state representation."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum

from .bitboard import FULL_BOARD

WHITE_KINGSIDE = 1 << 0
WHITE_QUEENSIDE = 1 << 1
BLACK_KINGSIDE = 1 << 2
BLACK_QUEENSIDE = 1 << 3
ALL_CASTLING_RIGHTS = (
    WHITE_KINGSIDE | WHITE_QUEENSIDE | BLACK_KINGSIDE | BLACK_QUEENSIDE
)


class Color(IntEnum):
    WHITE = 0
    BLACK = 1

    @property
    def opposite(self) -> Color:
        return Color(self ^ 1)


class PieceType(IntEnum):
    PAWN = 0
    KNIGHT = 1
    BISHOP = 2
    ROOK = 3
    QUEEN = 4
    KING = 5


PIECE_TYPE_COUNT = 6
PIECE_BOARD_COUNT = 12


def piece_index(color: Color, piece_type: PieceType) -> int:
    return int(color) * PIECE_TYPE_COUNT + int(piece_type)


@dataclass(frozen=True, slots=True)
class Position:
    """A position's canonical state, independent of search caches."""

    pieces: tuple[int, ...] = (0,) * PIECE_BOARD_COUNT
    side_to_move: Color = Color.WHITE
    castling_rights: int = 0
    en_passant: int | None = None
    halfmove_clock: int = 0
    fullmove_number: int = 1

    def __post_init__(self) -> None:
        object.__setattr__(self, "side_to_move", Color(self.side_to_move))
        if len(self.pieces) != PIECE_BOARD_COUNT:
            raise ValueError(f"expected 12 piece bitboards, got {len(self.pieces)}")
        occupied = 0
        for board in self.pieces:
            if board < 0 or board & ~FULL_BOARD:
                raise ValueError(f"bitboard outside 64 bits: {board}")
            if occupied & board:
                raise ValueError("piece bitboards must be disjoint")
            occupied |= board
        if self.en_passant is not None and not 0 <= self.en_passant < 64:
            raise ValueError(f"invalid en-passant square: {self.en_passant}")
        if self.castling_rights & ~ALL_CASTLING_RIGHTS:
            raise ValueError(f"invalid castling rights: {self.castling_rights}")
        if self.halfmove_clock < 0 or self.fullmove_number < 1:
            raise ValueError("invalid move counters")

    @classmethod
    def from_fen(cls, fen: str) -> Position:
        """Build a position from a six-field FEN string."""
        from .fen import parse_fen

        return parse_fen(fen)

    def fen(self) -> str:
        """Return the canonical six-field FEN representation."""
        from .fen import to_fen

        return to_fen(self)

    def board(self, color: Color, piece_type: PieceType) -> int:
        return self.pieces[piece_index(color, piece_type)]

    def piece_at(self, square: int) -> tuple[Color, PieceType] | None:
        """Return the piece on ``square``, or ``None`` when it is empty."""
        square_mask = 1 << square
        for color in Color:
            for piece_type in PieceType:
                if self.board(color, piece_type) & square_mask:
                    return color, piece_type
        return None

    def color_occupancy(self, color: Color) -> int:
        start = int(color) * PIECE_TYPE_COUNT
        return sum(self.pieces[start : start + PIECE_TYPE_COUNT])

    @property
    def occupied(self) -> int:
        return sum(self.pieces)

    @property
    def pawns(self) -> int:
        return self.board(Color.WHITE, PieceType.PAWN) | self.board(
            Color.BLACK, PieceType.PAWN
        )

    @property
    def empty(self) -> int:
        return FULL_BOARD ^ self.occupied
