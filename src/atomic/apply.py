"""Deterministic application of pseudo-legal atomic moves."""

from __future__ import annotations

from .bitboard import bit, parse_square, rank_of
from .explosion import blast_victims
from .move import Move, MoveKind
from .position import (
    BLACK_KINGSIDE,
    BLACK_QUEENSIDE,
    WHITE_KINGSIDE,
    WHITE_QUEENSIDE,
    Color,
    PieceType,
    Position,
    piece_index,
)

_KING_RIGHTS = {
    Color.WHITE: WHITE_KINGSIDE | WHITE_QUEENSIDE,
    Color.BLACK: BLACK_KINGSIDE | BLACK_QUEENSIDE,
}
_HOME = {
    Color.WHITE: {
        "king": parse_square("e1"),
        "queenside_rook": parse_square("a1"),
        "kingside_rook": parse_square("h1"),
    },
    Color.BLACK: {
        "king": parse_square("e8"),
        "queenside_rook": parse_square("a8"),
        "kingside_rook": parse_square("h8"),
    },
}
_ROOK_RIGHT = {
    (Color.WHITE, parse_square("a1")): WHITE_QUEENSIDE,
    (Color.WHITE, parse_square("h1")): WHITE_KINGSIDE,
    (Color.BLACK, parse_square("a8")): BLACK_QUEENSIDE,
    (Color.BLACK, parse_square("h8")): BLACK_KINGSIDE,
}


def _remove_piece_at(
    pieces: list[int], color: Color, square: int
) -> PieceType | None:
    square_mask = bit(square)
    for piece_type in PieceType:
        index = piece_index(color, piece_type)
        if pieces[index] & square_mask:
            pieces[index] &= ~square_mask
            return piece_type
    return None


def _updated_castling_rights(
    position: Position,
    pieces: list[int],
    mover_color: Color,
    mover_type: PieceType,
    from_square: int,
) -> int:
    rights = position.castling_rights
    if mover_type is PieceType.KING:
        rights &= ~_KING_RIGHTS[mover_color]
    if mover_type is PieceType.ROOK:
        rights &= ~_ROOK_RIGHT.get((mover_color, from_square), 0)

    # Captures and atomic explosions can destroy either king or a home rook.
    for color in Color:
        home = _HOME[color]
        king_board = pieces[piece_index(color, PieceType.KING)]
        rook_board = pieces[piece_index(color, PieceType.ROOK)]
        if not king_board & bit(home["king"]):
            rights &= ~_KING_RIGHTS[color]
        if not rook_board & bit(home["queenside_rook"]):
            rights &= ~_ROOK_RIGHT[(color, home["queenside_rook"])]
        if not rook_board & bit(home["kingside_rook"]):
            rights &= ~_ROOK_RIGHT[(color, home["kingside_rook"])]
    return rights


def apply_move(position: Position, move: Move) -> Position:
    """Apply a structurally valid pseudo-legal move.

    Atomic legality is intentionally not checked here. In particular, the
    returned position may have no moving-side king because the move caused a
    self-explosion. The legal-move layer will reject such transitions.
    """
    color = position.side_to_move
    opponent = color.opposite
    moving_piece = position.piece_at(move.from_square)
    if moving_piece is None or moving_piece[0] is not color:
        raise ValueError("origin square does not contain a moving-side piece")
    mover_type = moving_piece[1]
    if position.color_occupancy(color) & bit(move.to_square):
        raise ValueError("destination square contains a friendly piece")

    pieces = list(position.pieces)
    pieces[piece_index(color, mover_type)] &= ~bit(move.from_square)
    capture = False

    if move.kind is MoveKind.CASTLING:
        if mover_type is not PieceType.KING:
            raise ValueError("only a king can castle")
        castle_rooks = {
            (Color.WHITE, parse_square("g1")): (parse_square("h1"), parse_square("f1")),
            (Color.WHITE, parse_square("c1")): (parse_square("a1"), parse_square("d1")),
            (Color.BLACK, parse_square("g8")): (parse_square("h8"), parse_square("f8")),
            (Color.BLACK, parse_square("c8")): (parse_square("a8"), parse_square("d8")),
        }
        try:
            rook_from, rook_to = castle_rooks[(color, move.to_square)]
        except KeyError as exc:
            raise ValueError("invalid castling destination") from exc
        rook_index = piece_index(color, PieceType.ROOK)
        if not pieces[rook_index] & bit(rook_from):
            raise ValueError("castling rook is missing")
        pieces[rook_index] = (pieces[rook_index] & ~bit(rook_from)) | bit(rook_to)
        pieces[piece_index(color, PieceType.KING)] |= bit(move.to_square)
    else:
        if move.kind is MoveKind.EN_PASSANT:
            if mover_type is not PieceType.PAWN or position.en_passant != move.to_square:
                raise ValueError("invalid en-passant move")
            captured_square = move.to_square - 8 if color is Color.WHITE else move.to_square + 8
            captured_type = _remove_piece_at(pieces, opponent, captured_square)
            if captured_type is not PieceType.PAWN:
                raise ValueError("en-passant pawn is missing")
            capture = True
        else:
            captured_type = _remove_piece_at(pieces, opponent, move.to_square)
            capture = captured_type is not None

        if move.kind is MoveKind.PROMOTION:
            if mover_type is not PieceType.PAWN or move.promotion is None:
                raise ValueError("invalid promotion move")
            if rank_of(move.to_square) not in (0, 7):
                raise ValueError("promotion destination is not on the last rank")
            placed_type = move.promotion
        else:
            if mover_type is PieceType.PAWN and rank_of(move.to_square) in (0, 7):
                raise ValueError("pawn move to last rank must promote")
            placed_type = mover_type
        pieces[piece_index(color, placed_type)] |= bit(move.to_square)

        if capture:
            occupied = 0
            pawns = 0
            for board in pieces:
                occupied |= board
            for pawn_color in Color:
                pawns |= pieces[piece_index(pawn_color, PieceType.PAWN)]
            victims = blast_victims(occupied, pawns, move.to_square)
            pieces = [board & ~victims for board in pieces]

    castling_rights = _updated_castling_rights(
        position, pieces, color, mover_type, move.from_square
    )
    en_passant = None
    if (
        mover_type is PieceType.PAWN
        and move.kind is MoveKind.NORMAL
        and not capture
        and abs(move.to_square - move.from_square) == 16
    ):
        en_passant = (move.from_square + move.to_square) // 2

    return Position(
        pieces=tuple(pieces),
        side_to_move=opponent,
        castling_rights=castling_rights,
        en_passant=en_passant,
        halfmove_clock=(0 if capture or mover_type is PieceType.PAWN else position.halfmove_clock + 1),
        fullmove_number=position.fullmove_number + (1 if color is Color.BLACK else 0),
    )
