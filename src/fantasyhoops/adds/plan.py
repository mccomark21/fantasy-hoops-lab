"""Weekly adds planner: python -m fantasyhoops.adds.plan. The design is in docs/adds/README.md.

One planning run:
0. read_season_lines(): the Season value of each player (core/season_value.py, #222). Before the Yahoo reads, the
   stream spots use the replacement estimate of adds/value.py season_replacement(). After the free-agent reads, the
   Val of all pages uses the replacement free agent of the run (PlanningRun.season).
1. read_league(): open Edge with the saved Yahoo session and read your team page and the matchup page.
   On the last day of a fantasy week, it reads the next week and plans that whole week with all its adds.
   The matchup page also gives the category scores of the current matchup (adds/matchup.py).
   stream_spots() then chooses the holders of the stream spots (#312). read_week_board() gives the WeekBoard of the
   matchup from data/team_rosters.csv of the last read. With it, the holders are the players whose drop costs the
   least This week win %. With no WeekBoard, the holders are the players with the lowest Val.
2. open_slots_by_day(): find the open starting slots on each day of the planning window.
3. rank_teams(): rank the NBA teams by the open days that they cover.
4. read_lists(): read the free-agent lists (adds/lists.py, #129): the team lists of the best teams, the full
   free-agent list (the market, with its guard, #92) and the waiver list. It reads two views of each list: the
   projection for the next 7 days and the averages of the last 14 days. The read order and the list order are in
   adds/lists.py. The function times its own sub-steps (step 12).
   The recent view does not change during a day. Its team lists and market pages come from the same-day cache in
   output/adds/cache/ if an earlier run of the day read them (adds/cache.py, #91). The waiver list and the
   projected view always come from Yahoo. --no-cache: each page comes from Yahoo and replaces the cached page.
   recent_weight_limit() gives the largest possible blend weight w from data/schedule.csv. While it is below
   [adds] recent_skip_weight, the run skips the recent view (#90). The values then use the projection only, and the
   page says so (recent_skip_line()).
5. read_week_trends(): read Transaction Trends for each day of this week up to today. The page of a day before
   today comes from the cache if a run read it before: yesterday's page until the end of today, an older page for
   good. The page of today comes from Yahoo (#91).
   read_absences(): find the absent starters in the rotation log. mark_role_ups() marks the free agents at their
   positions (adds/role_up.py). The mark changes no value.
6. team_plan(): choose the adds of the stream spots as NBA teams and open slots (adds/team_plan.py, #140). The search
   uses no free agent. The games next week of the last teams in the stream spots are the last tiebreak
   (next_week_games()). value_warnings() checks the free agents of the teams of the plan.
   Before the plan, with_rests() marks the rest games of the players on the rest list (adds/rest.py).
   matchup_weights() gives the weight of each category for the Matchup section of the page. read_chances()
   (adds/win_chance.py) gives the Playoff win % and This week win % columns of the Free agents page (#294).
   ladder_plans(): the plans of the Schedule Skyline ladder, one for each number of adds from 1 to
   min(adds left, [skyline] max_adds) (adds/skyline_plan.py, #236). skyline_weeks(): the skyline of each 7-day
   half of the week (core/skyline.py).
7. save_week(): write the adds of the plan to the week file, output/adds/week_plan_<first day>.json
   (adds/week_file.py). The run replaces the saved adds of today and later. The saved adds of the past days stay.
8. read_roles(): the minutes, starts and closes of each free agent from the rotation log (adds/roles.py).
   The run does not update the log. Without data/rotation_log.csv, the page has no role lines.
9. next_week_window(): find the open slots of your kept roster on the first days of next week
   ([adds] next_week_open_days). The free-agent table of the page marks each free agent who fits one (#76).
   read_luck_rows(): the luck of each player (players/luck.py, #254), for the Luck column of the Free agents page
   (#255). Without data/nba_stats.csv, the column has no values.
10. One PlanningRun holds the results of the steps above (#128).
11. page.render() makes the plan page and page.render_free_agents() makes the Free agents page (#165) from the same
    PlanningRun. The run writes both pages in output/adds/ (adds_plan.html and free_agents.html) and publishes them
    at /adds/ and /free-agents/ in one publish. --no-publish: no publish.
    Before the plan page, build_roster() writes the Roster page in output/roster/ (adds/roster.py, #120). The publish
    puts it at /roster/ and writes the Home page at / (core/home.py, #172). --no-publish also skips the Roster page.
    The Players page and its player file (players/page.py, #186) go to /players/ in the same publish. The Playoffs
    page (playoffs/page.py, #214) takes its pool from the player file and goes to /playoffs/ in the same publish.
    The League page (league/page.py, #218) takes the same pool and the records of the Yahoo standings, and goes to
    /league/ in the same publish. The standings are one more page (the league home page) in the Yahoo reads step.
    The Luck page (luck/page.py, #254) takes the owners from the player file and goes to /luck/ in the same publish.
    The Yahoo reads step reads the rostered list of all teams for them, in the views of the free-agent lists, through the same-day
    cache of the trade run. The Val of the Players page is the Val of the Free agents page. --no-publish skips that read and the Players page.
    The page shows how many pages came from the cache (PageCache.line()).
    team_rosters.save() writes the players of every fantasy team to data/team_rosters.csv (trade/team_rosters.py,
    #291), from the rostered list and your team page. With no rostered list, it writes no file and prints a warning.
    The terminal prints a short summary (#130): the page path, one line for each add of the team plan, the URL or
    the --no-publish line (publish_page()), then the basis line of Val and the warnings (print_summary()). The page
    shows all other results.
12. Time each step (adds/timing.py, #85). The terminal shows no step line.
    The page shows the Run time table. Each step appends its row to output/adds/timings.csv when it ends.
    The Yahoo reads step also times its sub-steps and counts their Yahoo pages (#89): browser start, league and
    matchup pages, projected pass, recent pass, market pages, waiver list and trends.
Settings: [adds] and [league] in config.toml. The rest list: rests_b2b of the [risk] file.
NBA schedule: data/schedule.csv (fetch/espn.py).
"""

