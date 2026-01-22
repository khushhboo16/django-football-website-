from __future__ import annotations
from datetime import date
from pydoc import describe
#from turtle import heading
#from turtle import heading
from unicodedata import category, name
from django.db import models
# from .storage import OverwriteStorage
from PIL import Image
from .storage import OverwriteStorage
# main/models.py (top of file)
  # optional but fine to keep
import re, secrets, string

from django.utils import timezone
from django.urls import reverse
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils.functional import cached_property   # <-- ADD/KEEP THIS ABOVE USE

# ikf/main/models.py


import re, secrets, string
from typing import Optional

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.functional import cached_property

# ------------ Registry of onboarding-capable fields (RepTemplate field names) ------------
# Edit this list anytime; labels are used in Admin checkboxes.
ONBOARDING_FIELDS = [
    ("rep_logo", "Rep logo"),
    ("rep_banner", "Rep banner"),
    ("players_bg", "Players background"),
    ("content", "Intro / long description (HTML)"),
    ("cities_of_operation", "Cities of operation"),
    ("website_url", "Website URL"),
    ("rep_opinion", "Rep opinion"),
    ("rep_category", "Rep category"),
    ("rep_category_brief", "Rep category brief"),
    ("csr_activities", "CSR activities"),
    ("ikf_activities", "IKF activities"),
    ("rep_founder", "Founder name"),
    ("theme", "Theme (enum)"),
    ("brand_color", "Brand color (#HEX)"),
    ("hero_bg_color", "Hero background color (#HEX)"),
    ("card_color", "Card color (#HEX)"),
    ("text_color", "Text color (#HEX)"),
    ("show_pills", "Show pills (toggle)"),
    ("show_stats", "Show stats (toggle)"),
    ("stat1_value", "Stat 1 value"),
    ("stat1_label", "Stat 1 label"),
    ("stat2_value", "Stat 2 value"),
    ("stat2_label", "Stat 2 label"),
    ("stat3_value", "Stat 3 value"),
    ("stat3_label", "Stat 3 label"),
    ("stat4_value", "Stat 4 value"),
    ("stat4_label", "Stat 4 label"),
    # Uncomment if you ever want login fields in onboarding:
    # ("username", "Username"),
    # ("password", "Password"),
]
FIELD_SLUGS = [s for s, _ in ONBOARDING_FIELDS]

# ---- Simple CSV (pipe-delimited) helpers so we don't rely on JSON ----
_DELIM = "|"

def _split_csv(s: str) -> list[str]:
    """Parse pipe-delimited string into a list, deduping while preserving order."""
    if not s:
        return []
    out, seen = [], set()
    for part in (p.strip() for p in s.split(_DELIM)):
        if part and part not in seen:
            seen.add(part)
            out.append(part)
    return out

def _split_csv_raw(s: str) -> list[str]:
    """Parse without dedup (used in validation to detect duplicates)."""
    if not s:
        return []
    return [p.strip() for p in s.split(_DELIM) if p.strip()]

def _join_csv(items) -> str:
    """Join items into pipe-delimited string, removing empties and duplicates."""
    out, seen = [], set()
    for x in (str(i).strip() for i in (items or [])):
        if x and x not in seen:
            seen.add(x)
            out.append(x)
    return _DELIM.join(out)


# =========================
# Plans / Status (no JSON)
# =========================
class Status(models.Model):
    """
    Plan config that the main admin edits: which fields are enabled and their order.
    Example names: premium / normal / basic
    """
    name = models.SlugField(
        max_length=32,
        unique=True,
        help_text="Lowercase key (e.g. premium, normal). Must match RepTemplate.next_status.",
    )
    label = models.CharField(
        max_length=64,
        default="",
        help_text="Friendly name shown to reps (how this plan appears in the UI).",
    )

    # Store enabled fields AND their order in one CSV string (pipe-delimited).
    # Example: "rep_logo|rep_banner|content"
    enabled_fields_csv = models.TextField(default="", blank=True)

    class Meta:
        verbose_name = "Status (Plan)"
        verbose_name_plural = "Statuses (Plans)"

    def __str__(self) -> str:  # pragma: no cover
        return self.label or self.name

    # ----- properties your forms/admin use -----
    @property
    def enabled_fields(self) -> list[str]:
        return _split_csv(self.enabled_fields_csv)

    @enabled_fields.setter
    def enabled_fields(self, value) -> None:
        self.enabled_fields_csv = _join_csv(value)

    # For compatibility with previous API name:
    def ordered_enabled_fields(self) -> list[str]:
        return self.enabled_fields

    def export_schema(self) -> dict:
        ef = self.enabled_fields
        return {"enabled": list(ef), "order": list(ef)}

    # ----- validation + helpers -----
    def clean(self) -> None:
        # normalize name
        if self.name:
            self.name = (self.name or "").lower()

        raw = _split_csv_raw(self.enabled_fields_csv)

        # unknown fields?
        unknown = set(raw) - set(FIELD_SLUGS)
        if unknown:
            raise ValidationError(f"Unknown field(s): {', '.join(sorted(unknown))}")

        # duplicates?
        if len(raw) != len(set(raw)):
            raise ValidationError("enabled_fields contains duplicates; each field may appear once.")


