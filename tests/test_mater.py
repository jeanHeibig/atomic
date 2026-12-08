from atomic import Color, parse_fen
from atomic.mater import solve, verify


def test_bound_budget_and_witness_for_black():
    p = parse_fen("k5r1/8/8/8/8/8/8/R5NK b - - 0 1")
    assert solve(p, Color.BLACK, 0)["status"] == "NO_MATE_WITHIN_BOUND"
    assert solve(p, Color.BLACK, 1, 1)["status"] == "UNKNOWN"
    report = solve(p, Color.BLACK, 1)
    assert report["status"] == "PROVEN"
    assert verify(p, Color.BLACK, 1, report["proof"])


def test_defender_root_rejects_missing_reply():
    p = parse_fen("k7/2Q5/2K5/8/8/8/8/8 b - - 0 1")
    assert not verify(p, Color.WHITE, 2, {"moves": {}})