import argparse
from contextlib import ExitStack
from dataclasses import dataclass, field, replace
from datetime import date, datetime

from fantasyhoops.adds import page, timing
from fantasyhoops.adds.cache import PageCache
from fantasyhoops.adds.blend import blended_options
from fantasyhoops.adds.roster import build_roster
from fantasyhoops.adds.lists import read_lists, recent_skip_line, recent_weight_limit, skips_recent_view
from fantasyhoops.adds.drops import choose_stream_spots, kept_roster, season_ranks, value_warnings
from fantasyhoops.adds.matchup import matchup_weights, read_matchup
from fantasyhoops.adds.win_chance import read_chances, read_week_board
from fantasyhoops.adds import grid, week_file
from fantasyhoops.adds.planner import StreamSpot, rank_teams, teams_to_read
from fantasyhoops.adds.roles import read_roles
from fantasyhoops.adds.readers import Adds, read_adds, read_record, read_roster, read_team_name, read_week
from fantasyhoops.adds.rest import DEFAULT_REST_CHANCE, read_rest_names, second_nights, with_rests
from fantasyhoops.adds.role_up import mark_role_ups, read_absences
from fantasyhoops.adds.session import WAIT_SECONDS, open_league
from fantasyhoops.adds.slots import (
    NEXT_WEEK_OPEN_DAYS,
    next_week_games,
    next_week_window,
    open_slots_by_day,
    planning_window,
    plans_next_week,
    team_games,
)
from fantasyhoops.adds.skyline_plan import ladder_plans, skyline_weeks
from fantasyhoops.adds.team_plan import light_nights, team_plan
from fantasyhoops.adds.trends import read_week_trends, trend_days
from fantasyhoops.adds.value import projection_scale, replacement_value, season_replacement
from fantasyhoops.core import publish as site
from fantasyhoops.core import roster as roster_page
from fantasyhoops.core.common import ROOT, load_config
from fantasyhoops.core.console import use_utf8_output
from fantasyhoops.core.schedule import read_schedule
from fantasyhoops.core.season_value import SeasonValues, basis_text, read_season_lines
from fantasyhoops.league import page as league_page
from fantasyhoops.luck import page as luck_page
from fantasyhoops.players import luck
from fantasyhoops.players import page as players_page
from fantasyhoops.playoffs import page as playoffs_page
from fantasyhoops.trade import team_rosters

URL = site.URL + "adds/"


@dataclass(frozen=True)
class LeagueData:
    """What one planning run reads from Yahoo: your roster (a list of Player), your Adds and the Week to plan.

    next_week: True if today is the last day of the current week, so that the run plans the next week.
    matchup: the matchup.Matchup of the week to plan, or None if the matchup page shows no category scores.
    record: your season record (W-L-T) from the team page, for example "4-2-1", or None (#142).
    team_name: the name of your team from the team page, or None (#291).
    """

    roster: list
    adds: object
    week: object
    next_week: bool = False
    matchup: object = None
    record: str = None
    team_name: str = None


