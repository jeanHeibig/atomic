import pytest

from atomic.fen import START_FEN, parse_fen, to_fen
from atomic.position import Color, PieceType


@pytest.mark.parametrize(
    "fen",
    [
        START_FEN,
        "8/8/8/3pP3/8/8/8/4K2k w - d6 0 42",
        "r3k2r/8/8/8/8/8/8/R3K2R b KQkq - 17 81",
        "8/8/8/8/8/8/8/8 w - - 0 1",
    ],
)
def test_fen_round_trip(fen: str) -> None:
    assert to_fen(parse_fen(fen)) == fen


def test_start_position_piece_counts() -> None:
    position = parse_fen(START_FEN)
    assert position.side_to_move is Color.WHITE
    assert position.occupied.bit_count() == 32
    assert position.board(Color.WHITE, PieceType.PAWN).bit_count() == 8
    assert position.board(Color.BLACK, PieceType.KING).bit_count() == 1
    assert position.fen() == START_FEN
    assert type(position).from_fen(START_FEN) == position


@pytest.mark.parametrize(
    "fen",
    [
        "8/8/8/8/8/8/8 w - - 0 1",
        "8/8/8/8/8/8/8/7 w - - 0 1",
        "8/8/8/8/8/8/8/9 w - - 0 1",
        "8/8/8/8/8/8/8/7X w - - 0 1",
        "8/8/8/8/8/8/8/8 x - - 0 1",
        "8/8/8/8/8/8/8/8 w KK - 0 1",
        "8/8/8/8/8/8/8/8 w - e4 0 1",
        "8/8/8/8/8/8/8/8 w - - -1 1",
        "8/8/8/8/8/8/8/8 w - - 0 0",
    ],
)
def test_invalid_fen_is_rejected(fen: str) -> None:
    with pytest.raises(ValueError):
        parse_fen(fen)
