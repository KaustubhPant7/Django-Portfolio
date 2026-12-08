from django.db import models


class Level2SidebarProfile(models.Model):
    """
    The header block of the Level 2 sidebar panel.
    Controls the title, status pill, updated date, and hero tagline.
    """

    class Status(models.TextChoices):
        PREVIOUS = "Previous", "Previous"
        CURRENT  = "Current",  "Current"
        FUTURE   = "Future",   "Future"

    title = models.CharField(
        max_length=160,
        default="Level 2 — Full-Stack & Frameworks",
        help_text="Heading shown at the top of the sidebar panel.",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.CURRENT,
        help_text="Pill badge shown top-right of the header (Previous / Current / Future).",
    )
    updated_date = models.CharField(
        max_length=50,
        default="June 2026",
        help_text="Freeform date string shown below the title (e.g. 'June 2026').",
    )
    hero_tagline = models.CharField(
        max_length=200,
        blank=True,
        default="Full-Stack Developer · Building web applications end‑to‑end",
        help_text="Tagline shown in the main hero header while Level 2 is active.",
    )

    class Meta:
        ordering            = ["pk"]
        verbose_name        = "Level 2 sidebar profile"
        verbose_name_plural = "Level 2 sidebar profile"

    def __str__(self):
        return f"Level 2 — {self.title}"


class Level2SidebarContent(models.Model):
    """
    Flexible content blocks stacked inside the Level 2 sidebar panel.

    Every field is optional — fill in only what you need:
      • description only  →  plain bio paragraph
      • icon + title + subtitle + tag + description  →  full experience card
      • any combination in between

    The template renders each field only when it has a value.
    """

    class TagStyle(models.TextChoices):
        ACTIVE   = "active",   "Active (green)"
        FINISHED = "finished", "Finished (grey)"
        DEFAULT  = "default",  "Default (blue)"

    icon_class  = models.CharField(
        max_length=80, blank=True, default="",
        help_text="Font Awesome class (e.g. 'fa-solid fa-building'). Leave blank to hide icon.",
    )
    title       = models.CharField(
        max_length=160, blank=True, default="",
        help_text="Bold heading for this block. Leave blank to hide.",
    )
    subtitle    = models.CharField(
        max_length=160, blank=True, default="",
        help_text="Smaller coloured line below the title (e.g. job role). Leave blank to hide.",
    )
    description = models.TextField(
        blank=True, default="",
        help_text="Main paragraph / body text. Leave blank to hide.",
    )
    tag         = models.CharField(
        max_length=60, blank=True, default="",
        help_text="Short badge label (e.g. 'Active', 'Intern', 'Live'). Leave blank to hide.",
    )
    tag_style   = models.CharField(
        max_length=20,
        choices=TagStyle.choices,
        default=TagStyle.DEFAULT,
        help_text="Colour style for the tag badge.",
    )
    order       = models.PositiveIntegerField(default=0, help_text="Display order (lower = higher).")

    class Meta:
        ordering            = ["order", "pk"]
        verbose_name        = "Level 2 sidebar content"
        verbose_name_plural = "Level 2 sidebar contents"

    def __str__(self):
        return self.title or self.description[:60] or f"Block #{self.pk}"


class Level2AboutProfile(models.Model):
    """Profile banner shown at the top of the Level 2 About page."""

    owner_name = models.CharField(
        max_length=120, default="Kaustubh Pant",
        help_text="Full name displayed in the banner.",
    )
    role = models.CharField(
        max_length=160, blank=True, default="Full-Stack Developer",
        help_text="Coloured role line shown below the name.",
    )
    initials = models.CharField(
        max_length=6, default="KP",
        help_text="Fallback initials shown inside the circle when no photo is uploaded.",
    )
    photo = models.ImageField(
        upload_to="profile/", blank=True, null=True,
        help_text="Profile photo. Leave blank to show initials instead.",
    )

    class Meta:
        verbose_name        = "Level 2 about profile"
        verbose_name_plural = "Level 2 about profile"

    def __str__(self):
        return f"{self.owner_name} — {self.role}"


# ── kept unchanged ──────────────────────────────────────────────────────────

class Level2Skill(models.Model):
    """Skills shown in the Level 2 sidebar grid."""

    name  = models.CharField(max_length=80)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering            = ["order", "pk"]
        verbose_name        = "Level 2 skill"
        verbose_name_plural = "Level 2 skills"

    def __str__(self):
        return self.name


class Level2Milestone(models.Model):
    """Progression milestones / build phases for Level 2."""

    title        = models.CharField(max_length=160)
    period_label = models.CharField(max_length=60, default="")
    summary      = models.TextField(blank=True, default="")
    highlights   = models.TextField(blank=True, default="")
    display_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["display_order", "pk"]
        verbose_name        = "Level 2 milestone"
        verbose_name_plural = "Level 2 milestones"

    def __str__(self):
        return self.title

    @property
    def highlight_list(self):
        return [line.strip() for line in (self.highlights or "").split("\n") if line.strip()]


class Level2AboutCard(models.Model):
    """About cards shown on the Level 2 About page (icon + label + body)."""

    label         = models.CharField(max_length=120)
    body          = models.TextField(blank=True, default="")
    icon_class    = models.CharField(max_length=60, default="fa-solid fa-layer-group")
    display_order = models.IntegerField(default=0)

    class Meta:
        ordering            = ["display_order", "pk"]
        verbose_name        = "Level 2 about card"
        verbose_name_plural = "Level 2 about cards"

    def __str__(self):
        return self.label
