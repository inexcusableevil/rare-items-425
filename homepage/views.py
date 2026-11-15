from html import escape

from django.http import HttpResponse
from django.urls import reverse

BOOTSTRAP = (
    "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/"
    "dist/css/bootstrap.min.css"
)


def page(title, content, status=200):
    home = reverse("homepage:index")
    items = reverse("items:list")
    wanted = reverse("wanted:list")
    return HttpResponse(
        f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | Редкие предметы</title>
<link rel="stylesheet" href="{BOOTSTRAP}">
<style>
body {{ background: #f4f3e9; }}
.navbar {{ background: #17362d; }}
</style>
</head>
<body>
<nav class="navbar navbar-dark">
  <div class="container d-flex justify-content-start gap-3 flex-wrap">
    <a class="navbar-brand" href="{home}">Редкие предметы</a>
    <a class="text-white" href="{items}">Каталог</a>
    <a class="text-white" href="{wanted}">Запросы</a>
  </div>
</nav>
<main class="container py-5">
<h1 class="mb-4">{escape(title)}</h1>
{content}
</main>
</body></html>""",
        status=status,
    )


def index(request):
    catalog = reverse("items:list")
    wanted = reverse("wanted:list")
    return page(
        "Сервис поиска редких предметов",
        '<p class="lead">Найдите предмет для коллекции или посмотрите, '
        'что ищут другие коллекционеры.</p>'
        f'<a class="btn btn-success me-2" href="{catalog}">Открыть каталог</a>'
        f'<a class="btn btn-outline-success" href="{wanted}">Запросы</a>',
    )