# =========================
# Rep template + related
# =========================
class RepTemplate(models.Model):
    STATUS_CHOICES = [
        ("premium", "Premium"),
        ("normal", "Normal"),
        ("basic",  "Basic"),
        ("other",  "Other"),
    ]
    THEME_CHOICES = [
        ("yellow",  "Yellow / Navy (default)"),
        ("red",     "Red / Charcoal"),
        ("pink",    "Pink / Midnight"),
        ("emerald", "Emerald / Slate"),
        ("blue",    "Blue / Dark"),
        ("custom",  "Custom (use colors below)"),
    ]

    # identity
    rep_name      = models.CharField(max_length=100, default="Default Rep")
    rep_num       = models.CharField(max_length=100, default="0")
    template_link = models.CharField(max_length=100)

    # visuals
    rep_logo   = models.ImageField(upload_to="rep_logos/", blank=True, null=True)
    rep_banner = models.ImageField(upload_to="rep_banners/", blank=True, null=True)
    players_bg = models.ImageField(upload_to="rep_players_bg/", blank=True, null=True)

    # content / meta
    content             = models.TextField(blank=True, help_text="Intro/long description. HTML allowed.")
    next_status         = models.CharField(max_length=20, choices=STATUS_CHOICES)
    username            = models.CharField(max_length=100, blank=True, null=True)
    password            = models.CharField(max_length=100, blank=True, null=True)
    cities_of_operation = models.CharField(max_length=255, blank=True)
    website_url         = models.URLField(blank=True)
    rep_opinion         = models.TextField(blank=True)
    rep_category        = models.CharField(max_length=100, blank=True)
    rep_category_brief  = models.TextField(blank=True)
    csr_activities      = models.TextField(blank=True)
    ikf_activities      = models.TextField(blank=True)
    rep_founder         = models.CharField(max_length=120, blank=True)

    # theming / toggles
    theme        = models.CharField(max_length=20, choices=THEME_CHOICES, default="yellow")
    brand_color  = models.CharField(max_length=7, blank=True, help_text="#HEX, used when theme = custom")
    hero_bg_color= models.CharField(max_length=7, blank=True, help_text="#HEX, used when theme = custom")
    card_color   = models.CharField(max_length=7, blank=True, help_text="#HEX, used when theme = custom")
    text_color   = models.CharField(max_length=7, blank=True, help_text="#HEX, used when theme = custom")

    show_pills   = models.BooleanField(default=False)
    show_stats   = models.BooleanField(default=False)

    # editable stats
    stat1_value  = models.CharField(max_length=40, blank=True)
    stat1_label  = models.CharField(max_length=80, blank=True)
    stat2_value  = models.CharField(max_length=40, blank=True)
    stat2_label  = models.CharField(max_length=80, blank=True)
    stat3_value  = models.CharField(max_length=40, blank=True)
    stat3_label  = models.CharField(max_length=80, blank=True)
    stat4_value  = models.CharField(max_length=40, blank=True)
    stat4_label  = models.CharField(max_length=80, blank=True)

    # secure onboarding link token
    onboarding_token = models.CharField(max_length=24, blank=True, editable=False, unique=True)

    # submission & approval workflow
    is_submitted = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(blank=True, null=True)
    is_locked    = models.BooleanField(default=False)

    is_approved = models.BooleanField(default=False, db_index=True)
    approved_at = models.DateTimeField(blank=True, null=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="rep_approvals"
    )

    created_at = models.DateTimeField(default=timezone.now, editable=False)

    # optional: keep a snapshot of the plan schema used at submit time
    onboarding_schema_snapshot = models.TextField(blank=True, null=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.rep_name} ({self.template_link})"

    @property
    def theme_class(self) -> str:
        return f"theme-{self.theme or 'yellow'}"

    @property
    def is_live(self) -> bool:
        return bool(self.is_approved)

    # Map string next_status -> Status instance
    @cached_property
    def plan(self) -> Optional["Status"]:
        try:
            return Status.objects.get(name=(self.next_status or "").lower())
        except Status.DoesNotExist:
            return None

    # token helpers
    def _gen_onboarding_token(self) -> str:
        base = re.sub(r"[^a-z0-9]", "", (self.rep_name or "rep").lower())[:4] or "rep"
        def rnd8() -> str:
            return "".join(secrets.choice(string.digits) for _ in range(8))
        token = (base + rnd8())[:24]
        Model = type(self)
        while Model.objects.filter(onboarding_token=token).exists():
            token = (base + rnd8())[:24]
        return token

    def save(self, *args, **kwargs) -> None:
        if not self.onboarding_token:
            self.onboarding_token = self._gen_onboarding_token()
        super().save(*args, **kwargs)

    # URLs (ensure you have matching urlpattern names in urls.py)
    def get_onboarding_path(self):
        return reverse("rep_onboarding", args=[self.onboarding_token])

    def get_onboarding_url(self, request):
        return request.build_absolute_uri(self.get_onboarding_path())

    def get_public_path(self):
        return reverse("rep_public", args=[self.template_link])

    def get_preview_path(self):
        return reverse("rep_preview", args=[self.onboarding_token])

    def get_preview_url(self, request):
        return request.build_absolute_uri(self.get_preview_path())

from django.db import models

class Career360Partner(models.Model):
    name = models.CharField(max_length=120, unique=True)
    logo = models.ImageField(upload_to="career360/partners/", blank=True, null=True)
    description = models.TextField()
    website_url = models.URLField(blank=True, null=True)

    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

from django.db import models
from django.urls import reverse

class MessageWeblink(models.Model):
    code = models.SlugField(max_length=60, unique=True)
    heading = models.CharField(max_length=200)
    heading_hi = models.CharField(max_length=200, blank=True)

    outro_en = models.TextField(blank=True)
    outro_hi = models.TextField(blank=True)

    message_en = models.TextField(blank=True)
    message_hi = models.TextField(blank=True)

    venue = models.TextField(blank=True)
    reporting_time = models.CharField(max_length=80, blank=True)
    event_date = models.CharField(max_length=80, blank=True)
    map_link = models.URLField(blank=True)

    guidelines_en = models.TextField(blank=True, help_text="One guideline per line.")
    guidelines_hi = models.TextField(blank=True, help_text="One guideline per line.")

    whatsapp_number = models.CharField(max_length=40, blank=True)
    consent_form_link = models.URLField(blank=True)

    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.code} — {self.heading}"

    # ✅ THIS is what admin will use for "View page"
    def get_absolute_url(self):
        # If your public url is: http://localhost:8000/smseast/
        return reverse("message_weblink", kwargs={"code": self.code})

        # If your public url is: http://localhost:8000/weblink/smseast/
        # return reverse("message_weblink", kwargs={"code": self.code})

from django.db import models
from django.urls import reverse
import re


class ConsentNocWeblink(models.Model):
    # URL: /noc/<code>/
    code = models.SlugField(max_length=60, unique=True)

    # Watermark/logo (paste a full URL in admin)
    # Example: https://indiakhelofootball.com/static/images/ikf_watermark.png
    watermark_logo_url = models.URLField(blank=True)

    # Top headings
    title = models.CharField(max_length=250, default="", blank=True)

    event_name = models.CharField(max_length=250, blank=True)

    # Labels + values
    venue_label = models.CharField(max_length=50, default="Venue:")
    venue_value = models.TextField(blank=True)

    date_label = models.CharField(max_length=50, default="Date:")
    date_value = models.CharField(max_length=100, blank=True)

    # Full intro paragraph (store as one text field)
    intro_text = models.TextField(blank=True)

    # Section headings (backend controlled)
    player_details_heading = models.CharField(max_length=120, default="PLAYER DETAILS")
    declaration_heading = models.CharField(max_length=120, default="DECLARATION & CONSENT")
    guardian_heading = models.CharField(max_length=180, default="PARENT / GUARDIAN DECLARATION")

    # Player fields (backend controlled)
    # Put one per line:
    # Player Name:
    # Age / Date of Birth:
    # Parent / Guardian Name:
    player_fields = models.TextField(
        blank=True,
        help_text="One field per line. Example: Player Name:"
    )

    # Declaration lead line (backend controlled)
    declaration_lead = models.TextField(
        blank=True,
        help_text='Example: "By signing this NOC, the participant and/or parent/guardian confirms and agrees to the following:"'
    )

    # Declaration points from backend (one point per line)
    # You can paste numbered points OR non-numbered points.
    declaration_points = models.TextField(
        blank=True,
        help_text="One point per line. You can paste '1. ...' or just '...'."
    )

    # Guardian paragraph (backend controlled)
    guardian_text = models.TextField(blank=True)

    # Signature fields (backend controlled)
    signature_fields = models.TextField(
        blank=True,
        help_text="One field per line. Example: Signature of Parent/Guardian:"
    )

    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.code} — {self.title}"

    def get_absolute_url(self):
        return reverse("noc_page", kwargs={"code": self.code})

    # ---------- helpers for template ----------

    def player_field_lines(self):
        return [x.strip() for x in (self.player_fields or "").splitlines() if x.strip()]

    def signature_field_lines(self):
        return [x.strip() for x in (self.signature_fields or "").splitlines() if x.strip()]

    def declaration_items(self):
        """
        Converts declaration_points text -> clean list items for <ol>.
        If admin pasted "1. text", "2) text", "3 - text" etc, we strip the numbering.
        This gives perfect PDF-like wrapping/indent.
        """
        items = []
        for raw in (self.declaration_points or "").splitlines():
            line = raw.strip()
            if not line:
                continue
            # remove common numbering prefixes: "1.", "1)", "1 -", "1:"
            line = re.sub(r"^\s*\d+\s*[\.\)\-\:]\s*", "", line)
            items.append(line)
        return items


