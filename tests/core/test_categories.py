import pytest

from fantasyhoops.core.categories import MatchupCategories, matchup_categories
from fantasyhoops.core.common import load_config


def test_the_config_has_9_categories_3_punted_a_win_line_of_5_and_lower_to_wins():
    assert matchup_categories(load_config()) == MatchupCategories(
        head_to_head=("pts", "reb", "ast", "threes", "stl", "blk", "fg_pct", "ft_pct", "to"),
        punted=("fg_pct", "ft_pct", "to"),
        win_line=5,
        lower_wins=("to",),
    )


def test_the_val_weights_are_the_6_counting_categories_that_are_not_punted():
    cfg = load_config()
    cats = matchup_categories(cfg)
    assert set(cfg["weights"]) == set(cats.head_to_head) - set(cats.punted)


def _cfg(**changes):
    sec = {"head_to_head": ["pts", "reb", "to"], "punted": [], "win_line": 2, "lower_wins": ["to"]}
    return {"categories": sec | changes}


@pytest.mark.parametrize(
    "changes, words",
    [
        ({"punted": ["fg_pct"]}, "punted has categories that are not in head_to_head"),
        ({"lower_wins": ["tov"]}, "lower_wins has categories that are not in head_to_head"),
        ({"head_to_head": ["pts", "pts", "to"]}, "a category two times"),
        ({"win_line": 1}, "win_line must be an integer from 2 to 3"),
        ({"win_line": 4}, "win_line must be an integer from 2 to 3"),
        ({"win_line": 2.5}, "win_line must be an integer"),
    ],
)
def test_a_bad_value_raises_an_error_that_names_the_key(changes, words):
    with pytest.raises(ValueError, match=words):
        matchup_categories(_cfg(**changes))
