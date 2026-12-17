# bluesky

The Bluesky tool. It makes the weekly Schedule Skyline post and posts it. The guide is [docs/bluesky/README.md](../../../docs/bluesky/README.md).

## Contents

| Entry | Purpose |
| --- | --- |
| [`__init__.py`](__init__.py) | Marks the bluesky subpackage. |
| [`__main__.py`](__main__.py) | The command `python -m fantasyhoops.bluesky`: writes the post files. |
| [`post.py`](post.py) | Makes the post files: 2 PNGs, the post text and the alt texts. |
| [`send.py`](send.py) | The weekly job: makes the post, then posts it or does a dry run. |
