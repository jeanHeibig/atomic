"""Absolute results under an explicit solver draw policy."""

from dataclasses import dataclass
from enum import StrEnum

from .legal import generate_legal, in_check
from .move import MoveKind
from .position import Color, PieceType, Position


class Result(StrEnum):
    WHITE_WIN = "WHITE_WIN"
    BLACK_WIN = "BLACK_WIN"
    DRAW = "DRAW"
    ONGOING = "ONGOING"


@dataclass(frozen=True)
class DrawPolicy:
    fifty_moves: bool = False
    threefold: bool = False


def repetition_key(p):
    ep = p.en_passant
    if ep is not None and not any(
        m.kind == MoveKind.EN_PASSANT for m in generate_legal(p)
    ):
        ep = None
    return p.pieces, p.side_to_move, p.castling_rights, ep


def win(color):
    return Result.WHITE_WIN if color == Color.WHITE else Result.BLACK_WIN


def adjudicate(p: Position, policy=DrawPolicy(), history=()):
    """History contains repetition keys strictly before p. Enabled draws are automatic."""
    kings = [c for c in Color if p.board(c, PieceType.KING)]
    if not kings:
        raise ValueError("Both kings are missing")
    if len(kings) == 1:
        return win(kings[0]), "KING_EXPLOSION"
    if next(generate_legal(p), None) is None:
        if in_check(p, p.side_to_move):
            return win(p.side_to_move.opposite), "CHECKMATE"
        return Result.DRAW, "STALEMATE"
    if p.occupied.bit_count() == 2:
        return Result.DRAW, "BARE_KINGS"
    if policy.fifty_moves and p.halfmove_clock >= 100:
        return Result.DRAW, "FIFTY_MOVES"
    if policy.threefold and history.count(repetition_key(p)) >= 2:
        return Result.DRAW, "THREEFOLD"
    return Result.ONGOING, None
