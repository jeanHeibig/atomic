from atomic import Color, parse_fen
from atomic.legal import generate_legal, in_check


def test_connected_kings_allow_direct_rook_attack():
    p = parse_fen("4r3/8/8/8/8/8/5k2/4K3 w - - 0 1")
    assert not in_check(p, Color.WHITE)
    assert "e1f2" not in {m.uci() for m in generate_legal(p)}


def test_winning_explosion_can_answer_direct_check():
    p = parse_fen("r5nk/8/8/8/8/8/8/K5R1 w - - 0 1")
    assert in_check(p, Color.WHITE)
    assert "g1g8" in {m.uci() for m in generate_legal(p)}


def test_stalemate_king_cannot_capture_adjacent_rook():
    p = parse_fen("k7/1R6/8/8/8/8/8/7K b - - 0 1")
    assert not in_check(p, Color.BLACK)
    assert list(generate_legal(p)) == []


def test_mate_with_adjacent_queen():
    p = parse_fen("k7/1Q6/8/8/8/8/8/7K b - - 0 1")
    assert in_check(p, Color.BLACK)
    assert list(generate_legal(p)) == []


def test_apparent_stalemate_has_connected_king_escape():
    p = parse_fen("k7/2Q5/2K5/8/8/8/8/8 b - - 0 1")
    assert not in_check(p, Color.BLACK)
    assert [m.uci() for m in generate_legal(p)] == ["a8b7"]
