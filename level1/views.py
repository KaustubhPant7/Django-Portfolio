from django.shortcuts import render

from core.models import ContactLink, LevelDescription, Project

from .models import Level1AboutCard, Level1SidebarContent, Level1SidebarProfile, Level1Skill


def _set_level(request, level: int):
    request.session["active_level"] = level


def _is_htmx(request) -> bool:
    return request.headers.get("HX-Request") == "true"


def _sidebar_context():
    return {
        "level1_profile":          Level1SidebarProfile.objects.first(),
        "level1_sidebar_contents": Level1SidebarContent.objects.all(),
        "level1_skills":           Level1Skill.objects.all(),
    }


def home(request):
    _set_level(request, 1)
    template = "level1/fragments/home.html" if _is_htmx(request) else "level1/home.html"
    return render(request, template, {**_sidebar_context(), "active_section": "home"})


def about(request):
    _set_level(request, 1)
    template = "level1/fragments/about.html" if _is_htmx(request) else "level1/about.html"

    # Get current level description
    current_level_num = request.session.get("active_level", 1)
    try:
        current_level_desc = LevelDescription.objects.get(level_number=current_level_num, is_active=True)
    except LevelDescription.DoesNotExist:
        current_level_desc = None

    return render(
        request,
        template,
        {
            **_sidebar_context(),
            "active_section": "about",
            "current_level_desc": current_level_desc,
            "level1_about_cards": Level1AboutCard.objects.all(),
        },
    )


def projects(request):
    _set_level(request, 1)
    template = "level1/fragments/projects.html" if _is_htmx(request) else "level1/projects.html"

    # Filter projects visible in Level 1
    projects_qs = [p for p in Project.objects.all() if p.visible_in_level(1)]

    return render(
        request,
        template,
        {
            **_sidebar_context(),
            "active_section": "projects",
            "projects": projects_qs,
        },
    )


def contact(request):
    _set_level(request, 1)
    template = "level1/fragments/contact.html" if _is_htmx(request) else "level1/contact.html"
    return render(
        request,
        template,
        {
            **_sidebar_context(),
            "active_section": "contact",
            "contact_links": ContactLink.objects.all(),
        },
    )
