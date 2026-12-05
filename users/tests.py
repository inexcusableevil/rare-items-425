import re
from email import policy
from email.parser import BytesParser
from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth.models import Group, Permission
from django.contrib.auth.tokens import default_token_generator
from django.test import Client, TestCase
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from wanted.models import SearchRequest
from .models import User

PASSWORD = "Atlas-collection-926!"
NEW_PASSWORD = "New-collection-638!"


class UserSubsystemTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(
            username="anna", name="Анна", email="anna@example.test",
            password=PASSWORD,
        )
        cls.other = User.objects.create_user(
            username="boris", name="Борис", email="boris@example.test",
            password=PASSWORD,
        )
        cls.record = SearchRequest.objects.create(
            query="Атлас Анны", user=cls.owner,
        )
        cls.other_record = SearchRequest.objects.create(
            query="Карта Бориса", user=cls.other,
        )
        cls.group = Group.objects.create(name="Менеджеры запросов")
        cls.group.permissions.set(Permission.objects.filter(
            content_type__app_label="wanted",
            codename__in=("view_searchrequest", "change_searchrequest",
                          "cancel_searchrequest"),
        ))

    def test_anonymous_access_redirects_and_preserves_next(self):
        for name, args in (
            ("wanted:list", []), ("wanted:detail", [self.record.pk]),
            ("wanted:create", []), ("wanted:edit", [self.record.pk]),
            ("users:profile", []), ("users:password_change", []),
            ("items:create", []),
        ):
            with self.subTest(name=name):
                url = reverse(name, args=args)
                result = self.client.get(url)
                self.assertEqual(result.status_code, 302)
                self.assertIn("next=", result.url)
                self.assertIn(reverse("users:login"), result.url)
        self.assertEqual(self.client.post(reverse(
            "wanted:cancel", args=[self.record.pk])).status_code, 302)

    def test_login_logout_and_no_unsafe_get(self):
        login = reverse("users:login")
        self.assertEqual(self.client.get(login).context["site_name"],
                         "Редкие предметы")
        bad = self.client.post(login, {"username": "anna", "password": "bad"})
        self.assertContains(bad, "Вход")
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertRedirects(self.client.post(login, {
            "username": "anna", "password": PASSWORD,
        }), reverse("homepage:index"))
        self.assertContains(self.client.get(reverse("homepage:index")), "Анна")
        self.assertEqual(self.client.get(
            reverse("users:logout")).status_code, 405)
        self.assertRedirects(self.client.post(
            reverse("users:logout")), reverse("homepage:index"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_registration_hashes_password_and_does_not_grant_privileges(self):
        result = self.client.post(reverse("users:register"), {
            "username": "leonid", "name": "Леонид",
            "email": "LEONID@example.test", "password1": PASSWORD,
            "password2": PASSWORD, "is_staff": "on", "is_superuser": "on",
        })
        self.assertRedirects(result, reverse("users:register_done"))
        user = User.objects.get(username="leonid")
        self.assertTrue(user.check_password(PASSWORD))
        self.assertNotEqual(user.password, PASSWORD)
        self.assertEqual(user.email, "leonid@example.test")
        self.assertFalse(user.is_staff or user.is_superuser)

    def test_registration_rejects_invalid_fields(self):
        result = self.client.post(reverse("users:register"), {
            "username": "new", "name": "А", "email": "ANNA@example.test",
            "password1": "123", "password2": "456",
        })
        for field in ("email", "name", "password2"):
            self.assertTrue(result.context["form"].has_error(field))
        self.assertEqual(User.objects.count(), 2)

    def test_profile_changes_only_own_name_and_email(self):
        self.client.force_login(self.owner)
        result = self.client.post(reverse("users:profile"), {
            "name": "Анна Иванова", "email": "updated@example.test",
            "username": "hacker", "id": self.other.pk, "is_staff": "on",
        })
        self.assertRedirects(result, reverse("users:profile"))
        self.owner.refresh_from_db()
        self.other.refresh_from_db()
        self.assertEqual(self.owner.name, "Анна Иванова")
        self.assertEqual(self.owner.username, "anna")
        self.assertFalse(self.owner.is_staff)
        self.assertEqual(self.other.name, "Борис")
        result = self.client.post(reverse("users:profile"), {
            "name": "Анна", "email": "BORIS@example.test",
        })
        self.assertTrue(result.context["form"].has_error("email"))

    def test_password_change_checks_old_password_and_preserves_session(self):
        self.client.force_login(self.owner)
        url = reverse("users:password_change")
        data = {"old_password": "wrong", "new_password1": NEW_PASSWORD,
                "new_password2": NEW_PASSWORD}
        self.assertTrue(self.client.post(url, data).context[
            "form"].has_error("old_password"))
        data["old_password"] = PASSWORD
        self.assertRedirects(self.client.post(url, data), reverse(
            "users:password_change_done"))
        self.owner.refresh_from_db()
        self.assertTrue(self.owner.check_password(NEW_PASSWORD))
        self.assertEqual(self.client.get(
            reverse("users:profile")).status_code, 200)

    def test_reset_file_email_and_one_time_token(self):
        with TemporaryDirectory() as folder, self.settings(
            EMAIL_BACKEND="django.core.mail.backends.filebased.EmailBackend",
            EMAIL_FILE_PATH=folder,
        ):
            result = self.client.post(reverse("users:password_reset"), {
                "email": self.owner.email,
            })
            self.assertRedirects(result, reverse("users:password_reset_done"))
            files = list(Path(folder).glob("*.log"))
            self.assertEqual(len(files), 1)
            email = BytesParser(policy=policy.default).parsebytes(
                files[0].read_bytes())
            body = email.get_content()
            self.assertIn("Восстановление", str(email["Subject"]))
            path = re.search(r"http://[^/]+(/users/reset/[^\s]+)", body)[1]
            self.assertEqual(self.client.get(path).status_code, 302)
            form_url = self.client.get(path).url
            result = self.client.post(form_url, {
                "new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD,
            })
            self.assertRedirects(
                result, reverse("users:password_reset_complete"))
            self.owner.refresh_from_db()
            self.assertTrue(self.owner.check_password(NEW_PASSWORD))
            # Повторное использование токена запрещено даже в новом сеансе.
            self.assertContains(Client().get(path), "Ссылка недействительна")

    def test_reset_invalid_token_and_unknown_email(self):
        uid = urlsafe_base64_encode(force_bytes(self.owner.pk))
        url = reverse("users:password_reset_confirm", args=[uid, "bad-token"])
        self.assertContains(self.client.get(url), "Ссылка недействительна")
        self.assertRedirects(self.client.post(
            reverse("users:password_reset"), {
                "email": "missing@example.test",
            }), reverse("users:password_reset_done"))
        self.assertTrue(default_token_generator.make_token(self.owner))

    def test_owner_scope_and_forged_filter_parameters(self):
        self.client.force_login(self.other)
        response = self.client.get(reverse("wanted:list"), {
            "user": self.owner.pk,
        })
        self.assertContains(response, self.other_record.query)
        self.assertNotContains(response, self.record.query)
        self.assertNotIn("user", response.context["form"].fields)
        for name in ("wanted:detail", "wanted:edit"):
            self.assertEqual(self.client.get(reverse(
                name, args=[self.record.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("wanted:edit", args=[
            self.record.pk]), {"query": "Hacked"}).status_code, 404)
        self.assertEqual(self.client.post(reverse("wanted:cancel", args=[
            self.record.pk])).status_code, 404)
        self.record.refresh_from_db()
        self.assertEqual(self.record.query, "Атлас Анны")
        self.assertEqual(self.record.status, SearchRequest.Status.ACTIVE)

    def test_group_permissions_allow_manager_and_revocation_takes_effect(self):
        self.other.groups.add(self.group)
        self.client.force_login(self.other)
        self.assertContains(self.client.get(reverse("homepage:index")),
                            "Менеджер")
        self.assertEqual(self.client.get(
            self.record.get_absolute_url()).status_code, 200)
        self.assertEqual(self.client.post(reverse("wanted:edit", args=[
            self.record.pk]), {
                "query": "Обновлено менеджером"}).status_code, 302)
        self.assertEqual(self.client.post(reverse("wanted:cancel", args=[
            self.record.pk])).status_code, 302)
        self.record.refresh_from_db()
        self.assertEqual(self.record.status, SearchRequest.Status.CANCELLED)
        self.assertEqual(self.record.user_id, self.owner.pk)
        self.other.groups.remove(self.group)
        self.assertEqual(self.client.get(
            self.record.get_absolute_url()).status_code, 404)
        self.assertNotContains(self.client.get(reverse("homepage:index")),
                               "Менеджер")

    def test_individual_permissions_can_be_added_and_removed(self):
        permission = Permission.objects.get(
            content_type__app_label="wanted", codename="view_searchrequest",
        )
        self.other.user_permissions.add(permission)
        self.assertTrue(User.objects.get(pk=self.other.pk).has_perm(
            "wanted.view_searchrequest"))
        self.other.user_permissions.remove(permission)
        self.assertFalse(User.objects.get(pk=self.other.pk).has_perm(
            "wanted.view_searchrequest"))

    def test_view_permission_does_not_grant_change_or_cancel(self):
        self.other.user_permissions.add(Permission.objects.get(
            content_type__app_label="wanted", codename="view_searchrequest"))
        self.client.force_login(self.other)
        response = self.client.get(self.record.get_absolute_url())
        self.assertContains(response, self.record.query)
        self.assertNotContains(response, "Редактировать")
        for action in ("edit", "cancel"):
            self.assertEqual(self.client.post(reverse(
                "wanted:" + action, args=[self.record.pk])).status_code, 404)

    def test_mutation_requires_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.owner)
        for name, args in (
            ("wanted:create", []), ("wanted:cancel", [self.record.pk]),
            ("users:logout", []), ("users:profile", []),
        ):
            self.assertEqual(client.post(
                reverse(name, args=args), {}).status_code, 403)
