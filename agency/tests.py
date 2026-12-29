from unittest.mock import patch

from django.contrib.staticfiles import finders
from django.core import mail
from django.test import Client, SimpleTestCase, override_settings
from django.urls import reverse
from django.utils.html import escape

from . import content


class LandingTests(SimpleTestCase):
    valid = {"name": "Sam Roy", "website_type": "booking", "phone": "+91 98765 43210",
             "email": "reader@example.org", "details": "Add an appointment calendar."}

    def test_home(self):
        response = self.client.get(reverse("home"))
        self.assertTemplateUsed(response, "home.html")
        for anchor in ("home", "projects", "templates", "contact"):
            self.assertContains(response, f'href="#{anchor}"')
        for _, title, _ in content.SERVICES:
            self.assertContains(response, escape(title))
        for project in content.PROJECTS:
            self.assertContains(response, project["name"])
        for page in content.PAGES:
            self.assertContains(response, page)
        for path in ("site.css", "site.js", "mark.svg", "japan.svg"):
            self.assertTrue(finders.find("agency/" + path))
        self.assertContains(response, 'type="email"')
        self.assertContains(response, "See exactly how it works")

    @patch.object(content, "PROJECTS", [{"name": "Test", "image": "absent.jpg"}])
    def test_missing_media(self):
        response = self.client.get("/")
        self.assertContains(response, "<span>Test</span>")
        self.assertNotContains(response, "absent.jpg")

    def test_project_showcase(self):
        response = self.client.get("/")
        self.assertEqual(len(content.SERVICES), 4)
        self.assertTrue(finders.find("agency/services.png"))
        self.assertContains(response, 'class="story"', count=4)
        for key, title, _ in content.SERVICES:
            self.assertContains(response, f'aria-controls="service-{key}"')
            self.assertContains(response, f'id="service-{key}"')
            self.assertContains(response, f'data-service="{escape(title)}"')

    def test_request(self):
        response = self.client.post("/", self.valid, follow=True)
        self.assertContains(response, "Request received")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [content.EMAIL])
        self.assertEqual(mail.outbox[0].reply_to, ["reader@example.org"])

        for text in ("Sam Roy", "Booking or appointment site", self.valid["phone"], self.valid["details"]):
            self.assertIn(text, mail.outbox[0].body)

    def test_project_fields(self):
        response = self.client.get("/")
        self.assertContains(response, "<form ", count=1)
        self.assertContains(response, 'aria-controls="main-menu"')
        self.assertContains(response, '<dialog id="contact-dialog"')
        for field in self.valid:
            self.assertContains(response, f'name="{field}"')
        for key, value in (("phone", "12"), ("phone", "invalid"), ("name", " "),
                           ("website_type", "unlisted"), ("details", "x" * 2001)):
            response = self.client.post("/", {**self.valid, key: value})
            self.assertIn(key, response.context["form"].errors)
        self.assertFalse(mail.outbox)

    def test_invalid_request(self):
        response = self.client.post("/", {"email": "<script>bad</script>"})
        self.assertTrue(response.context["form"].errors)
        self.assertNotContains(response, "<script>bad</script>")
        self.assertFalse(mail.outbox)

    @patch("agency.views.EmailMessage.send", side_effect=OSError("private details"))
    def test_mail_failure(self, send):
        with self.assertLogs("agency.views", level="ERROR"):
            response = self.client.post("/", self.valid)
        self.assertContains(response, "email us directly", status_code=503)
        self.assertNotContains(response, "private details", status_code=503)

    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post("/", {"email": "a@example.org"}).status_code, 403)
        client.get("/")
        result = client.post("/", {**self.valid,
                                   "csrfmiddlewaretoken": client.cookies["csrftoken"].value})
        self.assertEqual(result.status_code, 302)

    @override_settings(DEBUG=False)
    def test_errors(self):
        self.assertTemplateUsed(self.client.get("/missing/"), "404.html")
        with patch("agency.views.render", side_effect=RuntimeError("private details")):
            response = Client(raise_request_exception=False).get("/")
        self.assertTemplateUsed(response, "500.html")
        self.assertNotContains(response, "private details", status_code=500)
