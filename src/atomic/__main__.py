import argparse
import json

from .fen import parse_fen
from .mater import solve
from .position import Color


def main():
    parser = argparse.ArgumentParser(
        description="Find a forced atomic win within a ply bound"
    )
    parser.add_argument("--solve", choices=["mate"], required=True)
    parser.add_argument("--fen", required=True)
    parser.add_argument("--attacker", choices=["white", "black"], required=True)
    parser.add_argument("--max-plies", type=int, required=True)
    parser.add_argument("--nodes", type=int)
    args = parser.parse_args()
    try:
        report = solve(
            parse_fen(args.fen),
            Color[args.attacker.upper()],
            args.max_plies,
            args.nodes,
        )
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(report))


if __name__ == "__main__":
    main()
