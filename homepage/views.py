from django.views.generic import TemplateView

from rarefinder.utils import DataMixin


class HomePageView(DataMixin, TemplateView):
    template_name = "homepage/index.html"
    title_page = "Сервис поиска редких предметов"
