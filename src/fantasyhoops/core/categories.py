"""The head-to-head categories of the league: [categories] in config.toml (#290).

A matchup has all 9 categories. A punted category still counts in a matchup. [weights] is for Val only.
The module writes no files.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class MatchupCategories:
    """The categories of a matchup, the punted categories, the win line and the categories that the lower total wins.

    ratios: (category, makes key, attempts key) for each ratio category, for example ("fg_pct", "fgm", "fga") (#292).
    """

    head_to_head: tuple
    punted: tuple
    win_line: int
    lower_wins: tuple
    ratios: tuple = ()


def matchup_categories(cfg):
    """The MatchupCategories of [categories] in cfg. Raises ValueError when a value does not agree with head_to_head."""
    sec = cfg["categories"]
    cats = tuple(sec["head_to_head"])
    punted = tuple(sec.get("punted", ()))
    lower_wins = tuple(sec.get("lower_wins", ()))
    win_line = sec["win_line"]
    ratios = tuple((c, *pair) for c, pair in sec.get("ratios", {}).items())
    if len(set(cats)) != len(cats):
        raise ValueError(f"[categories] head_to_head has a category two times: {list(cats)}")
    for key, names in (("punted", punted), ("lower_wins", lower_wins)):
        unknown = [c for c in names if c not in cats]
        if unknown:
            raise ValueError(f"[categories] {key} has categories that are not in head_to_head: {unknown}")
    unknown = [r[0] for r in ratios if r[0] not in cats]
    if unknown:
        raise ValueError(f"[categories] ratios has categories that are not in head_to_head: {unknown}")
    bad = [r[0] for r in ratios if len(r) != 3 or not all(isinstance(k, str) for k in r[1:])]
    if bad:
        raise ValueError(f"[categories] ratios needs [makes key, attempts key] for each category: {bad}")
    if isinstance(win_line, bool) or not isinstance(win_line, int) or not len(cats) // 2 < win_line <= len(cats):
        raise ValueError(
            f"[categories] win_line must be an integer from {len(cats) // 2 + 1} to {len(cats)}. The value is {win_line!r}."
        )
    return MatchupCategories(cats, punted, win_line, lower_wins, ratios)
