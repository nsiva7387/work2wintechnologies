from django.urls import include, path
from django.contrib.sitemaps.views import sitemap

from portal.sitemaps import PublicPagesSitemap
from portal.views import robots_txt

sitemaps = {"public": PublicPagesSitemap}

urlpatterns = [
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("robots.txt", robots_txt, name="robots_txt"),
    path("", include("portal.urls")),
]
