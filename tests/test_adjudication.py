import pytest

from atomic import parse_fen
from atomic.adjudication import DrawPolicy, adjudicate, repetition_key


@pytest.mark.parametrize(
    "fen,result,cause",
    [
        ("k7/1R6/8/8/8/8/8/7K b", "DRAW", "STALEMATE"),
        ("k7/1Q6/8/8/8/8/8/7K b", "WHITE_WIN", "CHECKMATE"),
        ("7k/8/8/8/8/8/1q6/K7 w", "BLACK_WIN", "CHECKMATE"),
        ("k7/2Q5/2K5/8/8/8/8/8 b", "ONGOING", None),
        ("k7/8/8/8/8/8/8/7K b", "DRAW", "BARE_KINGS"),
        ("8/8/8/8/8/8/8/7K b", "WHITE_WIN", "KING_EXPLOSION"),
        ("k7/8/8/8/8/8/8/8 w", "BLACK_WIN", "KING_EXPLOSION"),
    ],
)
def test_result(fen, result, cause):
    assert adjudicate(parse_fen(fen + " - - 0 1")) == (result, cause)


def test_draw_policy():
    p = parse_fen("k7/2Q5/2K5/8/8/8/8/8 b - - 100 1")
    assert adjudicate(p)[0] == "ONGOING"
    assert adjudicate(p, DrawPolicy(fifty_moves=True))[1] == "FIFTY_MOVES"
    assert (
        adjudicate(p, DrawPolicy(threefold=True), [repetition_key(p)] * 2)[1]
        == "THREEFOLD"
    )
