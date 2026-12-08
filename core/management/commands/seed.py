from django.core.management.base import BaseCommand

from core.models import ContactLink, LevelDescription, LevelState, Project, SiteMeta
from level1.models import (
    Level1AboutCard,
    Level1SidebarContent,
    Level1SidebarProfile,
    Level1Skill,
)
from level2.models import (
    Level2AboutCard,
    Level2Milestone,
    Level2SidebarContent,
    Level2SidebarProfile,
    Level2Skill,
)


class Command(BaseCommand):
    help = "Seed initial portfolio data."

    def handle(self, *args, **options):
        # ── Site wide metadata ──────────────────────────────────────────────
        site, _ = SiteMeta.objects.get_or_create(
            site_title="Kaustubh Pant | Portfolio",
            defaults=dict(
                owner_name="Kaustubh Pant",
                tagline="Web Application Developer",
                portfolio_date="May 2026",
                docs_url="https://github.com/kaustubhpant",
                resume_url="https://github.com/kaustubhpant",
            ),
        )
        self.stdout.write(f"[OK] SiteMeta: {site.site_title}")

        # ── Level state ─────────────────────────────────────────────────────
        state, _ = LevelState.objects.get_or_create(
            pk=1,
            defaults=dict(current_level=2, previous_level=1),
        )
        self.stdout.write(f"[OK] LevelState: {state}")

        # ── Level Descriptions ──────────────────────────────────────────────
        level_descriptions = [
            (1, "Level 1 - Foundations",           "Building core web development skills",
             "Starting with HTML, CSS, JavaScript fundamentals and basic backend concepts.",
             "Goals & Objectives",
             "Master HTML5 semantic markup\nLearn responsive CSS layouts\nBuild interactive JavaScript features\nUnderstand Git & GitHub workflow\nComplete portfolio projects\nGain internship experience",
             "HTML5, CSS3, JavaScript, Git, GitHub, Python Basics, Flask",
             "Completed", 1),
            (2, "Level 2 - Full-Stack Development", "Building complete web applications end‑to‑end",
             "Transitioning from front-end to full-stack. Learning backend frameworks, databases, APIs and deployment.",
             "Goals & Objectives",
             "Master Django & Django REST Framework\nBuild React frontends\nDesign PostgreSQL databases\nCreate RESTful APIs\nImplement user authentication\nDeploy to cloud platforms",
             "Django, React, PostgreSQL, REST APIs, Docker, AWS",
             "Active", 2),
            (3, "Level 3 - Advanced & Specialization", "Deep diving into advanced topics",
             "Exploring advanced architecture patterns, performance optimisation and specialisations.",
             "Goals & Objectives",
             "System design & architecture\nPerformance optimisation\nAdvanced testing strategies\nCI/CD pipelines\nSpecialisation tracks\nOpen source contributions",
             "System Design, Performance, Testing, CI/CD, DevOps",
             "Future", 3),
        ]
        for (level_num, title, tagline, description, goals_title, goals,
             skills_focus, status, display_order) in level_descriptions:
            LevelDescription.objects.get_or_create(
                level_number=level_num,
                defaults=dict(title=title, tagline=tagline, description=description,
                              goals_title=goals_title, goals=goals,
                              skills_focus=skills_focus, status=status,
                              is_active=True, display_order=display_order),
            )
        self.stdout.write(f"[OK] LevelDescription: {LevelDescription.objects.count()} seeded")

        # ── Level 1 sidebar profile ──────────────────────────────────────────
        profile, _ = Level1SidebarProfile.objects.update_or_create(
            pk=1,
            defaults=dict(
                title="Current Level",
                status="Previous",
                updated_date="May 2026",
                hero_tagline="Fresh graduate · Currently interning at Young Minds Creation Pvt. Ltd.",
            ),
        )
        self.stdout.write(f"[OK] Level1SidebarProfile: {profile.title} ({profile.status})")

        # ── Level 1 sidebar content blocks ──────────────────────────────────
        Level1SidebarContent.objects.get_or_create(
            order=1,
            defaults=dict(
                description=(
                    "Recently completed my B.E. in Computer Science. No real-world field "
                    "experience yet — but actively building, learning, and shipping "
                    "projects to close that gap."
                ),
            ),
        )
        Level1SidebarContent.objects.get_or_create(
            title="Young Minds Creation Pvt. Ltd.",
            defaults=dict(
                icon_class="fa-solid fa-building",
                subtitle="Web Development Intern",
                description="Just started — looking forward to gaining real industry experience and working on live projects.",
                tag="Active",
                tag_style="active",
                order=2,
            ),
        )
        self.stdout.write(f"[OK] Level1SidebarContent: {Level1SidebarContent.objects.count()} blocks seeded")

        # ── Level 1 skills ───────────────────────────────────────────────────
        for name, order in [("HTML", 1), ("CSS", 2), ("JavaScript", 3),
                             ("Git & GitHub", 4), ("Figma", 5),
                             ("Python (Flask)", 6), ("MySQL", 7)]:
            Level1Skill.objects.update_or_create(name=name, defaults=dict(order=order))
        self.stdout.write(f"[OK] Level1Skill: {Level1Skill.objects.count()} seeded")

        # ── Level 1 about cards ──────────────────────────────────────────────
        for label, body, icon_class, display_order in [
            ("Background", "Passionate web developer who enjoys building clean, functional interfaces. Strong interest in UI/UX and bridging design with code.", "fa-solid fa-user", 1),
            ("Skills", "HTML · CSS · JavaScript · Git & GitHub · Figma · Python (Flask) · MySQL", "fa-solid fa-code", 2),
            ("Education", "B.E. Computer Science\nNational Academy of Science and Technology\nDhangadhi, Kailali\nGraduated 2026", "fa-solid fa-graduation-cap", 3),
            ("Interests", "Gaming, creative coding, and exploring modern technologies and design trends.", "fa-solid fa-gamepad", 4),
        ]:
            Level1AboutCard.objects.get_or_create(label=label,
                defaults=dict(body=body, icon_class=icon_class, display_order=display_order))
        self.stdout.write(f"[OK] Level1AboutCard: {Level1AboutCard.objects.count()} seeded")

        # ── Level 2 sidebar profile ──────────────────────────────────────────
        profile, _ = Level2SidebarProfile.objects.update_or_create(
            pk=1,
            defaults=dict(
                title="Level 2 — Full-Stack & Frameworks",
                status="Current",
                updated_date="June 2026",
                hero_tagline="Full-Stack Developer · Building web applications end‑to‑end",
            ),
        )
        self.stdout.write(f"[OK] Level2SidebarProfile: {profile.title} ({profile.status})")

        # ── Level 2 sidebar content blocks ──────────────────────────────────
        Level2SidebarContent.objects.get_or_create(
            order=1,
            defaults=dict(
                description=(
                    "Finished mastering front-end fundamentals and started transitioning into "
                    "full-stack development — APIs, databases, deployment — by building real "
                    "products end to end."
                ),
            ),
        )
        Level2SidebarContent.objects.get_or_create(
            title="Young Minds Creation Pvt. Ltd.",
            defaults=dict(
                icon_class="fa-solid fa-building",
                subtitle="Web Development Intern",
                description="Building full-stack features with Django, React and PostgreSQL while working on live client projects.",
                tag="Active",
                tag_style="active",
                order=2,
            ),
        )
        self.stdout.write(f"[OK] Level2SidebarContent: {Level2SidebarContent.objects.count()} blocks seeded")

        # ── Level 2 skills ────────────────────────────────────────────────────
        for name, order in [("Django", 1), ("Django REST Framework", 2), ("React", 3),
                             ("PostgreSQL", 4), ("Docker", 5), ("AWS", 6)]:
            Level2Skill.objects.update_or_create(name=name, defaults=dict(order=order))
        self.stdout.write(f"[OK] Level2Skill: {Level2Skill.objects.count()} seeded")

        # ── Level 2 milestones ───────────────────────────────────────────────
        for title, period_label, summary, highlights, display_order in [
            ("Internship → Full-Time Transition", "May 2026 — Present",
             "Turning internship learnings into production-grade full-stack features.",
             "Ship REST APIs\nOwn database design\nDeploy to staging", 1),
            ("First Full-Stack Product", "Jun 2026 — Sep 2026",
             "Building a complete product — React UI + Django REST API + PostgreSQL — from scratch.",
             "REST API design\nReact state\nPostgres schema", 2),
        ]:
            Level2Milestone.objects.get_or_create(title=title,
                defaults=dict(period_label=period_label, summary=summary,
                              highlights=highlights, display_order=display_order))
        self.stdout.write(f"[OK] Level2Milestone: {Level2Milestone.objects.count()} seeded")

        # ── Level 2 about cards ───────────────────────────────────────────────
        for label, body, icon_class, display_order in [
            ("Why Full-Stack", "Started by mastering interfaces, then moved to the server side — designing APIs, modelling data and shipping deployed products end to end.", "fa-solid fa-compass", 1),
            ("The Stack", "Django REST Framework for APIs, React for rich frontends and PostgreSQL for persistence — each piece reinforcing the other.", "fa-solid fa-code", 2),
        ]:
            Level2AboutCard.objects.get_or_create(label=label,
                defaults=dict(body=body, icon_class=icon_class, display_order=display_order))
        self.stdout.write(f"[OK] Level2AboutCard: {Level2AboutCard.objects.count()} seeded")

        # ── Shared projects ──────────────────────────────────────────────────
        for title, summary, tech_stack, status_label, level_badge, visible_in_levels, display_order in [
            ("Portfolio Site", "This portfolio — a single-page web app with smooth transitions and a dark-grid UI.", "HTML, CSS, JavaScript", "Live", "Lv.1", "1", 1),
            ("Old Book Store", "A web platform for listing, browsing, buying, and selling second-hand books.", "HTML, CSS, JavaScript, Flask", "WIP", "Lv.1", "1", 2),
            ("TaskFlow API", "A full-stack task management product — React client, Django REST API and PostgreSQL backend.", "React, Django REST Framework, PostgreSQL", "Live", "Lv.2", "1,2", 3),
        ]:
            Project.objects.get_or_create(title=title,
                defaults=dict(summary=summary, tech_stack=tech_stack, status_label=status_label,
                              level_badge=level_badge, visible_in_levels=visible_in_levels,
                              display_order=display_order))
        self.stdout.write(f"[OK] Project: {Project.objects.count()} seeded")

        # ── Contact links ────────────────────────────────────────────────────
        for label, value, url, icon_class, display_order in [
            ("Email", "kaustubh@example.com", "mailto:kaustubh@example.com", "fa-solid fa-envelope", 1),
            ("GitHub", "github.com/kaustubhpant", "https://github.com/kaustubhpant", "fa-brands fa-github", 2),
            ("LinkedIn", "linkedin.com/in/kaustubhpant", "https://linkedin.com/in/kaustubhpant", "fa-brands fa-linkedin", 3),
        ]:
            ContactLink.objects.get_or_create(label=label,
                defaults=dict(value=value, url=url, icon_class=icon_class, display_order=display_order))
        self.stdout.write(f"[OK] ContactLink: {ContactLink.objects.count()} seeded")

        self.stdout.write(self.style.SUCCESS("[OK] Seed completed successfully."))
