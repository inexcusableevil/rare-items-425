"""Non-destructive transfer from the PR11 database to a new schema."""
import sqlite3
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from items.models import Category, Item
from users.models import User
from wanted.models import SearchRequest


class Command(BaseCommand):
    help = "Переносит ПР11 в пустую базу ПР13–14, сохраняя источник."

    def add_arguments(self, parser):
        parser.add_argument("source", type=Path)

    @transaction.atomic
    def handle(self, *args, **options):
        source = options["source"].resolve()
        if not source.is_file():
            raise CommandError("База-источник не найдена.")
        models = (User, Category, Item, SearchRequest)
        if any(model.objects.exists() for model in models):
            raise CommandError("Перенос разрешён только в пустую базу.")
        connection = sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)
        connection.row_factory = sqlite3.Row
        try:
            for table, model in (
                ("users_user", User), ("items_category", Category),
                ("items_item", Item), ("wanted_searchrequest", SearchRequest),
            ):
                rows = connection.execute(f"SELECT * FROM {table}").fetchall()
                for row in rows:
                    values = dict(row)
                    if model is User:
                        values.update(username=f"collector-{values['id']}")
                        obj = User(**values)
                        obj.set_unusable_password()
                        obj.save()
                    else:
                        values.pop("is_budget", None)  # GeneratedField.
                        model.objects.create(**values)
                self.stdout.write(f"{table}: {len(rows)}")
        finally:
            connection.close()