@dataclass(frozen=True)
class PlanningRun:
    """What one planning run gives the plan page (page.render()) and the terminal summary (print_summary()).

    cfg: the settings of config.toml. today: the date of the run. data: the LeagueData. days: the Days of the
    planning window. games: {day: set of NBA teams that play}. nights: from rest.second_nights().
    spots: the StreamSpots. ranking: the TeamRanks. read: the teams whose free agents the run read. options: the
    Options of the free agents. replacement: the value of a replacement free agent, or None. weights: the matchup
    weights, or None if the run read no free agents.
    warnings: text lines (drops.value_warnings()). plan: the team_plan.TeamPlan, or None if the run made no plan.
    record: the week_file.WeekRecord after this run: the saved adds of the past days and the adds of the plan.
    week_games: {day: NBA games} for each day of the fantasy week. roles: {(name, team): Role}, or None with no
    rotation log.
    next_days, next_games: the Days and the games of the first days of next week (slots.next_week_window()).
    timings: the timing.StepTimes of the run. recent_skip, market, cache: the run lines, or None.
    season: the core/season_value.SeasonValues of the run: the Val of the pages (#222), or None.
    skyline: the core/skyline.Week of each 7-day half of the fantasy week (2 for a long week), or (). ladder: the
    TeamPlans of the Skyline ladder (skyline_plan.ladder_plans(), #236): item n - 1 is the plan with n adds.
    luck: {name_key: luck row} from luck.by_name_key() (#255), or None. The Luck column of the Free agents page.
    chances: {name: win_chance.Chance} of the free agents (#294), or None. chance_note: the reason that the run has
    no chances, or None. The Playoff win % and This week win % columns of the Free agents page.
    spots_by: "week" if the holders of the stream spots go by This week win % (#312), "val" if they go by Val.
    """

    data: object
    days: list
    games: dict
    spots: list
    today: date = None
    cfg: dict = field(default_factory=dict)
    nights: dict = None
    ranking: list = ()
    read: list = ()
    options: list = ()
    replacement: float = None
    weights: dict = None
    warnings: list = ()
    plan: object = None
    record: object = None
    week_games: dict = None
    roles: dict = None
    next_days: list = ()
    next_games: dict = None
    timings: tuple = ()
    recent_skip: str = None
    market: str = None
    cache: str = None
    season: object = None
    skyline: tuple = ()
    ladder: tuple = ()
    luck: dict = None
    chances: dict = None
    chance_note: str = None
    spots_by: str = "val"


def read_league(yahoo, cfg, today):
    """Read your team page and the matchup page of the week to plan from Yahoo.

    On the last day of a week, the week to plan is the next week, and all the adds of the weekly limit are left.
    """
    team = cfg["adds"]["team"]
    team_page, matchup_page = yahoo.get(str(team)), yahoo.get(f"matchup?mid1={team}")
    week, adds = read_week(matchup_page), read_adds(team_page)
    next_week = plans_next_week(week, today)
    if next_week:
        matchup_page = yahoo.get(f"matchup?week={week.number + 1}&mid1={team}")
        week = read_week(matchup_page)
        adds = Adds(used=0, limit=adds.limit)
    return LeagueData(
        roster=read_roster(team_page),
        adds=adds,
        week=week,
        next_week=next_week,
        matchup=read_matchup(matchup_page, team),
        record=read_record(team_page),
        team_name=read_team_name(team_page),
    )


def season_values(lines, options, cfg):
    """The SeasonValues of the run (#222): lines with the replacement value of options (adds/value.py
    season_replacement()). With no options, the replacement is the estimate of season_replacement()."""
    return SeasonValues(lines, season_replacement(options, lines, cfg), cfg["games"]["power"])


def stream_spots(roster, cfg, values=None, week=None):
    """The stream spots: the empty spots, then up to [adds] stream_spots non-core players (drops.choose_stream_spots()).

    values: from drops.season_ranks(). If None, the function reads the season lines. week: the WeekBoard of
    read_week_board(), or None. With week, the holders go by This week win % (#312). With None, they go by Val.
    """
    if values is None:
        values = season_ranks(season_values(read_season_lines(cfg), (), cfg))
    return choose_stream_spots(roster, cfg, values, week)


