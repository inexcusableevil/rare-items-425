from html import escape

from django.urls import reverse

from catalog import find_by_id
from homepage.views import page
from storage import load_catalog


def request_list(request):
    _, _, _, requests = load_catalog()
    entries = []
    for record in requests:
        url = reverse("wanted:detail", args=[record.id])
        status = "Активен" if record.status == "active" else "Отменён"
        entries.append(
            '<li class="list-group-item">'
            f'<a href="{url}">{escape(record.query)}</a>'
            f" · {escape(str(record.user))} · {status}</li>"
        )
    content = (
        '<ul class="list-group">' + "".join(entries) + "</ul>"
        if entries else "<p>Сохранённых запросов нет.</p>"
    )
    return page("Поисковые запросы", content)


def request_detail(request, pk):
    _, _, _, requests = load_catalog()
    back = reverse("wanted:list")
    try:
        record = find_by_id(requests, pk)
    except ValueError:
        return page(
            "Запрос не найден", f'<a href="{back}">К запросам</a>', status=404
        )
    price = f"{record.max_price} ₽" if record.max_price else "Без ограничения"
    category = record.category or "Все категории"
    status = "Активен" if record.status == "active" else "Отменён"
    return page(
        record.query,
        f"<p>Пользователь: {escape(str(record.user))}</p>"
        f"<p>Категория: {escape(str(category))}</p>"
        f"<p>Максимальная цена: {price}</p>"
        f"<p>{status} · {record.created_on:%d.%m.%Y}</p>"
        f'<a href="{back}">К запросам</a>',
    )
