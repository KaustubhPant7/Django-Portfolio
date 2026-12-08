from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from core import views as core_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("level1.urls")),
    path("level/<int:level>/", core_views.level_panel, name="level"),
    path("level2/", include("level2.urls")),
    path("levels/", core_views.levels_overview, name="levels_overview"),
    path("documents/", core_views.documents, name="documents"),
    path("documents/<int:doc_id>/view/", core_views.serve_pdf, name="serve_pdf"),
    path("resume/", core_views.resume, name="resume"),
    path("resume/view/", core_views.serve_resume_pdf, name="serve_resume_pdf"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
