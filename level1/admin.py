from django.contrib import admin

from .models import Level1AboutCard, Level1AboutProfile, Level1SidebarContent, Level1SidebarProfile, Level1Skill


@admin.register(Level1AboutProfile)
class Level1AboutProfileAdmin(admin.ModelAdmin):
    list_display  = ("owner_name", "role", "initials")
    search_fields = ("owner_name", "role")


@admin.register(Level1SidebarProfile)
class Level1SidebarProfileAdmin(admin.ModelAdmin):
    list_display  = ("title", "status", "updated_date")
    list_editable = ("status", "updated_date")
    search_fields = ("title", "hero_tagline")


@admin.register(Level1SidebarContent)
class Level1SidebarContentAdmin(admin.ModelAdmin):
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


@admin.register(Level1Skill)
class Level1SkillAdmin(admin.ModelAdmin):
    list_display  = ("name", "order")
    list_editable = ("order",)
    search_fields = ("name",)


@admin.register(Level1AboutCard)
class Level1AboutCardAdmin(admin.ModelAdmin):
    list_display  = ("label", "display_order")
    list_editable = ("display_order",)
    search_fields = ("label", "body")
