from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from .models import Category, Item
from users.models import User


class ItemFormTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Оптика")

    def setUp(self):
        user = User.objects.create_user(
            username="collector", name="Коллекционер", email="c@example.test",
        )
        self.client.force_login(user)

    def test_upload_saves_file_and_renders_media_url(self):
        buffer = BytesIO()
        Image.new("RGB", (12, 12), color="green").save(buffer, format="PNG")
        image = SimpleUploadedFile(
            "test.png", buffer.getvalue(), content_type="image/png"
        )
        with TemporaryDirectory() as media, self.settings(MEDIA_ROOT=media):
            response = self.client.post(reverse("items:create"), {
                "title": "Бинокль", "category": self.category.pk, "price": 2,
                "description": "Полевая оптика", "image": image,
            })
            item = Item.objects.get()
            self.assertRedirects(response, item.get_absolute_url())
            self.assertTrue((Path(media) / item.image.name).is_file())
            self.assertContains(
                self.client.get(item.get_absolute_url()), item.image.url
            )
            self.assertContains(
                self.client.get(reverse("items:search"), {"q": "БИНОКЛЬ"}),
                item.image.url,
            )

    def test_invalid_image_cannot_create_an_item(self):
        broken = SimpleUploadedFile("bad.png", b"not an image", "image/png")
        response = self.client.post(reverse("items:create"), {
            "title": "Часы", "category": self.category.pk, "price": 3,
            "image": broken,
        })
        self.assertTrue(response.context["form"].has_error("image"))
        self.assertEqual(Item.objects.count(), 0)

    def test_photo_is_optional(self):
        response = self.client.post(reverse("items:create"), {
            "title": "Линза", "category": self.category.pk, "price": 5,
        })
        item = Item.objects.get()
        self.assertRedirects(response, item.get_absolute_url())
        self.assertContains(
            self.client.get(item.get_absolute_url()), "Фотография отсутствует."
        )
