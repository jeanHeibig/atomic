"""Bounded AND/OR reachability with replayable winning strategies."""

from .adjudication import Result, adjudicate, win
from .apply import apply_move
from .legal import generate_legal


def solve(position, attacker, max_plies, nodes=None):
    """Search with the default draw policy. Count visits including terminal leaves."""
    if max_plies < 0 or (nodes is not None and nodes < 0):
        raise ValueError("Bounds must be nonnegative")
    visited = 0

    def search(p, depth):
        nonlocal visited
        if nodes is not None and visited >= nodes:
            raise TimeoutError
        visited += 1
        result, cause = adjudicate(p)
        if result == win(attacker):
            return {"terminal": cause}
        if result != Result.ONGOING or not depth:
            return None
        responses = {}
        for move in generate_legal(p):
            proof = search(apply_move(p, move), depth - 1)
            if p.side_to_move == attacker:
                if proof is not None:
                    return {"moves": {move.uci(): proof}}
            elif proof is None:
                return None
            else:
                responses[move.uci()] = proof
        return {"moves": responses} if responses else None

    try:
        proof = search(position, max_plies)
        status = "PROVEN" if proof is not None else "NO_MATE_WITHIN_BOUND"
    except TimeoutError:
        status, proof = "UNKNOWN", None
    return {
        "status": status,
        "nodes": visited,
        "fen": position.fen(),
        "attacker": attacker.name,
        "max_plies": max_plies,
        "policy": "ignore_repetition_and_fifty_moves",
        "proof": proof,
    }


def verify(position, attacker, depth, proof):
    """Replay the supplied strategy against every legal defence."""
    if depth < 0 or not isinstance(proof, dict):
        return False
    result, cause = adjudicate(position)
    if result != Result.ONGOING:
        return result == win(attacker) and proof == {"terminal": cause}
    if not depth or set(proof) != {"moves"} or not isinstance(proof["moves"], dict):
        return False
    replies = proof["moves"]
    legal = {m.uci(): m for m in generate_legal(position)}
    if position.side_to_move == attacker:
        if len(replies) != 1 or not replies.keys() <= legal.keys():
            return False
    elif replies.keys() != legal.keys():
        return False
    return all(
        verify(apply_move(position, legal[u]), attacker, depth - 1, child)
        for u, child in replies.items()
    )
