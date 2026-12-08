from .models import LevelDescription, LevelState, SiteMeta
from level1.models import Level1SidebarProfile
from level2.models import Level2SidebarProfile


def level_state(request):
    """Current / previous skill level, shared by the sidebar tabs."""
    return {"level_state": LevelState.load()}


def level_taglines(request):
    """Hero taglines for both levels, so switching levels can update the header."""
    level1_profile = Level1SidebarProfile.objects.first()
    level2_profile = Level2SidebarProfile.objects.first()
    return {
        "level1_hero_tagline": level1_profile.hero_tagline if level1_profile else "",
        "level2_hero_tagline": level2_profile.hero_tagline if level2_profile else "",
    }


def active_level(request):
    """Currently selected skill level (1 / 2), persisted in the session."""
    current_level = LevelState.load().current_level
    active_level_num = request.session.get("active_level", current_level)
    if active_level_num not in [1, 2]:
        active_level_num = current_level
    return {"active_level": active_level_num}


def site_meta(request):
    """Site-wide metadata with per-level hero tagline."""
    site = SiteMeta.objects.first()
    if not site:
        return {"site": None}

    class DynamicSiteMeta:
        def __init__(self, site_obj):
            self.site_title     = site_obj.site_title
            self.owner_name     = site_obj.owner_name
            self.tagline        = site_obj.tagline
            self.portfolio_date = site_obj.portfolio_date
            self.docs_url       = site_obj.docs_url
            self.resume_url     = site_obj.resume_url

    dynamic_site = DynamicSiteMeta(site)

    active_level_num = request.session.get("active_level", LevelState.load().current_level)

    if active_level_num == 1:
        profile = Level1SidebarProfile.objects.first()
        if profile and profile.hero_tagline:
            dynamic_site.tagline = profile.hero_tagline
    elif active_level_num == 2:
        profile = Level2SidebarProfile.objects.first()
        if profile and profile.hero_tagline:
            dynamic_site.tagline = profile.hero_tagline

    return {"site": dynamic_site}


def level_descriptions(request):
    """Make all level descriptions available in templates."""
    return {"level_descriptions": LevelDescription.objects.filter(is_active=True).order_by("level_number")}


def current_level_description(request):
    """Get the description for the current active level."""
    active_level_num = request.session.get("active_level", LevelState.load().current_level)
    try:
        description = LevelDescription.objects.get(level_number=active_level_num, is_active=True)
    except LevelDescription.DoesNotExist:
        description = None
    return {"current_level_description": description}
