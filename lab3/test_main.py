import pytest

from main import round_winner, update_score, series_over, move_stats


@pytest.mark.parametrize(
    "player, computer, expected",
    [
        ("rock", "rock", "draw"),
        ("paper", "paper", "draw"),
        ("scissors", "scissors", "draw"),
        ("rock", "scissors", "player"),
        ("scissors", "paper", "player"),
        ("paper", "rock", "player"),
        ("scissors", "rock", "computer"),
        ("paper", "scissors", "computer"),
        ("rock", "paper", "computer"),
    ],
)
def test_round_winner(player, computer, expected):
    assert round_winner(player, computer) == expected


@pytest.mark.parametrize(
    "player, computer",
    [
        ("lizard", "rock"),
        ("rock", "spock"),
        ("", "paper"),
    ],
)
def test_round_winner_invalid_move(player, computer):
    with pytest.raises(ValueError, match="invalid move"):
        round_winner(player, computer)


def test_update_score_player_win():
    score = {}
    result = update_score(score, "player")
    assert result == {"player": 1}
    assert result is score


def test_update_score_computer_win():
    score = {"computer": 2}
    update_score(score, "computer")
    assert score == {"computer": 3}


def test_update_score_draw_does_not_change_score():
    score = {"player": 2, "computer": 1}
    result = update_score(score, "draw")
    assert result == {"player": 2, "computer": 1}
    assert result is score


def test_update_score_invalid_result():
    with pytest.raises(ValueError, match="invalid result"):
        update_score({}, "unknown")


def test_series_over_player_wins():
    assert series_over({"player": 3, "computer": 1}, 3) == "player"


def test_series_over_computer_wins():
    assert series_over({"player": 1, "computer": 2}, 2) == "computer"


def test_series_over_not_finished():
    assert series_over({"player": 1, "computer": 1}, 3) is None


def test_series_over_missing_scores():
    assert series_over({}, 1) is None


@pytest.mark.parametrize("wins_needed", [0, -1, -5])
def test_series_over_invalid_wins_needed(wins_needed):
    with pytest.raises(ValueError, match="wins_needed must be > 0"):
        series_over({}, wins_needed)


def test_move_stats_counts_all_moves():
    history = ["rock", "paper", "rock", "scissors", "paper", "rock"]
    assert move_stats(history) == {"rock": 3, "paper": 2, "scissors": 1}


def test_move_stats_empty_history():
    assert move_stats([]) == {"rock": 0, "paper": 0, "scissors": 0}


def test_move_stats_one_move():
    assert move_stats(["scissors"]) == {"rock": 0, "paper": 0, "scissors": 1}


def test_move_stats_invalid_move():
    with pytest.raises(ValueError, match="invalid move in history"):
        move_stats(["rock", "stone", "paper"])
