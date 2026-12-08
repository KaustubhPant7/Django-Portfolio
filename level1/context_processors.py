from .models import Level1AboutCard, Level1AboutProfile, Level1SidebarContent, Level1SidebarProfile, Level1Skill


def level1_data(request):
    """Level 1 sidebar data injected into the shared base layout."""
    return {
        "level1_profile":          Level1SidebarProfile.objects.first(),
        "level1_sidebar_contents": Level1SidebarContent.objects.all(),
        "level1_skills":           Level1Skill.objects.all(),
        "level1_about_cards":      Level1AboutCard.objects.all(),
        "level1_about_profile":    Level1AboutProfile.objects.first(),
    }