def value_options(free_agents, cfg, recent=(), scale=None):
    """An Option for each FreeAgent, with his projected, recent and blended values (adds/blend.py).

    recent: the FreeAgents of the recent view of the same lists.
    scale: from projection_scale(). If None, the function reads the projections file.
    """
    scale = projection_scale(cfg) if scale is None else scale
    return blended_options(free_agents, recent, scale, cfg)


def read_luck_rows(cfg):
    """luck.by_name_key() of luck.read_luck(cfg): {name_key: luck row}. {} with no data/nba_stats.csv.

    A stats file that the module cannot read prints a warning and gives {}, so the planning run continues.
    """
    try:
        return luck.by_name_key(luck.read_luck(cfg))
    except Exception as error:  # noqa: BLE001 - an optional column: a bad stats file leaves it empty
        print(f"Warning: the run could not read the luck ({type(error).__name__}: {error}). The column is empty.")
        return {}


def with_trends(options, trends):
    """The options, each with his Trend from trends ({player name: Trend}). None if he is not in trends."""
    return [replace(o, trend=trends.get(o.player.name)) for o in options]


def print_summary(run):
    """Print the basis line of Val (the date of the projections file and the stale-file warning, #248), then the
    warnings of a PlanningRun (drops.value_warnings()), one line each. publish_page() prints the page path, the adds
    of the team plan and the URL. The page shows all other results of the run (#130)."""
    print(basis_text(run.cfg, run.today))
    for line in run.warnings:
        print(line)


def plan_lines(run):
    """The terminal lines of the team plan: one line for each add of today and later (grid.add_text())."""
    adds = [a for a in (run.record.adds if run.record else ()) if a.day >= run.today]
    return [f"Team plan: {grid.add_text(a, grid.team_count_at(run.cfg))}" for a in adds]


def save_week(week, today, plan, spots):
    """Write the adds of plan to the week file of week, and give the new week_file.WeekRecord.

    plan: the TeamPlan, or None for a plan with no add. spots: the StreamSpots, for the rows (week_file.assign_rows()).
    """
    record = week_file.read_record(week.start)
    adds = plan.adds if plan else ()
    rows = week_file.assign_rows(adds, [s.holder for s in spots], week_file.past_adds(record, today))
    record = week_file.merged(record, today, adds, rows)
    week_file.write_record(week.start, record)
    return record


def publish_page(
    path,
    lines,
    cfg,
    publish=True,
    roster=None,
    free_agents=None,
    players=None,
    playoffs=None,
    league=None,
    luck=None,
):
    """Print the path and the lines of the team plan (plan_lines()), then publish the site with the page at /adds/.

    roster: the Roster page (adds/roster.py), or None. The same publish puts it at /roster/ (#172). With None, the
    publish keeps the /roster/ folder of gh-pages. cfg: the config of the run.
    free_agents: the Free agents page (page.render_free_agents(), #165). The same publish puts it at /free-agents/.
    players: the Players page and the player file (players_page.write_site(), #186), or None. The same publish puts
    them at /players/. With None, the publish keeps the /players/ folder of gh-pages.
    playoffs: the Playoffs page (playoffs_page.write_site(), #214), or None. The same publish puts it at /playoffs/.
    With None, the publish keeps the /playoffs/ folder of gh-pages.
    league: the League page (league_page.write_site(), #218), or None. The same publish puts it at /league/. With
    None, the publish keeps the /league/ folder of gh-pages.
    luck: the Luck page (luck_page.write_site(), #254), or None. The same publish puts it at /luck/. With None, the
    publish keeps the /luck/ folder of gh-pages.
    The publish also writes the Home page at / (core/home.py).
    """
    print()
    print(f"Wrote the plan page: {path}")
    if free_agents:
        print(f"Wrote the Free agents page: {free_agents}")
    for line in lines:
        print(line)
    if not publish:
        print("The run did not publish the page (--no-publish).")
        return
    pages = (
        ("free-agents", free_agents),
        ("roster", roster),
        ("players", players),
        ("playoffs", playoffs),
        ("league", league),
        ("luck", luck),
    )
    more = {name: p for name, p in pages if p}
    site.publish(ROOT, "adds", path, cfg=cfg, more_tools=more)
    print(f"Published the plan page to {URL}. GitHub can take a few minutes to show the new page.")


