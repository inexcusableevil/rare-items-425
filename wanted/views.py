from datetime import date

from django.shortcuts import render

from db.sqlite_store import select


def parse_date(record):
    record["created_on"] = date.fromisoformat(record["created_on"])
    return record


def request_list(request):
    records = [parse_date(record) for record in select("requests")]
    return render(request, "wanted/list.html", {"requests": records})


def request_detail(request, pk):
    rows = select("request", id=pk)
    if not rows:
        return render(
            request, "404.html", {"message": "Запрос не найден"}, status=404
        )
    context = {"record": parse_date(rows[0])}
    return render(request, "wanted/detail.html", context)


def statistics(request):
    totals = {
        "items": select("item_count")[0]["total"],
        "requests": select("request_count")[0]["total"],
    }
    return render(request, "wanted/statistics.html", {
        "totals": totals, "categories": select("category_counts"),
        "statuses": select("status_counts"),
        "prices": select("price_range")[0],
    })
