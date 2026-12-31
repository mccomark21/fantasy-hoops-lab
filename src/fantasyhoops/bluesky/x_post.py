"""The one-click X post of the Schedule Skyline (#326): make the post files, then open the X composer and the image folder.

The Windows scheduled task of the owner runs this module each Monday (docs/bluesky/README.md). The module makes the
post of the current week with bluesky/post.py. It opens the X composer in the default browser with the post text.
It also opens the folder of the 2 images. It posts nothing and it does not control the X website: the owner adds the
images and selects Post.

The module writes data/rosters.csv and data/schedule.csv with fetch/espn.py, and the files of post.py in
output/bluesky/<first day of the week>/:
  skyline.png, ladder.png and post.json
  x-opened.txt - the mark that the command opened the composer for this week
"""

import argparse
import os
import sys
import urllib.parse
import webbrowser
from datetime import date, timedelta

from fantasyhoops.bluesky.post import build, write_post
from fantasyhoops.core import common
from fantasyhoops.core.console import use_utf8_output
from fantasyhoops.core.schedule import read_schedule
from fantasyhoops.fetch import espn

COMPOSER = "https://x.com/intent/post"  # opens the X composer. It fills in the text, but it takes no images.
MARK = "x-opened.txt"  # in the folder of the week. A --scheduled run does nothing when this file is there.
LAST_DAY = 2  # Wednesday. A --scheduled run on a later day does nothing: most of the week is over.
LIMIT = 280  # the X limit of the post text, in characters, for an account without Premium


def this_week_start(today):
    """The Monday of the current week. A late run, for example on a Tuesday, still gives the week of its Monday."""
    return today - timedelta(today.weekday())


def composer_url(text):
    """The address that opens the X composer with text. Raise ValueError if text is over LIMIT."""
    if len(text) > LIMIT:
        raise ValueError(f"The post text has {len(text)} characters. The X limit is {LIMIT}.")
    return f"{COMPOSER}?{urllib.parse.urlencode({'text': text}, quote_via=urllib.parse.quote)}"


def open_folder(folder):
    """Open folder in File Explorer. Only Windows has os.startfile."""
    os.startfile(folder)


def main(argv=None, today=None):
    parser = argparse.ArgumentParser(description="Make the weekly Skyline post and open the X composer. Post nothing.")
    parser.add_argument(
        "--week",
        type=date.fromisoformat,
        help="the Monday of the week, YYYY-MM-DD. Default: the Monday of the current week.",
    )
    parser.add_argument("--no-fetch", action="store_true", help="use data/schedule.csv as it is")
    parser.add_argument(
        "--scheduled",
        action="store_true",
        help="do nothing after Wednesday, or when the command already opened the composer for the week",
    )
    args = parser.parse_args(argv)
    today = today or date.today()
    start = args.week or this_week_start(today)
    folder = common.OUT / "bluesky" / start.isoformat()
    if args.scheduled and (today.weekday() > LAST_DAY or (folder / MARK).exists()):
        print("Nothing to do: it is after Wednesday, or the composer already opened for this week.")
        return
    if not args.no_fetch:
        espn.main()
    try:
        post = build(read_schedule(), start, common.load_config())
        url = composer_url(post["text"])
    except FileNotFoundError as e:
        sys.exit(f"{e}. Run python -m fantasyhoops.fetch.espn first.")
    except ValueError as e:  # MissingDays is a ValueError
        sys.exit(str(e))
    write_post(post, folder)
    open_folder(folder)
    if not webbrowser.open(url):
        sys.exit(f"No browser opened. Open this address: {url}")
    (folder / MARK).write_text(f"{today.isoformat()}\n", encoding="utf-8")
    print(f"Opened the X composer and {folder}. Add skyline.png, then ladder.png. Then select Post.")


if __name__ == "__main__":
    use_utf8_output()
    main()
