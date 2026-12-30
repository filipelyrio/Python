# LyrioFlix course library

Local Django exercise for Python 3.12. Start in this directory using a fresh virtual environment and a POSIX shell.

```sh
python -m pip install -r requirements.txt
export DJANGO_SECRET_KEY="$(python -c 'import secrets;print(secrets.token_urlsafe(48))')"
python manage.py migrate && python manage.py test && python manage.py runserver
```

Open http://127.0.0.1:8000/ and create an account. To populate the empty library, run `python manage.py createsuperuser` in the same environment and add movies and episodes at /admin/ using media you own.

This version replaces the original Portuguese schema. Do not attach a legacy database. Debug mode and email-based account lookup are for local study only.

## From the original plan to the English edition

The [original study](https://github.com/filipelyrio/Python/tree/fdaaa23/Projeto_Django_LyrioFlix) grouped the requirements into accounts, the film and series catalogue, and search.

| Original feature | English implementation |
| --- | --- |
| Email entry, username, password and profile | Account lookup, registration, sign-in, password changes and owner-only profile updates |
| Featured title, latest additions and popular titles | A featured card and horizontally scrollable shelves with thumbnails |
| Viewing history | Visiting a detail page records the title on the account. The counter measures page views, not playback. |
| Category, description, episodes and video links | Detail page with a first-episode action, numbered episodes and up to three other titles from the same category |
| Search bar | Case-insensitive title search |

The English templates use responsive CSS and local media. The original marketing copy mentioned offline viewing and child profiles, which the application did not implement. The revised landing page describes the functions users can actually try. Third-party artwork, the old database and development secrets are excluded.
