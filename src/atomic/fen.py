"""Forsyth-Edwards Notation parsing and serialisation."""

from __future__ import annotations

from .bitboard import bit, make_square, parse_square, rank_of, square_name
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

START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

_PIECE_FROM_CHAR = {
    "p": (Color.BLACK, PieceType.PAWN),
    "n": (Color.BLACK, PieceType.KNIGHT),
    "b": (Color.BLACK, PieceType.BISHOP),
    "r": (Color.BLACK, PieceType.ROOK),
    "q": (Color.BLACK, PieceType.QUEEN),
    "k": (Color.BLACK, PieceType.KING),
    "P": (Color.WHITE, PieceType.PAWN),
    "N": (Color.WHITE, PieceType.KNIGHT),
    "B": (Color.WHITE, PieceType.BISHOP),
    "R": (Color.WHITE, PieceType.ROOK),
    "Q": (Color.WHITE, PieceType.QUEEN),
    "K": (Color.WHITE, PieceType.KING),
}
_CHAR_FROM_PIECE = {value: key for key, value in _PIECE_FROM_CHAR.items()}
_CASTLING_FROM_CHAR = {
    "K": WHITE_KINGSIDE,
    "Q": WHITE_QUEENSIDE,
    "k": BLACK_KINGSIDE,
    "q": BLACK_QUEENSIDE,
}


def parse_fen(fen: str) -> Position:
    fields = fen.split()
    if len(fields) != 6:
        raise ValueError(f"FEN must contain six fields, got {len(fields)}")
    placement, active_color, castling, en_passant, halfmove, fullmove = fields

    pieces = [0] * 12
    ranks = placement.split("/")
    if len(ranks) != 8:
        raise ValueError("FEN placement must contain eight ranks")
    for fen_rank, rank_text in enumerate(ranks):
        board_rank = 7 - fen_rank
        file_index = 0
        for char in rank_text:
            if char in "12345678":
                file_index += int(char)
                continue
            try:
                color, piece_type = _PIECE_FROM_CHAR[char]
            except KeyError as exc:
                raise ValueError(f"invalid FEN piece: {char!r}") from exc
            if file_index >= 8:
                raise ValueError("too many squares in FEN rank")
            square = make_square(file_index, board_rank)
            pieces[piece_index(color, piece_type)] |= bit(square)
            file_index += 1
        if file_index != 8:
            raise ValueError("each FEN rank must describe exactly eight squares")

    try:
        side_to_move = {"w": Color.WHITE, "b": Color.BLACK}[active_color]
    except KeyError as exc:
        raise ValueError(f"invalid active color: {active_color!r}") from exc

    castling_rights = 0
    if castling != "-":
        if not castling or len(set(castling)) != len(castling):
            raise ValueError(f"invalid castling field: {castling!r}")
        for char in castling:
            try:
                castling_rights |= _CASTLING_FROM_CHAR[char]
            except KeyError as exc:
                raise ValueError(f"invalid castling right: {char!r}") from exc

    ep_square = None if en_passant == "-" else parse_square(en_passant)
    if ep_square is not None and rank_of(ep_square) not in (2, 5):
        raise ValueError("en-passant target must be on rank 3 or 6")
    try:
        halfmove_clock = int(halfmove)
        fullmove_number = int(fullmove)
    except ValueError as exc:
        raise ValueError("FEN move counters must be integers") from exc

    return Position(
        pieces=tuple(pieces),
        side_to_move=side_to_move,
        castling_rights=castling_rights,
        en_passant=ep_square,
        halfmove_clock=halfmove_clock,
        fullmove_number=fullmove_number,
    )


def to_fen(position: Position) -> str:
    ranks: list[str] = []
    piece_at: dict[int, str] = {}
    for (color, piece_type), char in _CHAR_FROM_PIECE.items():
        board = position.board(color, piece_type)
        while board:
            least = board & -board
            piece_at[least.bit_length() - 1] = char
            board ^= least
    for rank_index in range(7, -1, -1):
        rank_text = ""
        empty_count = 0
        for file_index in range(8):
            char = piece_at.get(make_square(file_index, rank_index))
            if char is None:
                empty_count += 1
            else:
                if empty_count:
                    rank_text += str(empty_count)
                    empty_count = 0
                rank_text += char
        if empty_count:
            rank_text += str(empty_count)
        ranks.append(rank_text)

    active_color = "w" if position.side_to_move is Color.WHITE else "b"
    castling = "".join(
        char
        for char, flag in _CASTLING_FROM_CHAR.items()
        if position.castling_rights & flag
    ) or "-"
    en_passant = "-" if position.en_passant is None else square_name(position.en_passant)
    return " ".join(
        (
            "/".join(ranks),
            active_color,
            castling,
            en_passant,
            str(position.halfmove_clock),
            str(position.fullmove_number),
        )
    )
