from unittest.mock import patch
from xml.etree import ElementTree
from html import unescape

from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from .models import Course


class PublicSiteTests(TestCase):
    def setUp(self):
        self.course, _ = Course.objects.get_or_create(name="Python Full Stack", defaults={"published": True})
        if not self.course.published:
            self.course.published = True
            self.course.save(update_fields=("published",))

    def test_homepage_has_no_student_portal_link(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Python Full Stack")
        self.assertNotContains(response, "Student Portal")

    def test_student_portal_urls_are_not_available(self):
        self.assertEqual(self.client.get("/student/").status_code, 404)
        self.assertEqual(self.client.get("/student/login/").status_code, 404)

    def test_sitemap_contains_only_public_canonical_pages(self):
        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)
        root = ElementTree.fromstring(response.content)
        locations = [node.text for node in root.findall(".//{*}loc")]
        self.assertEqual(
            locations,
            [
                f"{settings.SITE_URL}/",
                f"{settings.SITE_URL}/announcements/",
                f"{settings.SITE_URL}/student-feedback/",
            ],
        )
        self.assertTrue(all("?" not in url and "#" not in url for url in locations))

    def test_robots_txt_allows_public_pages_and_names_sitemap(self):
        response = self.client.get("/robots.txt")
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertIn("Allow: /", content)
        self.assertIn("Disallow: /admin/", content)
        self.assertIn("Disallow: /api/", content)
        self.assertIn(f"Sitemap: {settings.SITE_URL}/sitemap.xml", content)

    def test_public_pages_have_unique_canonical_seo_metadata(self):
        expected = {
            "/": ("Work2Win Technologies | IT Training Institute", f"{settings.SITE_URL}/"),
            "/announcements/": (
                "New Courses & Announcements | Work2Win Technologies",
                f"{settings.SITE_URL}/announcements/",
            ),
            "/student-feedback/": (
                "Student Feedback | Work2Win Technologies",
                f"{settings.SITE_URL}/student-feedback/",
            ),
        }
        titles = set()
        for path, (title, canonical) in expected.items():
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200)
            html = unescape(response.content.decode())
            self.assertIn(f"<title>{title}</title>", html)
            self.assertIn(f'<link rel="canonical" href="{canonical}">', html)
            self.assertIn('<meta name="robots" content="index, follow">', html)
            titles.add(title)
        self.assertEqual(len(titles), len(expected))


class RegistrationTests(TestCase):
    @patch("portal.views._send_registration_email", return_value=(True, ""))
    def test_public_registration_emails_submission(self, mock_send_email):
        response = self.client.post(
            reverse("public_registration"),
            data='{"name":"Asha Kumar","whatsapp":"+916300157088","email":"asha@example.com","course":"Python","message":"Please share details."}',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        self.assertEqual(mock_send_email.call_args.args[0]["phone"], "+916300157088")
