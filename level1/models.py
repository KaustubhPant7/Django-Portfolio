from django.db import models


class Level1SidebarProfile(models.Model):
    """
    The header block of the Level 1 sidebar panel.
    Controls the title, status pill, updated date, and hero tagline.
    """

    class Status(models.TextChoices):
        PREVIOUS = "Previous", "Previous"
        CURRENT  = "Current",  "Current"
        FUTURE   = "Future",   "Future"

    title = models.CharField(
        max_length=120,
        default="Current Level",
        help_text="Heading shown at the top of the sidebar panel (e.g. 'Current Level').",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PREVIOUS,
        help_text="Pill badge shown top-right of the header (Previous / Current / Future).",
    )
    updated_date = models.CharField(
        max_length=50,
        default="May 2026",
        help_text="Freeform date string shown below the title (e.g. 'May 2026').",
    )
    hero_tagline = models.CharField(
        max_length=200,
        blank=True,
        default="Fresh graduate · Currently interning at Young Minds Creation Pvt. Ltd.",
        help_text="Tagline shown in the main hero header while Level 1 is active.",
    )

    class Meta:
        ordering = ["pk"]
        verbose_name        = "Level 1 sidebar profile"
        verbose_name_plural = "Level 1 sidebar profile"

    def __str__(self):
        return f"Level 1 — {self.title}"


class Level1SidebarContent(models.Model):
    """
    Flexible content blocks stacked inside the Level 1 sidebar panel.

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
        verbose_name        = "Level 1 sidebar content"
        verbose_name_plural = "Level 1 sidebar contents"

    def __str__(self):
        return self.title or self.description[:60] or f"Block #{self.pk}"


class Level1AboutProfile(models.Model):
    """Profile banner shown at the top of the Level 1 About page."""

    owner_name = models.CharField(
        max_length=120, default="Kaustubh Pant",
        help_text="Full name displayed in the banner.",
    )
    role = models.CharField(
        max_length=160, blank=True, default="Web Development Student",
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
        verbose_name        = "Level 1 about profile"
        verbose_name_plural = "Level 1 about profile"

    def __str__(self):
        return f"{self.owner_name} — {self.role}"


# ── kept unchanged ──────────────────────────────────────────────────────────

class Level1Skill(models.Model):
    """Skills shown in the Level 1 sidebar grid."""

    name  = models.CharField(max_length=80)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering            = ["order", "pk"]
        verbose_name        = "Level 1 skill"
        verbose_name_plural = "Level 1 skills"

    def __str__(self):
        return self.name


class Level1AboutCard(models.Model):
    """About cards shown on the Level 1 About page (icon + label + body)."""

    label         = models.CharField(max_length=120)
    body          = models.TextField(blank=True, default="")
    icon_class    = models.CharField(max_length=60, default="fa-solid fa-user")
    display_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["display_order", "pk"]
        verbose_name        = "Level 1 about card"
        verbose_name_plural = "Level 1 about cards"

    def __str__(self):
        return self.label
