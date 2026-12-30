# LyrioFlix course library

Local Django exercise for Python 3.12. Start in this directory using a fresh virtual environment and a POSIX shell.

```sh
python -m pip install -r requirements.txt
export DJANGO_SECRET_KEY="$(python -c 'import secrets;print(secrets.token_urlsafe(48))')"
python manage.py migrate && python manage.py test && python manage.py runserver
```

Open http://127.0.0.1:8000/ and create an account. To populate the empty library, run `python manage.py createsuperuser` in the same environment and add movies and episodes at /admin/ using media you own.

This version replaces the original Portuguese schema. Do not attach a legacy database. Debug mode and email-based account lookup are for local study only.
