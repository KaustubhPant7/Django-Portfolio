from django.db import models


def _drive_file_id(url: str) -> str:
    """Extract the file ID from any Google Drive URL format."""
    import reM
    # https://drive.google.com/file/d/FILE_ID/view  or  /preview  or  /edit
    m = re.search(r"/file/d/([a-zA-Z0-9_-]+)", url)
    if m:
        return m.group(1)
    # https://drive.google.com/open?id=FILE_ID
    m = re.search(r"[?&]id=([a-zA-Z0-9_-]+)", url)
    if m:
        return m.group(1)
    return ""


def _drive_preview_url(url: str) -> str:
    """Convert any Drive share URL to the embeddable preview URL."""
    fid = _drive_file_id(url)
    if fid:
        return f"https://drive.google.com/file/d/{fid}/preview"
    return url


def _drive_download_url(url: str) -> str:
    """Convert any Drive share URL to the direct download URL."""
    fid = _drive_file_id(url)
    if fid:
        return f"https://drive.google.com/uc?export=download&id={fid}"
    return url


class SiteMeta(models.Model):
    """Global site metadata shared across all portfolio levels."""

    site_title = models.CharField(max_length=200, default="Kaustubh Pant | Portfolio")
    owner_name = models.CharField(max_length=120, default="Kaustubh Pant")
    tagline = models.CharField(max_length=120, default="Web Application Developer")
    portfolio_date = models.CharField(max_length=50, default="May 2026")
    docs_url = models.URLField(blank=True, default="https://github.com/kaustubhpant")
    resume_url = models.URLField(blank=True, default="https://github.com/kaustubhpant")

    class Meta:
        ordering = ["pk"]

    def __str__(self):
        return self.site_title


class LevelState(models.Model):
    """Which skill level is current and which one was completed before it.

    A single row is kept (pk=1); edit it in the admin to move the portfolio
    forward, e.g. current_level=2 / previous_level=1.
    """

    current_level = models.PositiveSmallIntegerField(default=1, help_text="The level being worked on right now")
    previous_level = models.PositiveSmallIntegerField(default=0, help_text="Completed level (0 = none)")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Level state"
        verbose_name_plural = "Level state"

    def __str__(self):
        previous = self.previous_level or "—"
        return f"Current: Level {self.current_level} · Previous: {previous}"

    def save(self, *args, **kwargs):
        # Keep a single row so the state is always unambiguous.
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        """Return the shared level state, creating it on first use."""
        state, _ = cls.objects.get_or_create(pk=1)
        return state


class Project(models.Model):
    """Portfolio projects that can be shown on specific levels."""

    class StatusLabel(models.TextChoices):
        LIVE            = "Live",             "Live"
        COMPLETED       = "Completed",        "Completed"
        WIP             = "Work in Progress", "Work in Progress"
        COMING_SOON     = "Coming Soon",      "Coming Soon"

    title             = models.CharField(max_length=200)
    summary           = models.TextField(blank=True, default="")
    tech_stack        = models.CharField(max_length=300, blank=True, default="",
                                         help_text="Comma-separated tags, e.g. Django, React, PostgreSQL")
    status_label      = models.CharField(max_length=50, blank=True, default="Live",
                                         choices=StatusLabel.choices,
                                         help_text="Shown as a badge top-right of the card.")
    level_badge       = models.CharField(max_length=20, blank=True, default="Lv.1",
                                         help_text="e.g. Lv.1 or Lv.2")
    visible_in_levels = models.CharField(max_length=20, blank=True, default="",
                                         help_text="Comma-separated level numbers where this appears. Empty = all levels.")
    repo_url          = models.URLField(blank=True, default="",
                                        help_text="GitHub / GitLab repository URL.")
    live_url          = models.URLField(blank=True, default="",
                                        help_text="Deployed / live project URL.")
    created_date      = models.CharField(max_length=50, blank=True, default="",
                                         help_text="Freeform date shown on card, e.g. 'May 2026'.")
    display_order     = models.IntegerField(default=0)

    class Meta:
        ordering = ["display_order", "title"]
        verbose_name        = "Project"
        verbose_name_plural = "Projects"

    def __str__(self):
        return self.title

    @property
    def tech_list(self):
        return [tag.strip() for tag in self.tech_stack.split(",") if tag.strip()]

    def visible_in_level(self, level_number):
        if not self.visible_in_levels:
            return True
        allowed = [lvl.strip() for lvl in self.visible_in_levels.split(",") if lvl.strip()]
        return str(level_number) in allowed

    @property
    def status_css(self):
        """CSS class for the status badge colour."""
        mapping = {
            "Live":             "live",
            "Completed":        "completed",
            "Work in Progress": "wip",
            "Coming Soon":      "coming-soon",
        }
        return mapping.get(self.status_label, "wip")