PAGE_CHOICES = [
    # Home
    ("home", "Home"),

    # Social Impact
    ("dashboard", "Desi Messi Tracker"),
    ("supporters", "Annual Impact"),
    ("international-alliance", "Faces of Change: Human Stories"),
    ("football-education", "Democratizing the Dream"),
    ("woman-empowerment", "Empowering Her Through Football"),
    ("career360vision", "Football as a Career Enabler"),
    ("Donate", "Get Involved / Donate"),

    # ✅ Add this (Anaya page)
    ("anaya_goal", "Anaya – Goal for a Cause"),

    # Footprint Project
    ("professional_pathway", "Scout on Wheel"),
    ("invest-social-impact", "North East Rising"),

    # IKF Trials
    ("IkfTrials", "About Trials"),
    ("season5", "Season 5 (Ongoing)"),
    ("calender", "Calendar"),
    ("support-ikf", "Season 5 Finals"),

    # Global Pathways / Clubs links
    ("internationalpartners", "IKF Global Alliances / International Clubs & Academies"),

    # IKF Scouting
    ("discovery_call", "Scouting Certification"),
    ("scoutingasservice", "Scouting as Service"),
    ("scoutingatschools", "Session Plans by Scouts"),
    ("scoutingcommunity", "Scout Network & Community"),

    # IKF 360
    ("career360parentsplayers", "Parents SOP"),
    ("career360becomepartner", "Become Partner"),
    ("career360", "Field Of Dreams"),
    ("playabroad", "Job/Apprenticeship Program"),
    ("career360faq", "Partner Ecosystem"),

    # IKF Network
    ("rep_landing", "Regional Execution Partners"),
    ("academy-partners", "Academy Partners"),
    ("clubs", "Indian Clubs & Academies"),
    ("state-association-partners", "State Association Partners"),
    ("lawyer_landing", "Legal Partners"),
    ("associate_tournamentorganizer", "Tournament Organizer"),
    ("request_for_player", "Request For Player"),
    ("career360impactinaction", "Partnership Guidelines"),

    # About Us
    ("team-behind-ikf", "Meet The Team"),
    ("ikfinnews", "IKF In News"),
]


class PageContent(models.Model):
    page_key = models.CharField(
        max_length=64,
        unique=True,
        choices=PAGE_CHOICES,
        help_text="Must match the URL name, e.g. 'woman-empowerment', 'career360'."
    )

    # auto-filled so you don't have to manage it
    admin_label = models.CharField(max_length=150, blank=True)

    def save(self, *args, **kwargs):
        if not self.admin_label:
            self.admin_label = f"{self.get_page_key_display()} Images"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.admin_label} ({self.page_key})"


class PageImage(models.Model):
    page = models.ForeignKey(
        PageContent,
        related_name="images",
        on_delete=models.CASCADE,
        null=True,   # keep True if you already have old rows
        blank=True,
    )
    image = models.ImageField(upload_to="page_images/")
    caption = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["page", "created_at"]

    def __str__(self):
        label = self.page.admin_label if self.page else "No page"
        cap = self.caption[:40] if self.caption else "Image"
        return f"{label} – {cap}"

from django.db import models
from django.utils.text import slugify

class StateAssociationPartner(models.Model):
    lang = models.CharField(max_length=5, default='en', db_index=True)

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)

    logo = models.ImageField(upload_to='partners/state_associations/', blank=True, null=True)

    short_description = models.TextField(blank=True)
    about = models.TextField(blank=True)

    state_name = models.CharField(max_length=120, blank=True)
    website = models.URLField(blank=True)

    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=50, blank=True)

    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:240]
            slug = base
            i = 1
            while StateAssociationPartner.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                i += 1
                slug = f"{base}-{i}"
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
import re
from django.db import models
from django.core.exceptions import ValidationError

# If PageContent is in the same file, don't import it.
# If it's in another file, import correctly:
# from .models import PageContent

def _extract_youtube_id(url_or_id: str) -> str:
    if not url_or_id:
        return ""
    s = (url_or_id or "").strip()

    # direct id
    if "http" not in s and "/" not in s and "?" not in s and "&" not in s:
        return s

    patterns = [
        r"v=([^&]+)",
        r"youtu\.be/([^?&/]+)",
        r"youtube\.com/embed/([^?&/]+)",
        r"youtube\.com/shorts/([^?&/]+)",
    ]
    for p in patterns:
        m = re.search(p, s)
        if m:
            return m.group(1)
    return ""


class ScoutOnWheelsMedia(models.Model):
    """
    Media entries for Scout on Wheels page.
    Currently: YouTube video support.
    (You can extend later for more video links)
    """
    page = models.ForeignKey(
        PageContent,
        on_delete=models.CASCADE,
        related_name="sow_media"
    )

    title = models.CharField(max_length=200, blank=True)

    youtube_url_or_id = models.CharField(
        max_length=300,
        help_text="Paste full YouTube URL OR just the video id."
    )

    youtube_id = models.CharField(max_length=32, blank=True, editable=False)

    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "-created_at"]
        verbose_name = "Scout on Wheels Media"
        verbose_name_plural = "Scout on Wheels Media"

    def clean(self):
        vid = _extract_youtube_id(self.youtube_url_or_id)
        if not vid:
            raise ValidationError("Please enter a valid YouTube URL or video ID.")
        self.youtube_id = vid

    def save(self, *args, **kwargs):
        self.youtube_id = _extract_youtube_id(self.youtube_url_or_id)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.page.page_key} | {self.title or self.youtube_id}"

from django.db import models

