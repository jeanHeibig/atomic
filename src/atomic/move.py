"""Compact, position-independent move representation."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum

from .bitboard import parse_square, square_name
from .position import PieceType


class MoveKind(IntEnum):
    NORMAL = 0
    PROMOTION = 1
    EN_PASSANT = 2
    CASTLING = 3


_PROMOTION_TYPES = (
    PieceType.KNIGHT,
    PieceType.BISHOP,
    PieceType.ROOK,
    PieceType.QUEEN,
)
_PROMOTION_TO_CODE = {piece_type: code for code, piece_type in enumerate(_PROMOTION_TYPES)}
_PROMOTION_TO_CHAR = {
    PieceType.KNIGHT: "n",
    PieceType.BISHOP: "b",
    PieceType.ROOK: "r",
    PieceType.QUEEN: "q",
}
_CHAR_TO_PROMOTION = {char: piece_type for piece_type, char in _PROMOTION_TO_CHAR.items()}

FROM_SHIFT = 0
TO_SHIFT = 6
PROMOTION_SHIFT = 12
KIND_SHIFT = 14
SQUARE_MASK = 0x3F
TWO_BIT_MASK = 0x03
MOVE_MASK = 0xFFFF


@dataclass(frozen=True, slots=True)
class Move:
    """A move packed into 16 bits.

    Layout, from least to most significant bits:

    - 0..5: origin square;
    - 6..11: destination square;
    - 12..13: promotion piece code;
    - 14..15: move kind.

    Captures, including atomic captures, are inferred from the position rather
    than encoded in the move.
    """

    value: int

    def __post_init__(self) -> None:
        if self.value < 0 or self.value & ~MOVE_MASK:
            raise ValueError(f"move does not fit in 16 bits: {self.value}")

    @classmethod
    def create(
        cls,
        from_square: int,
        to_square: int,
        *,
        kind: MoveKind = MoveKind.NORMAL,
        promotion: PieceType | None = None,
    ) -> "Move":
        if not 0 <= from_square < 64 or not 0 <= to_square < 64:
            raise ValueError("move squares must be in [0, 63]")
        kind = MoveKind(kind)
        if kind is MoveKind.PROMOTION:
            if promotion not in _PROMOTION_TO_CODE:
                raise ValueError("promotion must be knight, bishop, rook, or queen")
            promotion_code = _PROMOTION_TO_CODE[promotion]
        else:
            if promotion is not None:
                raise ValueError("promotion piece supplied for a non-promotion move")
            promotion_code = 0
        value = (
            (from_square << FROM_SHIFT)
            | (to_square << TO_SHIFT)
            | (promotion_code << PROMOTION_SHIFT)
            | (int(kind) << KIND_SHIFT)
        )
        return cls(value)

    @classmethod
    def from_uci(
        cls, text: str, *, kind: MoveKind | None = None
    ) -> "Move":
        """Parse UCI coordinate notation.

        UCI text alone identifies promotions, but not en-passant or castling;
        callers may supply their known ``kind`` for those moves.
        """
        if len(text) not in (4, 5):
            raise ValueError(f"invalid UCI move: {text!r}")
        from_square = parse_square(text[:2])
        to_square = parse_square(text[2:4])
        if len(text) == 5:
            try:
                promotion = _CHAR_TO_PROMOTION[text[4].lower()]
            except KeyError as exc:
                raise ValueError(f"invalid promotion piece: {text[4]!r}") from exc
            if kind not in (None, MoveKind.PROMOTION):
                raise ValueError("promotion notation conflicts with move kind")
            return cls.create(
                from_square,
                to_square,
                kind=MoveKind.PROMOTION,
                promotion=promotion,
            )
        if kind is MoveKind.PROMOTION:
            raise ValueError("promotion move requires a promotion piece")
        return cls.create(from_square, to_square, kind=kind or MoveKind.NORMAL)

    @property
    def from_square(self) -> int:
        return (self.value >> FROM_SHIFT) & SQUARE_MASK

    @property
    def to_square(self) -> int:
        return (self.value >> TO_SHIFT) & SQUARE_MASK

    @property
    def kind(self) -> MoveKind:
        return MoveKind((self.value >> KIND_SHIFT) & TWO_BIT_MASK)

    @property
    def promotion(self) -> PieceType | None:
        if self.kind is not MoveKind.PROMOTION:
            return None
        return _PROMOTION_TYPES[(self.value >> PROMOTION_SHIFT) & TWO_BIT_MASK]

    def uci(self) -> str:
        result = square_name(self.from_square) + square_name(self.to_square)
        if self.promotion is not None:
            result += _PROMOTION_TO_CHAR[self.promotion]
        return result

    def __int__(self) -> int:
        return self.value

    def __str__(self) -> str:
        return self.uci()