def main(today=None, publish=True, timed=True, cache=True):
    """One planning run (see the module docstring). timed False: no step times, no timings.csv and no Run time
    table. The team plan is the same. cache False (--no-cache): the run reads each page from Yahoo and writes it over
    the cached page (adds/cache.py)."""
    timings = timing.Timings(timed)
    step = timings.step
    cfg = load_config()
    today = today or date.today()
    slots = cfg["league"]["slots"]
    with step("schedule read"):
        sched = read_schedule()
    plan, read, options, warnings, weights = None, [], [], [], None
    chances, chance_note = None, None
    ladder = ()
    recent, skip_line, market_text, owners, standings = [], None, None, None, None
    owners_read_at = None
    pages = PageCache(today, use=cache)
    pages.remove_old_days()
    with step("season values"):
        lines = read_season_lines(cfg)
        season = season_values(lines, (), cfg)
        values = season_ranks(season)
    # The category scale of the values. The read is outside every step, as before #92, so the rows stay comparable.
    scale = projection_scale(cfg)
    wait = cfg["adds"].get("page_wait", WAIT_SECONDS)
    part = timings.part
    with step("Yahoo reads"), ExitStack() as browser:
        with part("browser start"):
            yahoo = browser.enter_context(open_league(cfg["adds"]["league"], wait))
        with part("league and matchup pages", yahoo):
            data = read_league(yahoo, cfg, today)
        window = planning_window(data.week, today)
        games, nights = team_games(sched, window), second_nights(sched, window)
        chance = cfg["adds"].get("rest_chance", DEFAULT_REST_CHANCE)
        rests = read_rest_names(cfg) if chance else set()
        # The holders of the stream spots go by This week win % (#312). The ranks are the Val ranks of the estimate.
        ranks = {key: v.rank for key, v in values.items()}
        week_board, _ = read_week_board(
            cfg, data.roster, ranks, sched, window, games, data.matchup, team_rosters.read(), today
        )
        spots_by = "val" if week_board is None else "week"
        spots = [
            StreamSpot(with_rests([s.holder], rests, nights, chance)[0]) if s.holder else s
            for s in stream_spots(data.roster, cfg, values, week=week_board)
        ]
        kept = kept_roster(data.roster, spots)
        days = open_slots_by_day(kept, games, slots)
        timings.window(days, data.adds.left)
        early = next_week_window(data.week, cfg["adds"].get("next_week_open_days", NEXT_WEEK_OPEN_DAYS))
        early_games = team_games(sched, early)
        early_days = open_slots_by_day(kept, early_games, slots)
        ranking = rank_teams(days, games)
        if spots and data.adds.left and ranking:
            read = teams_to_read(ranking)
            most, limit = recent_weight_limit(sched, today)
            skip = skips_recent_view(limit, cfg)
            if skip:
                # No recent rows: the blend uses the projected line only (blend.py). The sub-step rows stay.
                skip_line = recent_skip_line(most, limit, cfg)

            # The read order, the market guard and the list order are in adds/lists.py (#129).
            # The recent view does not change during a day, so its team lists and market pages use the cache (#91).
            def guard_values(fas, rec):
                return value_options(fas, cfg, rec, scale=scale)

            lists = read_lists(yahoo, pages.recent(yahoo), read, today, guard_values, skip, part)
            free_agents, recent, market_text = lists.free_agents, lists.recent, lists.market_line
            with part("trends", yahoo):
                trends = read_week_trends(
                    yahoo, trend_days(data.week, today, data.next_week), lambda day: pages.trends(yahoo, day)
                )
        if publish:
            # The owners and the Val of the Players page (#186): the rostered list, through the same-day cache of the
            # trade run, in the views of the free-agent lists. With no free-agent lists, the run has no replacement
            # value and so no Val: the projected view gives the owners.
            with part("rostered list", yahoo):
                owner_skip = not read or skips_recent_view(recent_weight_limit(sched, today)[1], cfg)
                owners = players_page.read_owners(pages.rostered(yahoo), owner_skip)
                owners_read_at = datetime.now().astimezone()
            if owners is not None:
                # The records of the League page (#218): one more page, the standings of the league home page.
                with part("standings", yahoo):
                    standings = league_page.read_records(yahoo)
    # The players of every fantasy team (#291): the rostered list and your team page, with no extra Yahoo read.
    # With no rostered list (a failed read or --no-publish), the file of the last good read stays.
    team_rosters.save(owners, data.roster, cfg["adds"]["team"], data.team_name, owners_read_at)
    if read:
        weights = matchup_weights(data.matchup, cfg, len(window) / len(data.week.days))
        with step("absence read"):
            absences = read_absences(today, cfg)
        with step("value options"):
            options = with_rests(
                with_trends(value_options(free_agents, cfg, recent, scale), trends), rests, nights, chance
            )
            options = mark_role_ups(options, absences)
        games_next, weight = next_week_games(sched, data.week), cfg["adds"].get("next_week_weight", 0.0)
        # Light nights: a start on a day with few NBA games counts [quality_games] light_night_weight in the score.
        quality = cfg["quality_games"]
        light = light_nights(games, quality["max_games_per_day"])
        light_kw = {"light": light, "light_weight": quality.get("light_night_weight", 1.0)}
        with step("team plan", search=True):
            plan = team_plan(
                days, games, spots, data.adds.left, slots, next_week=games_next, next_weight=weight, **light_kw
            )
            # The Skyline ladder (#236): the same search with 1 to 4 adds. Its work counts in this step.
            ladder = ladder_plans(
                days,
                games,
                spots,
                data.adds.left,
                slots,
                cfg,
                next_week=games_next,
                next_weight=weight,
                full=plan,
                **light_kw,
            )
        season = season_values(lines, [o for o in options if not o.player.on_waivers], cfg)
        warnings = value_warnings(options, plan.adds, data.roster, spots, cfg, season_ranks(season))
        with step("win chance"):
            # The Playoff win % and This week win % columns (#294): each free agent with his best drop.
            chances, chance_note = read_chances(
                cfg,
                data.roster,
                [o.player for o in options if not o.player.on_waivers],
                season.ranks(),
                sched,
                window,
                games,
                data.matchup,
                team_rosters.read(),
                today,
            )
    cache_text = pages.line()
    record = save_week(data.week, today, plan, spots)
    week_games = {d: len(teams) // 2 for d, teams in team_games(sched, data.week.days).items()}
    with step("role read"):
        roles = read_roles([o.player for o in options], cfg, today)
    run = PlanningRun(
        cfg=cfg,
        today=today,
        data=data,
        days=days,
        games=games,
        nights=nights,
        spots=spots,
        ranking=ranking,
        read=read,
        options=options,
        replacement=replacement_value([o for o in options if not o.player.on_waivers]),
        chances=chances,
        chance_note=chance_note,
        spots_by=spots_by,
        weights=weights,
        warnings=warnings,
        plan=plan,
        record=record,
        week_games=week_games,
        roles=roles,
        next_days=early_days,
        next_games=early_games,
        recent_skip=skip_line,
        market=market_text,
        cache=cache_text,
        season=season,
        skyline=skyline_weeks(sched, data.week, cfg),
        ladder=ladder,
        luck=read_luck_rows(cfg),
    )
    roster = None
    if publish:
        # Before the plan page, so that the Run time table of the plan page has this step.
        with step("roster page"):
            roster = build_roster(data, cfg, sched, today, season)
    with step("page write and publish"):
        # The Run time table shows the steps that ended before the page write.
        text = page.render(replace(run, timings=tuple(timings.steps)))
        free_agents = page.write_free_agents(page.render_free_agents(run))
        players = playoffs = league = luck = None
        if owners is not None:
            # The Val of the Players page is the Val of the Free agents page: the same Season value (#222).
            team = cfg["adds"]["team"]
            players = players_page.write_site(owners, team, cfg, today, run.options, run.replacement, scale, season)
            # The Playoffs page takes its pool from the player file of the Players page (#214).
            playoff_days = roster_page.playoff_days(sched, cfg)
            playoffs = playoffs_page.write_site(players[1][0], playoff_days, cfg)
            # The League page takes the same pool and the records of the standings (#218).
            league = league_page.write_site(players[1][0], playoff_days, cfg, standings)
            # The Luck page takes the owners from the same player file (#254).
            luck = luck_page.write_site(players[1][0], cfg)
        publish_page(
            page.write(text), plan_lines(run), cfg, publish, roster, free_agents, players, playoffs, league, luck
        )
    print_summary(run)


if __name__ == "__main__":
    use_utf8_output()
    parser = argparse.ArgumentParser(description="Plan the adds of the current fantasy week.")
    parser.add_argument("--no-publish", action="store_true", help="Write the plan page, but do not publish it.")
    parser.add_argument(
        "--no-cache", action="store_true", help="Read each page from Yahoo, and write it over the cached page."
    )
    args = parser.parse_args()
    main(publish=not args.no_publish, cache=not args.no_cache)