class ProjectImage(models.Model):
    """Up to 4 images shown in the project card image slider."""

    project     = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="images")
    image       = models.ImageField(upload_to="projects/",
                                    help_text="Upload a screenshot or preview image.")
    caption     = models.CharField(max_length=160, blank=True, default="")
    order       = models.PositiveIntegerField(default=0)

    class Meta:
        ordering            = ["order", "pk"]
        verbose_name        = "Project image"
        verbose_name_plural = "Project images"

    def __str__(self):
        return f"{self.project.title} — image {self.order}"


class ContactLink(models.Model):
    """Contact / social rows rendered on the Contact section."""

    label = models.CharField(max_length=120)
    value = models.CharField(max_length=200)
    url = models.URLField(blank=True, default="")
    icon_class = models.CharField(max_length=60, default="fa-solid fa-envelope")
    display_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["display_order", "label"]

    def __str__(self):
        return self.label


class Resume(models.Model):
    """The current resume — single row. Use local file OR a Google Drive link."""

    class StorageType(models.TextChoices):
        LOCAL = "local", "Local File"
        DRIVE = "drive", "Google Drive"

    storage_type = models.CharField(
        max_length=10, choices=StorageType.choices, default=StorageType.DRIVE,
        help_text="Local: upload a PDF file. Drive: paste a Google Drive share link.",
    )
    file = models.FileField(
        upload_to="resume/", blank=True, null=True,
        help_text="Upload your resume PDF (only used when storage type is Local).",
    )
    drive_url = models.URLField(
        blank=True, default="",
        help_text="Paste the Google Drive share URL (only used when storage type is Drive). "
                  "e.g. https://drive.google.com/file/d/FILE_ID/view",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name        = "Resume"
        verbose_name_plural = "Resume"

    def __str__(self):
        return f"Resume (updated {self.updated_at:%d %b %Y})"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @property
    def view_url(self):
        """URL to render the PDF inline (iframe-safe)."""
        if self.storage_type == "drive" and self.drive_url:
            return _drive_preview_url(self.drive_url)
        return None  # local is handled by the serve_resume_pdf view

    @property
    def download_url(self):
        """URL to force-download the file."""
        if self.storage_type == "drive" and self.drive_url:
            return _drive_download_url(self.drive_url)
        if self.file:
            return self.file.url
        return None


class DocumentSection(models.Model):
    """Admin-managed sections shown on the Documents page."""

    name          = models.CharField(max_length=120, help_text="Section heading, e.g. 'Experience & Certificates'")
    icon_class    = models.CharField(max_length=80, default="fa-solid fa-folder",
                                     help_text="Font Awesome icon class, e.g. 'fa-solid fa-award'")
    display_order = models.IntegerField(default=0)

    class Meta:
        ordering            = ["display_order", "name"]
        verbose_name        = "Document section"
        verbose_name_plural = "Document sections"

    def __str__(self):
        return self.name


class Document(models.Model):
    """Documents shown on the /documents/ page — local file or Google Drive."""

    class StorageType(models.TextChoices):
        LOCAL = "local", "Local File"
        DRIVE = "drive", "Google Drive"

    title        = models.CharField(max_length=200)
    description  = models.CharField(max_length=300, blank=True, default="")
    section      = models.ForeignKey(
        DocumentSection,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="documents",
        help_text="Which section this document appears in.",
    )
    storage_type = models.CharField(
        max_length=10, choices=StorageType.choices, default=StorageType.DRIVE,
        help_text="Local: upload a file. Drive: paste a Google Drive share link.",
    )
    file = models.FileField(
        upload_to="documents/", blank=True, null=True,
        help_text="Upload file (only used when storage type is Local).",
    )
    drive_url = models.URLField(
        blank=True, default="",
        help_text="Google Drive share URL (only used when storage type is Drive). "
                  "e.g. https://drive.google.com/file/d/FILE_ID/view",
    )
    display_order = models.IntegerField(default=0)

    class Meta:
        ordering            = ["section__display_order", "display_order", "title"]
        verbose_name        = "Document"
        verbose_name_plural = "Documents"

    def __str__(self):
        section_name = self.section.name if self.section else "Unsectioned"
        return f"[{section_name}] {self.title}"

    @property
    def is_pdf(self):
        if self.storage_type == "drive":
            return True
        return bool(self.file and self.file.name.lower().endswith(".pdf"))

    @property
    def file_extension(self):
        if self.storage_type == "drive":
            return "PDF"
        if self.file:
            import os
            return os.path.splitext(self.file.name)[1].lstrip(".").upper()
        return ""

    @property
    def view_url(self):
        """URL to render the file inline (iframe-safe)."""
        if self.storage_type == "drive" and self.drive_url:
            return _drive_preview_url(self.drive_url)
        return None  # local handled by serve_pdf view

    @property
    def download_url(self):
        """URL to force-download the file."""
        if self.storage_type == "drive" and self.drive_url:
            return _drive_download_url(self.drive_url)
        if self.file:
            return self.file.url
        return None


class LevelDescription(models.Model):

    """Central level descriptions for all portfolio levels (1, 2, 3...)."""
    
    LEVEL_CHOICES = [
        (1, "Level 1 - Foundations"),
        (2, "Level 2 - Intermediate"),
        (3, "Level 3 - Advanced"),
        (4, "Level 4 - Expert"),
        (5, "Level 5 - Master"),
    ]
    
    STATUS_CHOICES = [
        ("Completed", "Completed"),
        ("Active", "Active"),
        ("Future", "Future"),
    ]
    
    level_number = models.IntegerField(choices=LEVEL_CHOICES, default=1, unique=True, help_text="Internal ordering (not displayed on card)")
    title = models.CharField(max_length=200, default="Level 1 - Foundations")
    tagline = models.CharField(max_length=200, blank=True, default="Building core web development skills")
    description = models.TextField(
        default="Starting with HTML, CSS, JavaScript fundamentals and basic backend concepts."
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Active", help_text="Completion status shown on the card")
    goals_title = models.CharField(max_length=100, default="Goals & Objectives", help_text="Heading for the goals section")
    goals = models.TextField(
        blank=True,
        default="Master front-end fundamentals\nLearn basic backend concepts\nBuild portfolio projects\nGain internship experience",
        help_text="One goal per line (no bullet needed — rendered automatically)"
    )
    skills_focus = models.CharField(max_length=300, blank=True, default="HTML, CSS, JavaScript, Git, Basic Python")
    is_active = models.BooleanField(default=True)
    display_order = models.IntegerField(default=0)
    
    class Meta:
        ordering = ["level_number"]
    
    def __str__(self):
        return f"Level {self.level_number}: {self.title}"
    
    @property
    def goals_list(self):
        """Convert goals text to bullet point list."""
        return [goal.strip().lstrip("• ").lstrip("→ ").strip() for goal in self.goals.split("\n") if goal.strip()]

    @property
    def skills_focus_list(self):
        """Split the comma separated skills focus into a clean list."""
        return [skill.strip() for skill in (self.skills_focus or "").split(",") if skill.strip()]
