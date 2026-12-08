# Atomic chess specification

This document records rules on which the engine, tablebases, and proof
certificates may rely. Every rule added here must eventually have executable
tests, including differential tests against Fairy-Stockfish.

## Capture and explosion

After a capture on square `s`, an explosion is centred on `s`.

1. The capturing piece and captured piece disappear.
2. Every non-pawn on a square adjacent to `s` disappears.
3. Pawns adjacent to `s` survive.
4. A pawn on `s` does not receive this immunity and disappears.

Consequently, a pawn that captures is destroyed. Every pawn that remains on
the board stays on its original file. This invariant will be used by the
specialised pawn-cluster tablebases.

## Kings and terminal positions

Exploding the opposing king wins immediately. A move whose explosion destroys
the moving side's king is illegal.

Atomic check and king legality cannot be implemented by reusing orthodox
`attacked(square)` unchanged. In particular, king adjacency and defended
capture targets require atomic-specific treatment. Their exact executable
definition belongs to the move-generation milestone.

## Draw rules

Repetition and the fifty-move rule are policy-controlled. Normal play may use
them; a solver or an imported AtomicDB problem may explicitly disable the
fifty-move rule. The policy is part of a proof certificate.

## Proof trust levels

From strongest to weakest:

1. strict atomic terminal;
2. exact tablebase result;
3. membership in a certified winning class;
4. learned or heuristic intermediate objective;
5. static evaluation only.

Only levels 1--3 may close a proof. Levels 4--5 can order and guide search but
cannot certify a result.

Among proven losses the playing defender first maximises the attacker's
practical difficulty (H_game), then estimated proof cost (H_proof).
A separate optimal mate query maximises survival distance at defending nodes.
The baseline solver ignores move-count and repetition draws. Adjudication can
automatically score the current position drawn at 100 halfmoves or its third
occurrence under an explicit policy. A standalone FEN supplies no prior history.
Bare kings are the first certified dead-material class.
