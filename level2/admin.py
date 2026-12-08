from django.contrib import admin

from .models import Level2AboutCard, Level2AboutProfile, Level2Milestone, Level2SidebarContent, Level2SidebarProfile, Level2Skill


@admin.register(Level2AboutProfile)
class Level2AboutProfileAdmin(admin.ModelAdmin):
    list_display  = ("owner_name", "role", "initials")
    search_fields = ("owner_name", "role")


@admin.register(Level2SidebarProfile)
class Level2SidebarProfileAdmin(admin.ModelAdmin):
    list_display  = ("title", "status", "updated_date")
    list_editable = ("status", "updated_date")
    search_fields = ("title", "hero_tagline")


@admin.register(Level2SidebarContent)
class Level2SidebarContentAdmin(admin.ModelAdmin):
    list_display  = ("__str__", "icon_class", "tag", "tag_style", "order")
    list_editable = ("tag_style", "order")
    list_filter   = ("tag_style",)
    search_fields = ("title", "subtitle", "description", "tag")
    fieldsets = (
        ("Content", {
            "fields": ("title", "subtitle", "description"),
        }),
        ("Icon & Badge", {
            "fields": ("icon_class", "tag", "tag_style"),
        }),
        ("Order", {
            "fields": ("order",),
        }),
    )


@admin.register(Level2Skill)
class Level2SkillAdmin(admin.ModelAdmin):
    list_display  = ("name", "order")
    list_editable = ("order",)
    search_fields = ("name",)


@admin.register(Level2Milestone)
class Level2MilestoneAdmin(admin.ModelAdmin):
    list_display  = ("title", "period_label", "display_order")
    list_editable = ("display_order",)
    search_fields = ("title", "summary")


@admin.register(Level2AboutCard)
class Level2AboutCardAdmin(admin.ModelAdmin):
    list_display  = ("label", "display_order")
    list_editable = ("display_order",)
    search_fields = ("label", "body")
