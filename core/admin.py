from django.contrib import admin

from .models import ContactLink, Document, DocumentSection, LevelDescription, LevelState, Project, ProjectImage, Resume, SiteMeta


class ProjectImageInline(admin.TabularInline):
    model         = ProjectImage
    extra         = 1
    max_num       = 4
    fields        = ("image", "caption", "order")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    inlines       = [ProjectImageInline]
    list_display  = ("title", "level_badge", "status_label", "visible_in_levels", "display_order")
    list_editable = ("level_badge", "status_label", "display_order")
    list_filter   = ("status_label", "level_badge")
    search_fields = ("title", "summary", "tech_stack")
    fieldsets = (
        ("Info", {
            "fields": ("title", "summary", "created_date", "display_order"),
        }),
        ("Status & Visibility", {
            "fields": ("status_label", "level_badge", "visible_in_levels"),
        }),
        ("Tech & Links", {
            "fields": ("tech_stack", "repo_url", "live_url"),
        }),
    )


@admin.register(LevelDescription)
class LevelDescriptionAdmin(admin.ModelAdmin):
    list_display  = ("level_number", "title", "is_active", "display_order")
    list_filter   = ("level_number", "is_active")
    search_fields = ("title", "description", "skills_focus")


@admin.register(LevelState)
class LevelStateAdmin(admin.ModelAdmin):
    list_display = ("current_level", "previous_level", "updated_at")


@admin.register(DocumentSection)
class DocumentSectionAdmin(admin.ModelAdmin):
    list_display  = ("name", "icon_class", "display_order")
    list_editable = ("icon_class", "display_order")
    search_fields = ("name",)


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display  = ("title", "section", "storage_type", "file_extension", "display_order")
    list_editable = ("storage_type", "display_order")
    list_filter   = ("section", "storage_type")
    search_fields = ("title", "description")
    fieldsets = (
        ("Info", {
            "fields": ("title", "description", "section", "display_order"),
        }),
        ("Storage", {
            "fields": ("storage_type", "file", "drive_url"),
            "description": "Choose Local to upload a file, or Drive to paste a Google Drive share link.",
        }),
    )


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ("__str__", "storage_type", "updated_at")
    fieldsets = (
        ("Storage", {
            "fields": ("storage_type", "file", "drive_url"),
            "description": "Choose Local to upload a PDF, or Drive to paste a Google Drive share link.",
        }),
    )


admin.site.register(SiteMeta)
admin.site.register(ContactLink)
