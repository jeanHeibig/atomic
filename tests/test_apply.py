import pytest

from atomic.apply import apply_move
from atomic.bitboard import parse_square
from atomic.fen import START_FEN, parse_fen
from atomic.move import Move, MoveKind
from atomic.position import Color, PieceType


def play(fen: str, uci: str, *, kind: MoveKind | None = None):
    return apply_move(parse_fen(fen), Move.from_uci(uci, kind=kind))


def test_double_pawn_push_updates_fen_state() -> None:
    position = play(START_FEN, "e2e4")
    assert position.fen() == (
        "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1"
    )


def test_quiet_moves_update_clocks() -> None:
    position = play("4k3/8/8/8/8/8/8/4K2R b K - 7 12", "e8e7")
    assert position.halfmove_clock == 8
    assert position.fullmove_number == 13
    assert position.side_to_move is Color.WHITE


def test_atomic_capture_removes_centre_and_adjacent_non_pawns() -> None:
    position = play(
        "7k/8/8/2rnp3/2BRP3/8/8/K7 w - - 0 1",
        "d4d5",
    )
    # Capturing rook, captured knight, c5 rook, and c4 bishop disappear.
    assert position.piece_at(parse_square("d5")) is None
    assert position.piece_at(parse_square("c5")) is None
    assert position.piece_at(parse_square("c4")) is None
    # Pawns adjacent to the explosion survive.
    assert position.piece_at(parse_square("e5")) == (Color.BLACK, PieceType.PAWN)
    assert position.piece_at(parse_square("e4")) == (Color.WHITE, PieceType.PAWN)
    assert position.halfmove_clock == 0


def test_capturing_pawn_disappears_without_changing_file_survivors() -> None:
    position = play("7k/8/3n4/4P3/8/8/8/K7 w - - 0 1", "e5d6")
    assert position.board(Color.WHITE, PieceType.PAWN) == 0
    assert position.piece_at(parse_square("d6")) is None


def test_en_passant_removes_captured_pawn_and_explodes_at_destination() -> None:
    position = play(
        "7k/8/2P1P3/2bpPr2/8/8/8/K7 w - d6 0 1",
        "e5d6",
        kind=MoveKind.EN_PASSANT,
    )
    assert position.piece_at(parse_square("d5")) is None
    assert position.piece_at(parse_square("d6")) is None
    assert position.piece_at(parse_square("c5")) is None
    assert position.piece_at(parse_square("e5")) is None
    # Adjacent pawns retain atomic immunity.
    assert position.piece_at(parse_square("c6")) == (Color.WHITE, PieceType.PAWN)
    assert position.piece_at(parse_square("e6")) == (Color.WHITE, PieceType.PAWN)


def test_quiet_promotion_replaces_pawn() -> None:
    position = play("7k/P7/8/8/8/8/8/K7 w - - 0 1", "a7a8q")
    assert position.piece_at(parse_square("a8")) == (Color.WHITE, PieceType.QUEEN)
    assert position.board(Color.WHITE, PieceType.PAWN) == 0


def test_capture_promotion_explodes_promoted_piece() -> None:
    position = play("1r5k/P7/8/8/8/8/8/K7 w - - 0 1", "a7b8q")
    assert position.piece_at(parse_square("b8")) is None
    assert position.board(Color.WHITE, PieceType.QUEEN) == 0


def test_castling_moves_king_and_rook_and_clears_rights() -> None:
    position = play(
        "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",
        "e1g1",
        kind=MoveKind.CASTLING,
    )
    assert position.piece_at(parse_square("g1")) == (Color.WHITE, PieceType.KING)
    assert position.piece_at(parse_square("f1")) == (Color.WHITE, PieceType.ROOK)
    assert position.castling_rights == 12


def test_exploding_home_rook_clears_castling_right() -> None:
    position = play("4k3/8/8/8/8/8/6p1/4K2R b K - 0 1", "g2h1q")
    assert position.castling_rights == 0
    assert position.piece_at(parse_square("h1")) is None


def test_self_exploding_move_is_applied_for_later_legality_filter() -> None:
    position = play("7k/8/8/8/8/3p4/3RK3/8 w - - 0 1", "d2d3")
    assert position.board(Color.WHITE, PieceType.KING) == 0


def test_invalid_origin_is_rejected() -> None:
    with pytest.raises(ValueError, match="origin"):
        play(START_FEN, "e3e4")
