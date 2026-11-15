from html import escape

from django.urls import reverse

from catalog import find_by_id, search_items
from homepage.views import page
from storage import load_catalog


def item_list(request):
    _, _, items, _ = load_catalog()
    cards = []
    for item in search_items(items, ""):
        url = reverse("items:detail", args=[item.id])
        cards.append(
            '<article class="col"><div class="card h-100">'
            '<div class="card-body">'
            f'<p>{escape(str(item.category))}</p>'
            f'<h2 class="h5"><a href="{url}">{escape(item.title)}</a></h2>'
            f'<p>{item.price} ₽</p></div></div></article>'
        )
    content = (
        '<div class="row row-cols-1 row-cols-sm-2 row-cols-lg-3 g-3">'
        + "".join(cards) + "</div>"
        if cards else "<p>Каталог пуст.</p>"
    )
    return page("Каталог", content)


def item_detail(request, pk):
    _, _, items, _ = load_catalog()
    back = reverse("items:list")
    try:
        item = find_by_id(items, pk)
    except ValueError:
        return page(
            "Предмет не найден", f'<a href="{back}">К каталогу</a>', status=404
        )
    return page(
        item.title,
        f"<p>{escape(str(item.category))} · {item.price} ₽</p>"
        f"<p>{escape(item.description)}</p>"
        f'<a href="{back}">К каталогу</a>',
    )