class ScoutOnWheel(models.Model):
    """
    One parent row for the page (AP Pilot).
    Keeps things clean and grouped in admin.
    """
    title = models.CharField(max_length=120, default="Scout on Wheel – Andhra Pradesh Pilot")
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class ScoutOnWheelImage(models.Model):
    page = models.ForeignKey(ScoutOnWheel, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="scoutonwheel/glimpses/")
    caption = models.CharField(max_length=140, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("sort_order", "-created_at")

    def __str__(self):
        return f"Image #{self.id} ({self.page_id})"


class ScoutOnWheelMediaArticle(models.Model):
    page = models.ForeignKey(ScoutOnWheel, on_delete=models.CASCADE, related_name="articles")
    title = models.CharField(max_length=160)
    source = models.CharField(max_length=120, blank=True)  # e.g. "Raj News Telugu"
    link = models.URLField()
    cover_image = models.ImageField(upload_to="scoutonwheel/media/", blank=True, null=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("sort_order", "-created_at")

    def __str__(self):
        return self.title

class StateAssociationPartnerStat(models.Model):
    partner = models.ForeignKey(
        StateAssociationPartner,
        on_delete=models.CASCADE,
        related_name="stats"
    )
    label = models.CharField(max_length=120)      # e.g., "Districts Covered"
    value = models.CharField(max_length=120)      # e.g., "18"
    note = models.CharField(max_length=160, blank=True)  # optional small note
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return f"{self.partner.name} - {self.label}"

# main/models.py
class Lawyer(models.Model):
    name = models.CharField(max_length=200)
    template_link = models.SlugField(unique=True, help_text="Used in the URL, e.g. /lawyer/<template_link>/")
    photo = models.ImageField(upload_to="media/ui/lawyers/", blank=True, null=True)

    # IMPORTANT: map to the existing DB column 'expertise'
    expertise_area = models.CharField(
        max_length=200,
        blank=True,
        default="",
        db_column="expertise",
    )

    city = models.CharField(max_length=100, blank=True, default="")
    linkedin_url = models.URLField(blank=True, default="")
    is_featured = models.BooleanField(default=False)

    from django.utils import timezone
    created_at = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        ordering = ["name"]




class RepHighlight(models.Model):
    rep   = models.ForeignKey(RepTemplate, on_delete=models.CASCADE, related_name="highlights")
    title = models.CharField(max_length=120)
    text  = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["order"]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.order}. {self.title}"


class RepPlayer(models.Model):
    rep      = models.ForeignKey(RepTemplate, on_delete=models.CASCADE, related_name="players")
    order    = models.PositiveIntegerField(default=1)
    name     = models.CharField(max_length=120)
    subtitle = models.CharField(max_length=160, blank=True)
    photo    = models.ImageField(upload_to="rep_players/", blank=True, null=True)
    # description for the modal (bio / achievements, free text)
    bio      = models.TextField(blank=True)

    class Meta:
        ordering = ["order"]

    def __str__(self) -> str:  # pragma: no cover
        return self.name


class RepSocialLink(models.Model):
    PLATFORM_CHOICES = [
        ("website",   "Website"),
        ("instagram", "Instagram"),
        ("facebook",  "Facebook"),
        ("twitter",   "X/Twitter"),
        ("youtube",   "YouTube"),
        ("linkedin",  "LinkedIn"),
        ("other",     "Other"),
    ]
    rep      = models.ForeignKey(RepTemplate, on_delete=models.CASCADE, related_name="socials")
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    url      = models.URLField()

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.get_platform_display()} - {self.url}"

















# Create your models here.
class Lang(models.Model):
    id = models.CharField(max_length=100, primary_key=True, db_index=True)
    lang = models.CharField(max_length=100,)


class MasterSeason(models.Model):
    id = models.CharField(max_length=100, primary_key=True)
    en = models.CharField(max_length=100, null=True)
    year = models.IntegerField(null=True)
    include = models.BooleanField(null=True, default=False, db_index=True)

    def __repr__(self) -> str:
        return str(self.en)

    def __str__(self) -> str:
        return str(self.en)
    
from django.db import models

from django.db import models

from django.db import models

class FAQItem(models.Model):  # renamed earlier from FAQ
    class Page(models.TextChoices):
        SCOUT_ON_WHEELS = "sow", "Scout on Wheels"
        NORTH_EAST_RISING = "ner", "North East Rising"

    LANG_CHOICES = [
        ("en", "English"),
        ("hi", "Hindi"),
        ("te", "Telugu"),
    ]

    # NEW: which page these FAQs belong to
    page = models.CharField(
        max_length=3,
        choices=Page.choices,
        default=Page.SCOUT_ON_WHEELS,
        db_index=True,
    )

    question = models.CharField(max_length=255)
    answer = models.TextField()

    language = models.CharField(
        max_length=8,
        choices=LANG_CHOICES,
        default="en",
        db_index=True,
    )
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Footprint FAQ"            # singular in admin
        verbose_name_plural = "Footprint FAQs"    # plural in admin left nav
        indexes = [
            models.Index(fields=["page", "language", "is_active"]),
        ]

    def __str__(self):
        # helpful when scanning in admin
        return f"[{self.get_page_display()} – {self.language}] {self.question}"






