from django.shortcuts import render

from catalog import find_by_id
from storage import load_catalog


def request_list(request):
    _, _, _, requests = load_catalog()
    return render(request, "wanted/list.html", {"requests": requests})


def request_detail(request, pk):
    _, _, _, requests = load_catalog()
    try:
        record = find_by_id(requests, pk)
    except ValueError:
        return render(
            request, "404.html", {"message": "Запрос не найден"}, status=404
        )
    return render(request, "wanted/detail.html", {"record": record})
