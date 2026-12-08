from django.shortcuts import render

from core.models import ContactLink, LevelDescription, Project

from .models import Level2AboutCard, Level2Milestone, Level2SidebarContent, Level2SidebarProfile, Level2Skill


def _set_level(request) -> None:
    request.session["active_level"] = 2


def _is_htmx(request) -> bool:
    return request.headers.get("HX-Request") == "true"


def _sidebar_context():
    return {
        "level2_profile":          Level2SidebarProfile.objects.first(),
        "level2_sidebar_contents": Level2SidebarContent.objects.all(),
        "level2_skills":           Level2Skill.objects.all(),
    }


def home(request):
    _set_level(request)
    template = "level2/fragments/home.html" if _is_htmx(request) else "level2/home.html"
    return render(request, template, {**_sidebar_context(), "active_section": "home"})


def about(request):
    _set_level(request)
    template = "level2/fragments/about.html" if _is_htmx(request) else "level2/about.html"

    try:
        current_level_desc = LevelDescription.objects.get(level_number=2, is_active=True)
    except LevelDescription.DoesNotExist:
        current_level_desc = None

    return render(
        request,
        template,
        {
            **_sidebar_context(),
            "active_section": "about",
            "current_level_desc": current_level_desc,
            "level2_milestones": Level2Milestone.objects.all(),
            "level2_about_cards": Level2AboutCard.objects.all(),
        },
    )


def projects(request):
    _set_level(request)
    template = "level2/fragments/projects.html" if _is_htmx(request) else "level2/projects.html"
    return render(
        request,
        template,
        {
            **_sidebar_context(),
            "active_section": "projects",
            "projects": Project.objects.all(),
        },
    )


def contact(request):
    _set_level(request)
    template = "level2/fragments/contact.html" if _is_htmx(request) else "level2/contact.html"
    return render(
        request,
        template,
        {
            **_sidebar_context(),
            "active_section": "contact",
            "contact_links": ContactLink.objects.all(),
        },
    )
