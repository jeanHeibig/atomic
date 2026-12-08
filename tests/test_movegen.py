from atomic.fen import START_FEN, parse_fen
from atomic.move import MoveKind
from atomic.movegen import generate_pseudo_legal


def uci_moves(fen: str) -> set[str]:
    return {move.uci() for move in generate_pseudo_legal(parse_fen(fen))}


def test_start_position_has_twenty_pseudo_legal_moves() -> None:
    moves = uci_moves(START_FEN)
    assert len(moves) == 20
    assert {"e2e3", "e2e4", "g1f3", "g1h3"} <= moves


def test_slider_captures_first_enemy_but_not_piece_behind_it() -> None:
    moves = uci_moves("8/8/3p4/8/3R1p2/8/8/4K2k w - - 0 1")
    assert "d4d6" in moves
    assert "d4f4" in moves
    assert "d4d7" not in moves


def test_own_pieces_block_sliders_and_leapers_cannot_land_on_them() -> None:
    moves = uci_moves("8/8/3P4/8/3R4/5N2/8/4K2k w - - 0 1")
    assert "d4d6" not in moves
    assert "f3d4" not in moves


def test_quiet_and_capture_promotions_generate_four_choices_each() -> None:
    moves = uci_moves("7r/6P1/8/8/8/8/8/K6k w - - 0 1")
    assert {f"g7g8{piece}" for piece in "nbrq"} <= moves
    assert {f"g7h8{piece}" for piece in "nbrq"} <= moves


def test_en_passant_is_tagged() -> None:
    position = parse_fen("8/8/8/3pP3/8/8/8/K6k w - d6 0 1")
    moves = list(generate_pseudo_legal(position))
    en_passant = [move for move in moves if move.uci() == "e5d6"]
    assert len(en_passant) == 1
    assert en_passant[0].kind is MoveKind.EN_PASSANT


def test_castling_requires_rights_rook_and_empty_path() -> None:
    open_board = uci_moves("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
    assert {"e1g1", "e1c1"} <= open_board

    blocked_board = uci_moves("r3k2r/8/8/8/8/8/8/R2BK2R w KQkq - 0 1")
    assert "e1c1" not in blocked_board
    assert "e1g1" in blocked_board

    no_rook = uci_moves("4k3/8/8/8/8/8/8/4K3 w KQ - 0 1")
    assert "e1g1" not in no_rook
    assert "e1c1" not in no_rook


def test_castling_is_tagged() -> None:
    position = parse_fen("4k3/8/8/8/8/8/8/4K2R w K - 0 1")
    castle = next(move for move in generate_pseudo_legal(position) if move.uci() == "e1g1")
    assert castle.kind is MoveKind.CASTLING
