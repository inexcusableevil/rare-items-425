class DataMixin:
    """Общие заголовки и размер страницы для CBV (ПР13)."""
    title_page = None
    paginate_by = 5
    extra_context = None

    def get_mixin_context(self, context, **kwargs):
        if self.title_page:
            context["title"] = self.title_page
        context.update(kwargs)
        return context

    def get_context_data(self, **kwargs):
        # Не изменяем общий словарь класса: контекст свой у каждого запроса.
        return self.get_mixin_context(super().get_context_data(**kwargs))
