from typing import Dict, List, Optional, Tuple

BEATS = {"rock": "scissors", "scissors": "paper", "paper": "rock"}


def round_winner(player: str, computer: str) -> str:
    if player not in BEATS or computer not in BEATS:
        raise ValueError("invalid move")
    if player == computer:
        return "draw"
    if BEATS[player] == computer:
        return "player"
    return "computer"


def update_score(score: Dict[str, int], result: str) -> Dict[str, int]:
    if result not in ("player", "computer", "draw"):
        raise ValueError("invalid result")
    if result != "draw":
        score[result] = score.get(result, 0) + 1
    return score


def series_over(score: Dict[str, int], wins_needed: int) -> Optional[str]:
    if wins_needed <= 0:
        raise ValueError("wins_needed must be > 0")
    if score.get("player", 0) >= wins_needed:
        return "player"
    if score.get("computer", 0) >= wins_needed:
        return "computer"
    return None


def move_stats(history: List[str]) -> Dict[str, int]:
    stats = {"rock": 0, "paper": 0, "scissors": 0}
    for move in history:
        if move not in stats:
            raise ValueError("invalid move in history")
        stats[move] += 1
    return stats
