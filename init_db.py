import os
import sqlite3
from contextlib import closing
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "src.settings")

import django

django.setup()

from django.conf import settings
from django.core.management import call_command


DATABASE_PATH = Path(settings.DATABASES["default"]["NAME"])


def main():
    call_command("migrate", interactive=False, verbosity=0)

    with closing(sqlite3.connect(DATABASE_PATH)) as database:
        database.execute("PRAGMA foreign_keys = ON")
        with database:
            database.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password TEXT NOT NULL
                )
                """
            )
            database.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(id),
                    content TEXT NOT NULL
                )
                """
            )

    print(f"Database ready to go at {DATABASE_PATH}")


if __name__ == "__main__":
    main()
