import mimetypes
import os

from django.http import FileResponse, Http404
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
        from django.http import HttpResponseRedirect
        return HttpResponseRedirect(doc.view_url or "/")
    if not doc.file:
        raise Http404
    file_path = doc.file.path
    if not os.path.exists(file_path):
        raise Http404
    content_type, _ = mimetypes.guess_type(file_path)
    content_type = content_type or "application/pdf"
    response = FileResponse(open(file_path, "rb"), content_type=content_type)
    response["Content-Disposition"] = f'inline; filename="{os.path.basename(file_path)}"'
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "private, max-age=3600"
    return response


@xframe_options_exempt
def serve_resume_pdf(request):
    """Serve the local resume PDF inline. Drive resumes use their own preview URL."""
    resume_obj = Resume.objects.first()
    if not resume_obj:
        raise Http404
    if resume_obj.storage_type == "drive":
        from django.http import HttpResponseRedirect
        return HttpResponseRedirect(resume_obj.view_url or "/")
    if not resume_obj.file:
        raise Http404
    file_path = resume_obj.file.path
    if not os.path.exists(file_path):
        raise Http404
    response = FileResponse(open(file_path, "rb"), content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="{os.path.basename(file_path)}"'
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
