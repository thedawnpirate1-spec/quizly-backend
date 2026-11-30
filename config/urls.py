"""Project routes."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [path("admin/", admin.site.urls), path("api/", include("accounts.urls"))]
urlpatterns += [path("api/", include("quizzes.urls"))]
