from contextlib import closing
from datetime import date
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction

from db.sqlite_store import SOURCE_DB, connect
from items.models import Category, Item
from items.slugs import make_item_slug
from users.models import User
from wanted.models import SearchRequest

TABLES = (
    ("categories", Category),
    ("users", User),
    ("items", Item),
    ("requests", SearchRequest),
)


class Command(BaseCommand):
    help = "Переносит данные из SQLite ПР7, сохраняя номера и связи."

    def add_arguments(self, parser):
        parser.add_argument("--source", type=Path, default=SOURCE_DB)

    def handle(self, *args, **options):
        source = options["source"]
        if not source.is_file():
            raise CommandError("Создайте базу ПР7: python -m db.import_json")
        summary = []
        try:
            with closing(connect(source)) as connection, transaction.atomic():
                connection.execute("BEGIN")
                for table, model in TABLES:
                    count = 0
                    for row in connection.execute(
                        f"SELECT * FROM {table} ORDER BY id"
                    ):
                        values = dict(row)
                        pk = values.pop("id")
                        if table == "requests":
                            values["created_on"] = date.fromisoformat(
                                values["created_on"]
                            )
                        defaults = values
                        if model is User:
                            defaults = {
                                **values, "username": f"collector-{pk}",
                                "password": "!legacy-account-without-password",
                            }
                        if model is Item:
                            defaults = {
                                **values,
                                "slug": make_item_slug(values["title"], pk),
                            }
                        obj, created = model.objects.get_or_create(
                            pk=pk, defaults=defaults
                        )
                        if not created and any(
                            getattr(obj, field) != value
                            for field, value in values.items()
                        ):
                            raise CommandError(
                                f"Конфликт данных: {table}, запись №{pk}."
                            )
                        count += 1
                    summary.append(f"{table}: {count}")
        except IntegrityError as error:
            raise CommandError(f"Нарушена целостность: {error}") from error

        self.stdout.write(self.style.SUCCESS(", ".join(summary)))
