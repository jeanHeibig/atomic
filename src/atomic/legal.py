"""Atomic check and legal moves for orthodox starting geometry."""

from collections.abc import Iterator

from .apply import apply_move
from .attacks import bishop_attacks, rook_attacks
from .bitboard import KING_ATTACKS, KNIGHT_ATTACKS, PAWN_ATTACKS, bit
from .move import Move, MoveKind
from .movegen import generate_pseudo_legal
from .position import Color, PieceType, Position


def in_check(position: Position, color: Color) -> bool:
    king = position.board(color, PieceType.KING)
    if not king:
        return False
    square = king.bit_length() - 1
    enemy = color.opposite
    if KING_ATTACKS[square] & position.board(enemy, PieceType.KING):
        return False
    queens = position.board(enemy, PieceType.QUEEN)
    return bool(
        PAWN_ATTACKS[color][square] & position.board(enemy, PieceType.PAWN)
        or KNIGHT_ATTACKS[square] & position.board(enemy, PieceType.KNIGHT)
        or rook_attacks(square, position.occupied)
        & (queens | position.board(enemy, PieceType.ROOK))
        or bishop_attacks(square, position.occupied)
        & (queens | position.board(enemy, PieceType.BISHOP))
    )


def generate_legal(position: Position) -> Iterator[Move]:
    color = position.side_to_move
    if any(not position.board(side, PieceType.KING) for side in Color):
        return
    for move in generate_pseudo_legal(position):
        if move.kind is MoveKind.EN_PASSANT:
            target = move.to_square
            victim = target + (-8 if color is Color.WHITE else 8)
            if position.occupied & bit(target) or position.piece_at(victim) != (
                color.opposite,
                PieceType.PAWN,
            ):
                continue
        if move.kind is MoveKind.CASTLING:
            transit = Move.create(
                move.from_square, (move.from_square + move.to_square) // 2
            )
            if in_check(position, color) or in_check(
                apply_move(position, transit), color
            ):
                continue
        child = apply_move(position, move)
        if child.board(color, PieceType.KING) and (
            not child.board(color.opposite, PieceType.KING)
            or not in_check(child, color)
        ):
            yield move
