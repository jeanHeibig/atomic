"""Pseudo-legal move generation.

This module handles board geometry and occupancy only. Atomic king safety,
self-explosion, and check evasion belong to the legal-move filtering layer.
"""

from __future__ import annotations

from collections.abc import Iterator

from .attacks import bishop_attacks, queen_attacks, rook_attacks
from .bitboard import (
    KING_ATTACKS,
    KNIGHT_ATTACKS,
    PAWN_ATTACKS,
    bit,
    iter_bits,
    parse_square,
)
from .move import Move, MoveKind
from .position import (
    BLACK_KINGSIDE,
    BLACK_QUEENSIDE,
    WHITE_KINGSIDE,
    WHITE_QUEENSIDE,
    Color,
    PieceType,
    Position,
)

_PROMOTION_PIECES = (
    PieceType.KNIGHT,
    PieceType.BISHOP,
    PieceType.ROOK,
    PieceType.QUEEN,
)


def _moves_from_mask(from_square: int, targets: int) -> Iterator[Move]:
    for to_square in iter_bits(targets):
        yield Move.create(from_square, to_square)


def _pawn_moves(position: Position, color: Color) -> Iterator[Move]:
    pawns = position.board(color, PieceType.PAWN)
    opponent = position.color_occupancy(color.opposite)
    occupied = position.occupied
    forward = 8 if color is Color.WHITE else -8
    start_rank = 1 if color is Color.WHITE else 6
    promotion_rank = 7 if color is Color.WHITE else 0

    for from_square in iter_bits(pawns):
        one_step = from_square + forward
        if 0 <= one_step < 64 and not occupied & bit(one_step):
            if one_step // 8 == promotion_rank:
                for promotion in _PROMOTION_PIECES:
                    yield Move.create(
                        from_square,
                        one_step,
                        kind=MoveKind.PROMOTION,
                        promotion=promotion,
                    )
            else:
                yield Move.create(from_square, one_step)
                if from_square // 8 == start_rank:
                    two_step = from_square + 2 * forward
                    if not occupied & bit(two_step):
                        yield Move.create(from_square, two_step)

        capture_targets = PAWN_ATTACKS[int(color)][from_square] & opponent
        for to_square in iter_bits(capture_targets):
            if to_square // 8 == promotion_rank:
                for promotion in _PROMOTION_PIECES:
                    yield Move.create(
                        from_square,
                        to_square,
                        kind=MoveKind.PROMOTION,
                        promotion=promotion,
                    )
            else:
                yield Move.create(from_square, to_square)

        if (
            position.en_passant is not None
            and PAWN_ATTACKS[int(color)][from_square] & bit(position.en_passant)
        ):
            yield Move.create(
                from_square,
                position.en_passant,
                kind=MoveKind.EN_PASSANT,
            )


def _castling_moves(position: Position, color: Color) -> Iterator[Move]:
    """Generate occupancy-valid castling candidates.

    Attacked transit squares are deliberately not checked here.
    """
    occupied = position.occupied
    if color is Color.WHITE:
        king_square = parse_square("e1")
        if not position.board(color, PieceType.KING) & bit(king_square):
            return
        if (
            position.castling_rights & WHITE_KINGSIDE
            and position.board(color, PieceType.ROOK) & bit(parse_square("h1"))
            and not occupied & (bit(parse_square("f1")) | bit(parse_square("g1")))
        ):
            yield Move.create(
                king_square, parse_square("g1"), kind=MoveKind.CASTLING
            )
        if (
            position.castling_rights & WHITE_QUEENSIDE
            and position.board(color, PieceType.ROOK) & bit(parse_square("a1"))
            and not occupied
            & (
                bit(parse_square("b1"))
                | bit(parse_square("c1"))
                | bit(parse_square("d1"))
            )
        ):
            yield Move.create(
                king_square, parse_square("c1"), kind=MoveKind.CASTLING
            )
    else:
        king_square = parse_square("e8")
        if not position.board(color, PieceType.KING) & bit(king_square):
            return
        if (
            position.castling_rights & BLACK_KINGSIDE
            and position.board(color, PieceType.ROOK) & bit(parse_square("h8"))
            and not occupied & (bit(parse_square("f8")) | bit(parse_square("g8")))
        ):
            yield Move.create(
                king_square, parse_square("g8"), kind=MoveKind.CASTLING
            )
        if (
            position.castling_rights & BLACK_QUEENSIDE
            and position.board(color, PieceType.ROOK) & bit(parse_square("a8"))
            and not occupied
            & (
                bit(parse_square("b8"))
                | bit(parse_square("c8"))
                | bit(parse_square("d8"))
            )
        ):
            yield Move.create(
                king_square, parse_square("c8"), kind=MoveKind.CASTLING
            )


def generate_pseudo_legal(position: Position) -> Iterator[Move]:
    """Yield every occupancy-valid move for the side to move."""
    color = position.side_to_move
    own = position.color_occupancy(color)
    occupied = position.occupied

    yield from _pawn_moves(position, color)

    for from_square in iter_bits(position.board(color, PieceType.KNIGHT)):
        yield from _moves_from_mask(from_square, KNIGHT_ATTACKS[from_square] & ~own)

    for from_square in iter_bits(position.board(color, PieceType.BISHOP)):
        yield from _moves_from_mask(
            from_square, bishop_attacks(from_square, occupied) & ~own
        )

    for from_square in iter_bits(position.board(color, PieceType.ROOK)):
        yield from _moves_from_mask(
            from_square, rook_attacks(from_square, occupied) & ~own
        )

    for from_square in iter_bits(position.board(color, PieceType.QUEEN)):
        yield from _moves_from_mask(
            from_square, queen_attacks(from_square, occupied) & ~own
        )

    for from_square in iter_bits(position.board(color, PieceType.KING)):
        yield from _moves_from_mask(from_square, KING_ATTACKS[from_square] & ~own)

    yield from _castling_moves(position, color)
