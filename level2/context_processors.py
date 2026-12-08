from .models import Level2AboutCard, Level2AboutProfile, Level2Milestone, Level2SidebarContent, Level2SidebarProfile, Level2Skill


def level2_data(request):
    """Level 2 sidebar data injected into the shared base layout."""
    return {
        "level2_profile":          Level2SidebarProfile.objects.first(),
        "level2_sidebar_contents": Level2SidebarContent.objects.all(),
        "level2_skills":           Level2Skill.objects.all(),
        "level2_milestones":       Level2Milestone.objects.all(),
        "level2_about_cards":      Level2AboutCard.objects.all(),
        "level2_about_profile":    Level2AboutProfile.objects.first(),
    }