class MasterState(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    name = models.CharField(max_length=200, null=True, db_index=True)
    country_id = models.CharField(max_length=300, null=True)
    include = models.BooleanField(null=True, default=False, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language", on_delete=models.SET_NULL, db_index=True)

    def __repr__(self) -> str:
        return str(self.name)

    def __str__(self) -> str:
        return str(self.name)


class MasterIkfSeasonUi(models.Model):
    id = models.CharField(primary_key=True, max_length=200, db_index=True,)
    name = models.CharField(max_length=200, null=True, db_index=True)

    include = models.BooleanField(null=True, default=False, db_index=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/masterikfseasonui', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language", on_delete=models.SET_NULL, db_index=True)

    def __repr__(self) -> str:
        return str(self.name)

    def __str__(self) -> str:
        return str(self.name)


class MasterCity(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    city = models.CharField(max_length=200, null=True, db_index=True)
    # state_id=models.IntegerField(null=True)
    state = models.ForeignKey(
        MasterState, null=True, verbose_name="State ID", on_delete=models.SET_NULL, db_index=True)
    include = models.BooleanField(null=True, default=False, db_index=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/mastercity', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language", on_delete=models.SET_NULL, db_index=True)

    def __repr__(self) -> str:
        return str(self.city)

    def __str__(self) -> str:
        return str(self.city)

    class Meta:
        verbose_name = ("Master City")
        verbose_name_plural = ("Master Cities")


class MasterPosition(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    position = models.CharField(max_length=200, null=True, db_index=True)
    label = models.CharField(max_length=200, null=True, db_index=True)
    type = models.CharField(max_length=200, null=True, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language", on_delete=models.SET_NULL, db_index=True)

    def __repr__(self) -> str:
        return str(self.label)

    def __str__(self) -> str:
        return str(self.label)


class MasterLabels(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(
        max_length=200, null=True, db_index=True, blank=True)
    label = models.TextField(null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language", on_delete=models.SET_NULL, db_index=True)

    extrainfo = models.CharField(max_length=200, null=True)


class HomeImages(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Navbar(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)

    name = models.CharField(max_length=200, null=True, blank=True,)
    urlitem = models.CharField(max_length=200, null=True, blank=True,)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

# app: partners (or any app you prefer)

from django.db import models

class PartnerInterest(models.Model):
    org_name       = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=150)
    email          = models.EmailField()
    city           = models.CharField(max_length=120, blank=True)
    focus_areas    = models.CharField(max_length=200, blank=True)
    message        = models.TextField(blank=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    created_at     = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.org_name} — {self.contact_person}"

class HomeBanner(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/homebanner', null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    heading_1 = models.CharField(max_length=200, null=True, blank=True,)
    heading_2_colored = models.CharField(
        max_length=200, null=True, blank=True,)

    description = models.TextField(null=True, blank=True)
    button1_text = models.CharField(max_length=100, null=True, blank=True)
    button2_text = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class AboutUs(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic_1 = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/aboutus', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Winners(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/winners', null=True, blank=True)
    category = models.ForeignKey(
        MasterPosition, null=True, verbose_name="masterpostion", on_delete=models.SET_NULL, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    workshop_scholarship = models.BooleanField(null=True, default=False, db_index=True)
    trials_scholarship = models.BooleanField(null=True, default=False, db_index=True)
    season = models.CharField(max_length=10, null=True, blank=True,db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Partners(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/partners', null=True, blank=True)
    description = models.TextField(max_length=1000, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Initiatives(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/initiatives', null=True, blank=True)
    description = models.CharField(max_length=1000, null=True, blank=True,)
    initiative_href = models.CharField(max_length=200, null=True, blank=True,)
    button_text = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class MoreaboutIKF(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/initiatives', null=True, blank=True)
    description = models.CharField(max_length=1000, null=True, blank=True,)
    initiative_href = models.CharField(max_length=200, null=True, blank=True,)
    button_text = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Buttons_IKF_FOR_ALL(models.Model):
    id = models.CharField(max_length=200, primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    button_text = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Photos_IKF_FOR_ALL(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    relationkey = models.ForeignKey(
        Buttons_IKF_FOR_ALL, null=True, verbose_name="primary relation", on_delete=models.SET_NULL, db_index=True)
    relationkeysecondary = models.ForeignKey(
        Buttons_IKF_FOR_ALL, null=True, blank=True, verbose_name="secondary relation", related_name='relationkeysecondary1', on_delete=models.SET_NULL, db_index=True)
    relationkeytertiary = models.ForeignKey(
        Buttons_IKF_FOR_ALL, null=True, blank=True, verbose_name="tertiary relation", related_name='relationkeytertiary1', on_delete=models.SET_NULL, db_index=True)
    relationkeyquaternary = models.ForeignKey(
        Buttons_IKF_FOR_ALL, null=True, blank=True, verbose_name="quaternary relation", related_name='relationkeyquaternary', on_delete=models.SET_NULL, db_index=True)
    relationkeyfifth = models.ForeignKey(
        Buttons_IKF_FOR_ALL, null=True, blank=True, verbose_name="fifth relation", related_name='relationkeyfifth', on_delete=models.SET_NULL, db_index=True)
    relationkeysixth = models.ForeignKey(
        Buttons_IKF_FOR_ALL, null=True, blank=True, verbose_name="sixth relation", related_name='relationkeysixth', on_delete=models.SET_NULL, db_index=True)

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/photos', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class News(models.Model):

    class NewsType(models.TextChoices):
        Trials = 'Trials', 'Trial' 
        Workshop = 'Workshop', 'Workshops'
        Social_Impact = 'Social Impact', 'SocialImpact'
        Partners = 'Partners', 'Partner'
        Career360 = 'Career360', 'Career 360'
        Scouting = 'Scouting' , 'Scoutings'


    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/news', null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    heading = models.TextField(max_length=200, null=True, blank=True,)
    description = models.TextField(max_length=1000, null=True, blank=True,)
    date = models.DateField(null=True, blank=True,)
    publisher = models.TextField(max_length=200, null=True, blank=True,)
    priority = models.BooleanField(default=False, verbose_name="High Priority?")
    type = models.CharField(max_length=200, null=True, blank=True, choices=NewsType.choices, default=NewsType.Trials)
    link = models.CharField(max_length=200, null=True, blank=True,)


    # year = models.IntegerField(null=True, blank=True,)
    button_text = models.CharField(max_length=100, null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )
    attr5 = models.CharField(max_length=200, null=True, blank=True, )

class WorkshopNews(models.Model):
    
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/news', null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    heading = models.TextField(max_length=200, null=True, blank=True,)
    description = models.TextField(max_length=1000, null=True, blank=True,)
    date = models.DateField(null=True, blank=True,)

    # year = models.IntegerField(null=True, blank=True,)
    button_text = models.CharField(max_length=100, null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )
    attr5 = models.CharField(max_length=200, null=True, blank=True, )

class WorkshopInternationalLogo(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Clubs_Partners', null=True, blank=True)
    button1_text = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )
class Tab(models.Model):
    id = models.CharField(max_length=100, primary_key=True, db_index=True)
    tab = models.CharField(max_length=200, null=True, db_index=True)
    extra = models.CharField(max_length=200, null=True, db_index=True)


class SubTab(models.Model):
    id = models.CharField(max_length=100, primary_key=True, db_index=True)
    subtab = models.CharField(max_length=200, null=True, db_index=True)
    tab = models.ForeignKey(
        Tab, null=True, verbose_name="tab", on_delete=models.SET_NULL, db_index=True)


class AboutTrials_BannerPhoto(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/bannerphoto', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)


class ActiveStatusNav(models.Model):
    id = models.CharField(primary_key=True, max_length=200, db_index=True)


class TrialsAndInitiativeType(models.Model):
    id = models.CharField(primary_key=True, max_length=200, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)


class TrialsAndInitiativeNav(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=1000, null=True, blank=True,)
    href = models.CharField(max_length=100, null=True, blank=True,)
    description = models.TextField(null=True, blank=True)
    bottomtext = models.TextField(null=True, blank=True)
    listtext = models.TextField(null=True, blank=True)
    pagetype = lang = models.ForeignKey(
        TrialsAndInitiativeType, null=True, verbose_name="TrialsAndInitiativeType", on_delete=models.SET_NULL, db_index=True)
    activestatus = models.ForeignKey(
        ActiveStatusNav, null=True, verbose_name="ActiveStatusNav", on_delete=models.SET_NULL, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)

    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/TrialsAndInitiativeNavFolder', null=True, blank=True)


class AboutTrials_Feature(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Features', null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    description = models.CharField(max_length=1000, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Season1_Feature(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Season1', null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    description = models.CharField(max_length=1000, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Season1_Tabs(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=1000, null=True, blank=True,)
    description = models.TextField(null=True, blank=True)
    bottomtext = models.TextField(null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)

    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Season2_Tabs(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=1000, null=True, blank=True,)
    description = models.TextField(null=True, blank=True)
    bottomtext = models.TextField(null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)

    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Season1_Bottom(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    description = models.CharField(max_length=1000, null=True, blank=True,)
    button_text = models.CharField(max_length=100, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class About_section1(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading1 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph1 = models.TextField(null=True, blank=True,)
    heading2 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph2 = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class About_TeamAdvisors(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    name = models.CharField(max_length=200, null=True, blank=True,)
    post = models.CharField(max_length=100, null=True, blank=True,)
    about = models.CharField(max_length=500, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Team1', null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class About_TeamCore_Team(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    name = models.CharField(max_length=200, null=True, blank=True,)
    post = models.CharField(max_length=100, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Team2', null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class About_OURTEAM_of_IkF(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    name = models.CharField(max_length=200, null=True, blank=True,)
    post = models.CharField(max_length=100, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Team3', null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class IKF_Tech1(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class IKF_Tech2(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class IKF_Tech3(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class IKF_Tech4(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

from django.db import models

class HomePageClub(models.Model):
    name = models.CharField(max_length=255)
    pic = models.ImageField(upload_to='home_page_clubs/', blank=True, null=True)

    def __str__(self):
        return self.name

class Regional_Partners1(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.TextField( null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Regional_Partners', null=True, blank=True)
    button1_text = models.TextField(null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class National_Partners1(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/National_Partners', null=True, blank=True)
    button1_text = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class International_Partners1(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/International_Partners', null=True, blank=True)
    button1_text = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Corporate_Partners1(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Corporate_Partners', null=True, blank=True)
    button1_text = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Clubs_Partners1(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Clubs_Partners', null=True, blank=True)
    button1_text = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Playabroad(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    button_text = models.CharField(max_length=200, null=True, db_index=True)
    button_href = models.CharField(max_length=200, null=True, db_index=True)
    content_of_button = models.CharField(
        max_length=10000, null=True, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)

    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class WorkShopsButton(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    button_text = models.CharField(max_length=200, null=True, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class WorkShopsFeatureStrip(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/WorkshopRegFeatureStrip', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TabelWorkshops(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    First_Column = models.CharField(max_length=200, null=True, db_index=True)
    Second_Column = models.CharField(max_length=200, null=True, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class WorkShopsExperts(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading1 = models.CharField(max_length=100, null=True, blank=True,)
    heading2 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=500, null=True, blank=True,)
    button_text = models.CharField(max_length=200, null=True, db_index=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/LearnFromExperts', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class AboutTrials_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Season1_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Season2_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class ScoutingCertification_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class PlayAbroad_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class WorkShops_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class IKF_Technology_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class About_Us_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Reginoal_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class National_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class International_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Corporate_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Clubs(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Season1_Button(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    button_text = models.CharField(max_length=200, null=True, db_index=True)
    button_href = models.CharField(max_length=200, null=True, db_index=True)
    content_of_button = models.CharField(
        max_length=10000, null=True, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)


class Associate_Corporate_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Associate_Philanthropists_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Associate_PSUS_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Associate_Academy_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='academy', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Associate_Corporate_Main(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading1 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph1 = models.CharField(max_length=200, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Associate_Philanthropists_Main(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading1 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph1 = models.CharField(max_length=200, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Associate_PSUS_Main(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading1 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph1 = models.CharField(max_length=200, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Associate_Corporate_Right(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading2 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph2 = models.CharField(max_length=200, null=True, blank=True,)
    button_text = models.CharField(max_length=100, null=True, blank=True)
    href = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Associate_Philanthropists_Right(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading2 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph2 = models.CharField(max_length=200, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Associate_PSUS_Right(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading2 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph2 = models.CharField(max_length=200, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class UpCommingMatchs(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    teamname_1st = models.ForeignKey(
        MasterIkfSeasonUi, null=True, verbose_name="masterikfseason", on_delete=models.SET_NULL, db_index=True,)
    teamname_2nd = models.ForeignKey(
        MasterCity, null=True, verbose_name="mastercity", on_delete=models.SET_NULL, db_index=True,)
    Match_Month = models.CharField(max_length=200, null=True, blank=True,)
    day_remaining = models.IntegerField(null=True, blank=True,)
    date_year = models.IntegerField(null=True, blank=True,)
    Match_Time = models.CharField(max_length=200, null=True, blank=True,)
    Match_City = models.CharField(max_length=200, null=True, blank=True,)
    Team1_pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Team1', null=True, blank=True)
    Team2_pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Team2', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )
    matchdate = models.DateField(db_index=True, null=True, )
    include = models.BooleanField(null=True, default=False, db_index=True)


class TabelSeason2(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    First_Column = models.CharField(max_length=200, null=True, db_index=True)
    Second_Column = models.CharField(max_length=200, null=True, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Season2_Features(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Season1', null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    description = models.CharField(max_length=1000, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TabelScoutingCertification(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    First_Column = models.CharField(max_length=200, null=True, db_index=True)
    Second_Column = models.CharField(max_length=200, null=True, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Scouting_Features(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Season1', null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    description = models.CharField(max_length=1000, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Scouting_Initiatives(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/initiatives', null=True, blank=True)
    description = models.CharField(max_length=1000, null=True, blank=True,)
    initiative_href = models.CharField(max_length=200, null=True, blank=True,)
    button_text = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TabelPlayabroad(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    First_Column = models.CharField(max_length=200, null=True, db_index=True)
    Second_Column = models.CharField(max_length=200, null=True, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Playabroad_Features(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Season1', null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    description = models.CharField(max_length=1000, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Playabroad_Initiatives(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/initiatives', null=True, blank=True)
    description = models.CharField(max_length=1000, null=True, blank=True,)
    initiative_href = models.CharField(max_length=200, null=True, blank=True,)
    button_text = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class NavTabs(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    tab = models.CharField(max_length=200, null=True, blank=True,)
    subtab = models.CharField(max_length=200, null=True, blank=True,)
    tab_href = models.CharField(max_length=200, null=True, blank=True,)
    subtab_href = models.CharField(max_length=200, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TakeaWay1_Corporate(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TakeaWay2_Corporate(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TakeaWay1_Philanthropists(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TakeaWay2_Philanthropists(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TakeaWay1_PSUS(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TakeaWay2_PSUS(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TakeaWay3_PSUS(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class WorkShopsReg_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TabelWorkshopsReg(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    First_Column = models.CharField(max_length=200, null=True, db_index=True)
    Second_Column = models.CharField(max_length=200, null=True, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class WorkShopsRegButton(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    button_text = models.CharField(max_length=200, null=True, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class WorkShopsRegFeatureStrip(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/WorkshopFeatureStrip', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class WorkShopsRegExperts(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading1 = models.CharField(max_length=100, null=True, blank=True,)
    heading2 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=500, null=True, blank=True,)
    button_text = models.CharField(max_length=200, null=True, db_index=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/LearnFromExperts', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Selected_Players_Season1(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    Name = models.CharField(max_length=100, null=True, blank=True,)
    Age = models.CharField(max_length=100, null=True, blank=True,)
    Information = models.TextField(null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Selected_players_season1', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Selected_Players_Season2(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    Name = models.CharField(max_length=100, null=True, blank=True,)
    Age = models.CharField(max_length=100, null=True, blank=True,)
    Information = models.TextField(null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Selected_players_season2', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TakeaWay1_Academy(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TakeaWay2_Academy(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Associate_Clubs_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='Clubs', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class TakeaWay1_Clubs(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class TakeaWay2_Clubs(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class TakeaWay3_Clubs(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class Associate_Clubs_Right(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading2 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph2 = models.CharField(max_length=200, null=True, blank=True,)
    button_text = models.CharField(max_length=100, null=True, blank=True)
    href = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Clubs_Parter_Home(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True)

    # ✅ Fixed ImageField path — no need for 'media/' prefix
    pic = models.ImageField(
        storage=OverwriteStorage(),
        upload_to='media/ui/Clubs',
        null=True,
        blank=True
    )

    lang = models.ForeignKey(
        Lang,
        null=True,
        verbose_name="language21",
        on_delete=models.SET_NULL,
        db_index=True
    )

    is_international = models.BooleanField(default=False)
    is_participated = models.BooleanField(default=True)

    attr1 = models.CharField(max_length=200, null=True, blank=True)
    attr2 = models.CharField(max_length=200, null=True, blank=True)
    attr3 = models.CharField(max_length=200, null=True, blank=True)
    attr4 = models.CharField(max_length=200, null=True, blank=True)


class Clubs_Parter_Season1(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Clubs_Season1', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Clubs_Parter_Season2(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Clubs_Season2', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Season3_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )
class TabelPastTrial(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    First_Column = models.CharField(max_length=200, null=True, db_index=True)
    Second_Column = models.CharField(max_length=200, null=True, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class TabelSeason3(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    First_Column = models.CharField(max_length=200, null=True, db_index=True)
    Second_Column = models.CharField(max_length=200, null=True, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Season3_Features(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Season1', null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    description = models.CharField(max_length=1000, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class Associate_TournamentOrganizer_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='Clubs', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class TakeaWay1_TournamentOrganizer(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class TakeaWay2_TournamentOrganizer(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    paragraph = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class Associate_TournamentOrganizer_Right(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading2 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph2 = models.CharField(max_length=200, null=True, blank=True,)
    button_text = models.CharField(max_length=100, null=True, blank=True)
    href = models.CharField(max_length=100, null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


class Previous_Workshop_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='Previous_Worksho', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class Winners_Workshop_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='Previous_Worksho', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )
class Mentor(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='Previous_Worksho', null=True, blank=True)
    description = models.TextField(null=True, blank=True)

    trials_scholarship = models.BooleanField(null=True, default=False, db_index=True)
    season = models.CharField(max_length=10, null=True, blank=True,db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )
class Testimonials(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='Previous_Worksho', null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    workshop_scholarship = models.BooleanField(null=True, default=False, db_index=True)
    trials_scholarship = models.BooleanField(null=True, default=False, db_index=True)
    season = models.CharField(max_length=10, null=True, blank=True,db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class Clubs_Parter_abouttrials(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Clubs_AboutTrials', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

# 13/apr 
class Youtube(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/youtube', null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    heading = models.TextField(max_length=200, null=True, blank=True,)
    description = models.TextField(max_length=1000, null=True, blank=True,)
    date = models.DateField(null=True, blank=True,)

    # year = models.IntegerField(null=True, blank=True,)
    button_text = models.CharField(max_length=100, null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )
    attr5 = models.CharField(max_length=200, null=True, blank=True, )

class UserFlow_Season3(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading1 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph1 = models.TextField(null=True, blank=True,)
    heading2 = models.CharField(max_length=100, null=True, blank=True,)
    paragraph2 = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class Calendar_Season3(models.Model):
    id=models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    Description = models.TextField(null=True, blank=True,)
    Month = models.CharField(max_length=100, null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class Winners_Season2(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/winners', null=True, blank=True)
    category = models.ForeignKey(
        MasterPosition, null=True, verbose_name="masterpostion", on_delete=models.SET_NULL, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class InstaFeed(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    Link = models.TextField(null=True, blank=True,)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class Photo_Gallery_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class Gallery_Buttons(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    BCity = models.CharField(max_length=200, null=True, blank=True, )
    Bname = models.CharField(max_length=100, null=True, blank=True)
    BBehavior = models.CharField(max_length=100, null=True, blank=True)
    Image = models.ImageField(
        storage=OverwriteStorage(), upload_to='courses', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class Resources(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    document = models.FileField(
        storage=OverwriteStorage(), upload_to='media/ui/downloads', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    link = models.CharField(max_length=300, null=True, blank=True,)
    description = models.CharField(max_length=300, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class SupportedByImages(models.Model):
    id = models.CharField(primary_key=True, db_index=True, max_length=200)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/supportedby', null=True, blank=True)


class SupportedByFinancial(models.Model):
    id = models.CharField(primary_key=True, db_index=True, max_length=200)
    financial_year = models.CharField(max_length=200, null=True, blank=True,)
    order_by = models.IntegerField(null=True, blank=True)

    class Meta:
        ordering = ['order_by']

class SupportedBy(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    logo_pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/supportedby', null=True, blank=True)
    company_name = models.CharField(max_length=200, null=True, blank=True,)
    company_address = models.TextField(max_length=1000, null=True, blank=True,)
    project_brief = models.TextField(max_length=1000, null=True, blank=True,)
    partners = models.TextField(max_length=1000, null=True, blank=True,)
    button_link = models.TextField(max_length=1000, null=True, blank=True,)
    order_by = models.IntegerField(null=True, blank=True)
    button_text = models.CharField(max_length=100, null=True, blank=True)

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )
    attr5 = models.CharField(max_length=200, null=True, blank=True, )

    supported_by_financial = models.ForeignKey(
        SupportedByFinancial, null=True, blank=True, on_delete=models.SET_NULL, db_index=True)

    class Meta:
        ordering = ['order_by']


class Donate_Images(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, )

    size = models.CharField(max_length=100, null=True, blank=True)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='donateus', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language27", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


from django.db import models

class TabelDonate(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    First_Column = models.CharField(max_length=200, null=True, db_index=True)
    Second_Column = models.CharField(max_length=200, null=True, db_index=True)
    
    image = models.ImageField(upload_to='donate_images/', null=True, blank=True)  # ✅ NEW FIELD

    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True)
    attr2 = models.CharField(max_length=200, null=True, blank=True)
    attr3 = models.CharField(max_length=200, null=True, blank=True)
    attr4 = models.CharField(max_length=200, null=True, blank=True)

    def __str__(self):
        return f"{self.First_Column} {self.Second_Column}"




class DonateFeatureStrip(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Donate', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class PaymentFeatureStrip(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Donate', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


from django.db import models

class Donation(models.Model):
    ikfuniqueid = models.CharField(max_length=100, db_index=True, null=True, blank=True)
    name = models.CharField(max_length=255)
    email = models.EmailField()
    mobile = models.CharField(max_length=20)
    amount = models.CharField(max_length=100, blank=True, null=True)
    address = models.TextField()

    photo = models.ImageField(upload_to='donors/', blank=True, null=True)

    order_id = models.CharField(max_length=300, blank=True, null=True)
    status = models.CharField(max_length=10, null=True, blank=True, db_index=True)
    razorpay_unique_id = models.CharField(max_length=200, blank=True, null=True)
    razorpay_order_id = models.CharField(max_length=300, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=300, blank=True, null=True)
    razorpay_signature = models.CharField(max_length=400, blank=True, null=True)

    error_code = models.CharField(max_length=300, blank=True, null=True)
    error_description = models.CharField(max_length=400, blank=True, null=True)
    error_source = models.CharField(max_length=300, blank=True, null=True)
    error_reason = models.CharField(max_length=300, blank=True, null=True)
    error_meta_order_id = models.CharField(max_length=300, blank=True, null=True)
    error_meta_payment_id = models.CharField(max_length=300, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    # ✅ Boolean fields for donation purposes
    future_champions = models.BooleanField(null=True, default=False, db_index=True)
    books_and_boots = models.BooleanField(null=True, default=False, db_index=True)
    heal_to_play = models.BooleanField(null=True, default=False, db_index=True)
    maidaan_ki_rani = models.BooleanField(null=True, default=False, db_index=True)
    that_kicks = models.BooleanField(null=True, default=False, db_index=True)
    ikf_trials = models.BooleanField(null=True, default=False, db_index=True)
    anayas_goal = models.BooleanField(null=True, default=False, db_index=True)

    def __str__(self):
        return self.name




class SupportIkfFeatureStrip(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/WorkshopRegFeatureStrip', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class PartnerSeasonSupportIKF(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/Clubs', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )

class Calender(models.Model):

    class StatusChoices(models.TextChoices):
        DATE_CONFIRMED = 'DATE CONFIRMED', 'Date Confirmed'
        COMPLETED = 'COMPLETED', 'Completed'
        CITY_CONFIRMED = 'CITY CONFIRMED', 'City Confirmed'
        COMING_SOON = 'COMING SOON', 'Coming Soon'

    id = models.BigAutoField(primary_key=True, db_index=True,)
    keydata = models.CharField(max_length=200, null=True, db_index=True,)
    date = models.DateField(null=True, blank=True)
    second_date = models.DateField(null=True, blank=True)
    third_date = models.DateField(null=True, blank=True)
    # date2 = models.DateField(null=True, blank=True)
    project_id=models.IntegerField(null=True,blank=True)
    project=models.CharField(max_length=200, null=True, db_index=True,)
    project_city_id=models.IntegerField(null=True,blank=True)
    project_city=models.CharField(max_length=200, null=True, db_index=True,)
    project_state_id=models.IntegerField(null=True,blank=True)
    project_state=models.CharField(max_length=200, null=True, db_index=True,)
    project_country_id=models.IntegerField(null=True,blank=True)
    project_country=models.CharField(max_length=200, null=True, db_index=True,)

    heading = models.CharField(max_length=100, null=True, blank=True,)
    paragraph = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/calender', null=True, blank=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True,)
    status_date = models.CharField(max_length=200, null=True, blank=True, choices=StatusChoices.choices, default=StatusChoices.DATE_CONFIRMED)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )


from django.db import models

class ContactUs(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    mobile = models.CharField(max_length=20)
    subject = models.CharField(max_length=255, blank=True, null=True)
    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    def __str__(self):
        return f"{self.name} - {self.subject or 'No Subject'}"


class Finalists(models.Model):
        id = models.BigAutoField(primary_key=True, db_index=True)
      
        size = models.CharField(max_length=100, null=True, blank=True)
        pic = models.ImageField(
            storage=OverwriteStorage(), upload_to='media/ui/finalistspic', null=True, blank=True)
        name = models.CharField(max_length=200, null=True, blank=True,)
        link = models.URLField( max_length=300,
        blank=True,
        null=True,
        verbose_name='Finalists',
        help_text='Enter a full URL including http:// or https://')

class Coaches(models.Model):
    id = models.BigAutoField(primary_key=True, db_index=True)
    keydata = models.CharField(max_length=200, null=True, db_index=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True,)
    pic = models.ImageField(
        storage=OverwriteStorage(), upload_to='media/ui/coaches', null=True, blank=True)
    category = models.ForeignKey(
        MasterPosition, null=True, verbose_name="masterpostion", on_delete=models.SET_NULL, db_index=True)
    lang = models.ForeignKey(
        Lang, null=True, verbose_name="language21", on_delete=models.SET_NULL, db_index=True)
    workshop_scholarship = models.BooleanField(null=True, default=False, db_index=True)
    trials_scholarship = models.BooleanField(null=True, default=False, db_index=True)
    season = models.CharField(max_length=10, null=True, blank=True,db_index=True)
    attr1 = models.CharField(max_length=200, null=True, blank=True,)
    attr2 = models.CharField(max_length=200, null=True, blank=True, )
    attr3 = models.CharField(max_length=200, null=True, blank=True, )
    attr4 = models.CharField(max_length=200, null=True, blank=True, )
    description = models.TextField(null=True, blank=True)

class Scout(models.Model):
    
    id = models.BigAutoField(primary_key=True, db_index=True)
      # Unique IKF Identifier
    ikf_id = models.CharField(max_length=50, unique=False, blank=True, null=True)

    full_name = models.CharField(max_length=100)
    location = models.CharField(max_length=255)

    preferred_cities = models.TextField(help_text="Comma-separated cities like 'Delhi, Mumbai'")
    mobile_number = models.TextField()



    gmail_id = models.EmailField(blank=True, null=True)


    linkedin = models.URLField(blank=True, null=True)
    instagram = models.URLField(blank=True, null=True)
    facebook = models.URLField(blank=True, null=True)

    ikf_tshirt = models.BooleanField(default=False)  # "Yes"/"No" in CSV → convert to True/False
    pan_number = models.CharField(max_length=20)
    bank_details = models.TextField()

    profile_photo = models.ImageField(upload_to='scout_images/')
    ishidden = models.BooleanField(default=False)
 
# models.py
class TeamVideoCarousel(models.Model):
    name = models.CharField(max_length=255)
    about = models.TextField(blank=True, null=True)
    video_url = models.URLField()
    pic = models.ImageField(upload_to='team_thumbnails/', blank=True, null=True)  # optional fallback

    def __str__(self):
        return self.name

class OfficialScoutingPartner(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='official_scouting_partners/')
   

    class Meta:
        verbose_name = "Official Scouting Partner"
        verbose_name_plural = "Official Scouting Partners"

    def __str__(self):
        return self.name
    
from django.db import models

from django.db import models

class TrialSchedule(models.Model):
    city = models.CharField(max_length=100)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.city


class WorkshopLocation(models.Model):
    city = models.CharField(max_length=100)
    dates = models.CharField(max_length=100)
    venue = models.TextField()
    maps_link = models.URLField()
    price = models.DecimalField(max_digits=200, decimal_places=2, null=True, blank=True)  # 💰 New
    priority = models.PositiveIntegerField(default=1)  # 🏷️ New

    class Meta:
        ordering = ['priority']  # 📌 Order by priority instead of city

    def __str__(self):
        return f"{self.city} - {self.dates}"


class TrialDay(models.Model):
    schedule = models.ForeignKey(TrialSchedule, related_name='days', on_delete=models.CASCADE)
    day_title = models.CharField(max_length=200)
    description = models.TextField()
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.schedule.city} - {self.day_title}"



class HomePage(models.Model):
    name = models.CharField(max_length=100,blank=True, null=True)
    image = models.ImageField(upload_to='media/ui/homepage',blank=True, null=True)
    en= models.TextField(blank=True, null=True)
    marathi= models.TextField(blank=True, null=True)
    hindi=models.TextField(blank=True, null=True)
   

    class Meta:
        verbose_name = "Home"
        verbose_name_plural = "Home"

    def __str__(self):
        return self.name    
    
class IWLPartner(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='iwl_partners/')

    class Meta:
        verbose_name = "IWL Partner"
        verbose_name_plural = "IWL Partners"

    def __str__(self):
        return self.name
    
    from django.db import models

class Faq(models.Model):
    PAGE_CHOICES = [
    ('ikf_workshop', 'Workshop'),  # ✅ No extra newline
    ('donate', 'Donate'),
    ('home', 'Home'),
    ('career360', 'Career360'),
     ]


    page_name = models.CharField(max_length=100, choices=PAGE_CHOICES)
    question = models.TextField()
    answer = models.TextField()
    priority = models.PositiveIntegerField(help_text="Lower numbers appear first (e.g., 1 = top position)")

    class Meta:
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"
        ordering = ['priority']

    def __str__(self):
        return f"{self.page_name} - Q{self.priority}: {self.question[:50]}"





