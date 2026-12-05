from datetime import date

from django.test import TestCase
from django.urls import reverse

from items.models import Category, Item
from users.models import User

from .models import SearchRequest


class CatalogAndRequestsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Книги")
        cls.user = User.objects.create(
            username="anna", name="Анна", email="anna@example.test"
        )
        cls.item = Item.objects.create(
            title="Атлас звёздного неба", description="Карты",
            price=7500, category=cls.category,
        )
        cls.search_request = SearchRequest.objects.create(
            query="Атлас звёздного неба", user=cls.user, category=cls.category,
            max_price=7500, created_on=date(2026, 10, 1),
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_item_search_supports_cyrillic_and_includes_budget_boundary(self):
        url = reverse("items:search")
        criteria = {"q": "АТЛАС", "category": self.category.pk}
        response = self.client.get(url, {**criteria, "max_price": 7500})
        self.assertContains(response, self.item.title)
        response = self.client.get(url, {**criteria, "max_price": 7499})
        self.assertContains(response, "Подходящих предметов нет")

    def test_request_filters_and_pagination_keep_the_same_criteria(self):
        for n in range(6):
            SearchRequest.objects.create(
                query=f"Книга {n}", user=self.user, category=self.category,
                created_on=date(2026, 10, 1),
            )
        response = self.client.get(reverse("wanted:list"), {
            "user": self.user.pk, "category": self.category.pk,
            "created_on": "2026-10-01", "ordering": "old", "page": 2,
        })
        self.assertEqual(response.context["page_obj"].number, 2)
        self.assertEqual(response.context["page_obj"].paginator.count, 7)
        self.assertContains(response, f"user={self.user.pk}")
        self.assertContains(response, "ordering=old")
        self.assertNotContains(response, self.search_request.query)

    def test_invalid_filters_show_message(self):
        response = self.client.get(
            reverse("wanted:list"), {"created_on": "invalid"}
        )
        self.assertContains(response, "Укажите дату")

    def test_not_found_pages_return_404(self):
        self.assertContains(
            self.client.get(reverse("items:detail", args=[999])),
            "Предмет не найден", status_code=404,
        )
        self.assertContains(
            self.client.get(reverse("wanted:detail", args=[999])),
            "Запрос не найден", status_code=404,
        )

    def test_statistics_include_categories_without_items(self):
        Category.objects.create(name="Оптика")
        response = self.client.get(reverse("wanted:statistics"))
        self.assertContains(response, "Оптика — 0")
        self.assertContains(response, "Активных запросов <strong>1</strong>")

    def test_slug_redirect_and_generated_budget_classification(self):
        self.assertTrue(self.item.slug.isascii())
        self.assertRedirects(
            self.client.get(reverse("items:detail", args=[self.item.pk])),
            self.item.get_absolute_url(), status_code=301,
        )
        self.assertFalse(self.item.is_budget)
        Item.objects.filter(pk=self.item.pk).update(price=5000)
        self.item.refresh_from_db()
        self.assertTrue(self.item.is_budget)

    def test_search_request_list_eager_loads_related_rows(self):
        for n in range(4):
            SearchRequest.objects.create(
                query=f"Дополнительный запрос {n}", user=self.user,
                category=self.category,
            )
        with self.assertNumQueries(6):
            self.client.get(reverse("wanted:list"))

    def test_request_crud_and_relationships(self):
        record = SearchRequest.objects.get(pk=self.search_request.pk)
        self.assertEqual(record.user, self.user)
        self.assertEqual(record.category, self.category)
        self.assertIn(record, self.user.search_requests.all())
        SearchRequest.objects.filter(pk=record.pk).update(
            status=SearchRequest.Status.CANCELLED
        )
        record.refresh_from_db()
        self.assertEqual(record.status, SearchRequest.Status.CANCELLED)
        record.delete()
        self.assertFalse(SearchRequest.objects.filter(query=record.query))


class AdministrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth import get_user_model

        cls.admin = get_user_model().objects.create_superuser(username="staff")
        cls.user = User.objects.create(
            username="anna", name="Анна", email="anna@example.test"
        )
        cls.category = Category.objects.create(name="Книги")
        Item.objects.create(
            title="Атлас звёздного неба", price=7500, category=cls.category
        )
        cls.search_request = SearchRequest.objects.create(
            query="Атлас", category=cls.category, user=cls.user
        )
        SearchRequest.objects.create(
            query="Карта", user=cls.user, status=SearchRequest.Status.CANCELLED
        )

    def setUp(self):
        self.client.force_login(self.admin)

    def test_admin_localization_search_and_status_filter(self):
        self.assertContains(
            self.client.get(reverse("admin:index")), "Коллекционеры"
        )
        result = self.client.get(
            reverse("admin:items_item_changelist"), {"q": "АТЛАС"}
        )
        self.assertContains(result, "Атлас звёздного неба")
        result = self.client.get(reverse(
            "admin:wanted_searchrequest_changelist"
        ), {"q": "АННА", "status__exact": "active"})
        self.assertContains(result, "Атлас")
        self.assertNotContains(result, "Карта")

    def test_related_requests_are_visible_for_the_author_and_category(self):
        for name, pk in (
            ("admin:users_user_change", self.user.pk),
            ("admin:items_category_change", self.category.pk),
        ):
            response = self.client.get(reverse(name, args=[pk]))
            self.assertContains(response, "Атлас")
            self.assertContains(response, "Поисковые запросы")


class RequestFormTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create(
            username="anna", name="Анна", email="anna@example.test"
        )
        cls.other_user = User.objects.create(
            username="irina", name="Ирина", email="irina@example.test"
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_create_edit_cancel_and_repeat_request(self):
        create_url = reverse("wanted:create")
        data = {"query": "Атлас", "user": self.user.pk, "max_price": 7500}
        created = self.client.post(create_url, data)
        record = SearchRequest.objects.get(query="Атлас")
        detail = reverse("wanted:detail", args=[record.pk])
        self.assertRedirects(created, detail)
        edit = reverse("wanted:edit", args=[record.pk])
        result = self.client.post(edit, {
            **data, "query": "Атлас", "max_price": 9000,
            "user": self.other_user.pk, "status": "cancelled",
        })
        self.assertRedirects(result, detail)
        record.refresh_from_db()
        self.assertEqual(record.max_price, 9000)
        self.assertEqual(record.status, SearchRequest.Status.ACTIVE)
        self.assertEqual(record.user, self.user)
        self.assertRedirects(self.client.post(edit, {
            **data, "max_price": 9000,
        }), detail)

        cancel = reverse("wanted:cancel", args=[record.pk])
        self.assertEqual(self.client.get(cancel).status_code, 405)
        self.assertRedirects(self.client.post(cancel), detail)
        record.refresh_from_db()
        self.assertEqual(record.status, SearchRequest.Status.CANCELLED)
        self.assertEqual(SearchRequest.objects.active().count(), 0)
        self.assertRedirects(self.client.post(edit, {
            **data, "query": "Атлас", "max_price": 9000, "status": "active",
        }), detail)
        record.refresh_from_db()
        self.assertEqual(record.status, SearchRequest.Status.CANCELLED)
        repeat = self.client.post(create_url, {**data, "max_price": 9000})
        self.assertEqual(repeat.status_code, 302)
        self.assertEqual(SearchRequest.objects.active().count(), 1)

    def test_rejects_invalid_and_duplicate_requests(self):
        url = reverse("wanted:create")
        invalid = self.client.post(url, {
            "query": " ", "user": self.user.pk, "max_price": -4,
        })
        self.assertTrue(invalid.context["form"].has_error("query", "required"))
        self.assertTrue(invalid.context["form"].has_error("max_price"))
        self.assertEqual(SearchRequest.objects.count(), 0)
        SearchRequest.objects.create(query="Атлас", user=self.user)
        repeat = self.client.post(url, {
            "query": "  АТЛАС  ", "user": self.user.pk,
        })
        self.assertContains(repeat, SearchRequest.DUPLICATE_MESSAGE)
        self.assertEqual(SearchRequest.objects.count(), 1)

    def test_edit_missing_request_returns_404_and_post_requires_csrf(self):
        from django.test import Client

        self.assertEqual(self.client.get(
            reverse("wanted:edit", args=[999])
        ).status_code, 404)
        client = Client(enforce_csrf_checks=True)
        response = client.post(reverse("wanted:create"), {
            "query": "Атлас", "user": self.user.pk,
        })
        self.assertEqual(response.status_code, 403)

    def test_database_enforces_uniqueness_for_active_requests(self):
        from django.db import IntegrityError, transaction

        SearchRequest.objects.create(query="Атлас", user=self.user)
        with self.assertRaises(IntegrityError), transaction.atomic():
            SearchRequest.objects.create(query="АТЛАС", user=self.user)


class ClassBasedViewTests(TestCase):
    setUpTestData = classmethod(
        CatalogAndRequestsTests.setUpTestData.__func__
    )

    def setUp(self):
        self.client.force_login(self.user)

    def test_generic_classes_titles_and_isolated_context(self):
        from django.urls import resolve
        from django.views.generic import (
            CreateView, DetailView, ListView, TemplateView, UpdateView,
        )
        for name, base, args in (
            ("homepage:index", TemplateView, []),
            ("wanted:list", ListView, []),
            ("wanted:detail", DetailView, [self.search_request.pk]),
            ("wanted:create", CreateView, []),
            ("wanted:edit", UpdateView, [self.search_request.pk]),
        ):
            url = reverse(name, args=args)
            self.assertTrue(issubclass(resolve(url).func.view_class, base))
            response = self.client.get(url)
            self.assertContains(response, response.context["title"])
        response = self.client.get(reverse("wanted:list"))
        self.assertEqual(
            response.context["title"], "Активные поисковые запросы"
        )

    def test_cancelled_requests_are_kept_but_excluded_from_list(self):
        self.search_request.cancel()
        self.assertTrue(SearchRequest.objects.filter(
            pk=self.search_request.pk).exists())
        response = self.client.get(reverse("wanted:list"))
        self.assertNotContains(response, self.search_request.query)
        self.assertEqual(self.client.get(
            self.search_request.get_absolute_url()).status_code, 200)

    def test_owner_is_taken_from_session_before_duplicate_validation(self):
        self.client.post(reverse("wanted:create"), {
            "query": "Старинный глобус", "user": 9999,
        })
        self.assertEqual(SearchRequest.objects.get(
            query="Старинный глобус").user_id, self.user.pk)
        repeat = self.client.post(reverse("wanted:create"), {
            "query": "СТАРИННЫЙ ГЛОБУС", "user": 9999,
        })
        self.assertContains(repeat, SearchRequest.DUPLICATE_MESSAGE)

    def test_pagination_bad_page_and_unknown_object(self):
        self.assertEqual(self.client.get(
            reverse("wanted:list"), {"page": "wrong"}).status_code, 404)
        self.assertEqual(self.client.get(
            reverse("wanted:detail", args=[999])).status_code, 404)
