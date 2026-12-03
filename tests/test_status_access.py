from types import SimpleNamespace
from unittest import mock

from django.test import RequestFactory, SimpleTestCase, override_settings

from training import views

TRAININGS = [SimpleNamespace(email="Trainer@Example.org")]


class StatusAccessTestCase(SimpleTestCase):
    def setUp(self):
        self.request = RequestFactory().get("/join-training/abc/status/")

    def can_view(self, email):
        with mock.patch.object(views, "authenticated_email", return_value=email):
            return views._can_view_status(self.request, TRAININGS)

    def test_not_logged_in(self):
        self.assertFalse(self.can_view(None))

    def test_trainer(self):
        self.assertTrue(self.can_view("trainer@example.org"))

    def test_other_user(self):
        self.assertFalse(self.can_view("student@example.org"))

    @override_settings(TIAAS_STATUS_ADMIN_EMAILS=["Admin@Example.org"])
    def test_admin(self):
        self.assertTrue(self.can_view("admin@example.org"))

    @override_settings(TIAAS_STATUS_REQUIRE_LOGIN=True)
    def test_status_page_refused_without_login(self):
        response = views.status(self.request, "abc")
        self.assertEqual(response.status_code, 403)
