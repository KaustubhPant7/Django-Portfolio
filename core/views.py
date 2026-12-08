import mimetypes
import os

from django.http import FileResponse, Http404, HttpResponseRedirect
from django.shortcuts import redirect, render
from django.views.decorators.clickjacking import xframe_options_exempt

from level1.models import Level1SidebarContent, Level1SidebarProfile, Level1Skill
from level2.models import Level2SidebarContent, Level2SidebarProfile, Level2Skill

from .models import Document, DocumentSection, LevelDescription, Resume


def levels_overview(request):
    level_descriptions = LevelDescription.objects.filter(is_active=True).order_by("level_number")
    return render(request, "core/levels_overview.html", {
        "level_descriptions": level_descriptions,
        "active_section": "levels",
    })


def documents(request):
    """Documents page — dynamic sections from admin."""
    sections = DocumentSection.objects.prefetch_related("documents").all()
    context = {
        "active_section": "documents",
        "doc_sections": sections,
    }
    if request.headers.get("HX-Request") == "true":
        return render(request, "core/fragments/documents.html", context)
    return render(request, "core/documents.html", context)


def resume(request):
    resume_obj = Resume.objects.first()
    context = {"active_section": "resume", "resume": resume_obj}
    if request.headers.get("HX-Request") == "true":
        return render(request, "core/fragments/resume.html", context)
    return render(request, "core/resume.html", context)


@xframe_options_exempt
def serve_pdf(request, doc_id):
    """Serve a local Document file inline. Drive docs use their own preview URL."""
    try:
        doc = Document.objects.get(pk=doc_id)
    except Document.DoesNotExist:
        raise Http404
    if doc.storage_type == "drive":
        # Should never be called for Drive docs, but handle gracefully
        return HttpResponseRedirect(doc.view_url or "/")
    if not doc.file:
        raise Http404
    content_type, _ = mimetypes.guess_type(doc.file.name)
    return _inline_file_response(doc.file, content_type or "application/pdf")


@xframe_options_exempt
def serve_resume_pdf(request):
    """Serve the local resume PDF inline. Drive resumes use their own preview URL."""
    resume_obj = Resume.objects.first()
    if not resume_obj:
        raise Http404
    if resume_obj.storage_type == "drive":
        return HttpResponseRedirect(resume_obj.view_url or "/")
    if not resume_obj.file:
        raise Http404
    return _inline_file_response(resume_obj.file, "application/pdf")


def _inline_file_response(field_file, content_type="application/pdf"):
    """Stream a FileField inline, working with local and cloud storage backends."""
    try:
        field_file.open("rb")
    except Exception:
        # Cloud storage backends (e.g. Cloudinary) may not support streaming;
        # fall back to their public URL.
        return HttpResponseRedirect(field_file.url)

    filename = os.path.basename(field_file.name) or "document.pdf"
    response = FileResponse(field_file, content_type=content_type)
    response["Content-Disposition"] = f'inline; filename="{filename}"'
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "private, max-age=3600"
    return response


def level_panel(request, level):
    """Handle level tab HTMX requests."""
    request.session["active_level"] = level

    if request.headers.get("HX-Request") == "true":
        if level == 1:
            return render(request, "level1/sidebar_panel.html", {
                "level1_profile":          Level1SidebarProfile.objects.first(),
                "level1_sidebar_contents": Level1SidebarContent.objects.all(),
                "level1_skills":           Level1Skill.objects.all(),
            })
        if level == 2:
            return render(request, "level2/sidebar_panel.html", {
                "level2_profile":          Level2SidebarProfile.objects.first(),
                "level2_sidebar_contents": Level2SidebarContent.objects.all(),
                "level2_skills":           Level2Skill.objects.all(),
            })
        return render(request, "core/level_panel_future.html", {"level": level})

    if level == 2:
        return redirect("level2_home")
    return redirect("home")
