# Tietoturvaprojekti
Practice project for Helsinki University course Cybersecurity base
## Installation

Requires Python 3.12 or newer.

Make a virtual environment if you don't want dependencies to mess with each other.
With linux:

python3 -m venv .venv
source .venv/bin/activate

### DEPENDENCIES
```
python -m pip install --upgrade pip
python -m pip install django
```
### RUN
```
python init_db.py
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in a browser.
