import secrets
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from items.models import Category
from users.models import User
from wanted.models import SearchRequest


class Command(BaseCommand):
    help = "Создаёт учебные аккаунты, не меняя существующие данные и пароли."

    def add_arguments(self, parser):
        parser.add_argument("--credentials", type=Path, required=True)

    @transaction.atomic
    def handle(self, *args, **options):
        target = options["credentials"]
        if target.exists():
            raise CommandError("Файл паролей уже существует; он не изменён.")
        if User.objects.filter(username__in=(
            "demo_manager", "demo_collector", "demo_admin",
        )).exists():
            raise CommandError("Учебные аккаунты уже существуют.")
        lines = ["Учебные аккаунты для локального показа ПР14 (не для Git):"]
        for username, name, admin in (
            ("demo_manager", "Менеджер запросов", False),
            ("demo_collector", "Коллекционер Борис", False),
            ("demo_admin", "Администратор", True),
        ):
            password = secrets.token_urlsafe(16)
            user = User.objects.create_user(
                username=username, name=name,
                email=f"{username}@example.test", password=password,
                is_staff=admin, is_superuser=admin,
            )
            lines.append(f"{username}: {password}")
            if not admin:
                for number in range(1, 8):
                    SearchRequest.objects.create(
                        user=user, query=f"Учебный поиск {username} №{number}",
                        category=Category.objects.first(), max_price=10000,
                    )
        with target.open("x") as output:
            output.write("\n".join(lines) + "\n")
        target.chmod(0o600)
        self.stdout.write(f"Учётные данные сохранены: {target}")
