from types import SimpleNamespace

from django.conf import settings
from django.contrib.sitemaps import Sitemap


class PublicPagesSitemap(Sitemap):
    """Public pages that have their own stable, indexable URL."""

    protocol = "https"
    priority = 0.8
    changefreq = "weekly"
    pages = ("/", "/announcements/", "/student-feedback/")

    def items(self):
        return self.pages

    def location(self, item):
        return item

    def get_urls(self, page=1, site=None, protocol=None):
        # Always publish the canonical production host, including when called
        # from a preview deployment or a local Django test client.
        canonical_site = SimpleNamespace(domain=settings.SITE_DOMAIN)
        return super().get_urls(page=page, site=canonical_site, protocol="https")
