from __future__ import annotations
from django.contrib import admin
from sre_parse import State
from django.contrib import admin
from django.contrib import messages
import csv
from django.http import HttpResponse
from .models import HomePage, TeamVideoCarousel,Resources,WorkshopInternationalLogo,WorkshopNews, About_TeamAdvisors, Calendar_Season3, Gallery_Buttons, Photo_Gallery_Images,InstaFeed,Previous_Workshop_Images,Clubs_Parter_abouttrials, UserFlow_Season3, Winners_Season2,Winners_Workshop_Images,Testimonials, Season3_Features,Associate_TournamentOrganizer_Right,TakeaWay1_TournamentOrganizer,TakeaWay2_TournamentOrganizer,Associate_TournamentOrganizer_Images, TabelSeason3, Clubs_Parter_Season2, Season3_Images, About_TeamCore_Team, Selected_Players_Season2, Clubs_Parter_Season1, Clubs_Parter_Home, About_OURTEAM_of_IkF, TakeaWay1_Clubs, TakeaWay2_Clubs, TakeaWay3_Clubs, Associate_Clubs_Images, Associate_Clubs_Right, TakeaWay1_Academy, Associate_Academy_Images, TakeaWay2_Academy, About_Us_Images, About_section1, AboutTrials_BannerPhoto, AboutTrials_Feature, AboutTrials_Images, AboutUs, Associate_Corporate_Images, Associate_Corporate_Main, Associate_Corporate_Right,  Associate_PSUS_Images, Associate_PSUS_Main, Associate_PSUS_Right, Associate_Philanthropists_Images, Associate_Philanthropists_Main, Associate_Philanthropists_Right, Buttons_IKF_FOR_ALL, Clubs, Clubs_Partners1, Corporate_Images, Corporate_Partners1, IKF_Tech1, IKF_Tech2, IKF_Tech3, IKF_Tech4, IKF_Technology_Images, Initiatives, International_Images, International_Partners1, MasterLabels, National_Images, National_Partners1, NavTabs, Navbar, Lang, HomeBanner, HomeImages, News, Partners, Photos_IKF_FOR_ALL, PlayAbroad_Images, Playabroad, Playabroad_Features, Playabroad_Initiatives, Reginoal_Images, Regional_Partners1, Scouting_Features, Scouting_Initiatives, ScoutingCertification_Images, Season1_Bottom, Season1_Button, Season1_Feature, Season1_Images, Season1_Tabs, Season2_Features, Season2_Images, Selected_Players_Season1, SubTab, Tab, TabelPlayabroad, TabelScoutingCertification, TabelSeason2, TabelWorkshops, TabelWorkshopsReg, TakeaWay1_Corporate, TakeaWay1_PSUS, TakeaWay1_Philanthropists, TakeaWay2_Corporate, TakeaWay2_PSUS, TakeaWay2_Philanthropists, TakeaWay3_PSUS, UpCommingMatchs, Winners, WorkShops_Images, WorkShopsButton, WorkShopsExperts, WorkShopsFeatureStrip, MasterSeason, MasterState, MasterCity, MasterPosition, MasterIkfSeasonUi, TrialsAndInitiativeType, TrialsAndInitiativeNav, ActiveStatusNav, WorkShopsReg_Images, WorkShopsRegButton, WorkShopsRegExperts, WorkShopsRegFeatureStrip, Youtube,TabelPastTrial, SupportedBy, SupportedByFinancial, SupportedByImages, MoreaboutIKF ,Donate_Images,DonateFeatureStrip,Donation,TabelDonate,PaymentFeatureStrip, SupportIkfFeatureStrip, PartnerSeasonSupportIKF,Calender, Finalists,Mentor, Coaches, Scout

from django.contrib import admin
from django.utils.html import format_html

from .models import (
    RepTemplate, RepHighlight, RepPlayer, RepSocialLink, MasterLabels
)
from django.utils.html import format_html
from django.urls import reverse
from django.conf import settings

# main/admin.py
from django.contrib import admin, messages
from django.utils import timezone
from django.utils.html import format_html
from django.urls import reverse, NoReverseMatch
from django.conf import settings

from .models import RepTemplate, RepHighlight, RepPlayer, RepSocialLink, MasterLabels
# ikf/main/admin.py
from django.contrib import admin, messages
from django import forms
from django.utils import timezone
from django.utils.html import format_html
from django.urls import reverse, NoReverseMatch
from django.conf import settings


# main/admin.py
from django import forms
from django.contrib import admin
from django.contrib.admin.widgets import FilteredSelectMultiple
from django.utils.html import format_html
from django.urls import reverse, NoReverseMatch
from django.utils import timezone
from django.conf import settings

from .models import (
    RepTemplate, RepHighlight, RepPlayer, RepSocialLink,
    Status, ONBOARDING_FIELDS, FIELD_SLUGS
)

# ---------- Group fields into sections (purely for display) ----------
SECTIONS = {
    "Branding": ["rep_logo", "rep_banner", "players_bg"],
    "Theme": ["theme", "show_pills", "show_stats", "brand_color", "hero_bg_color", "card_color", "text_color"],
    "Stats": ["stat1_value","stat1_label","stat2_value","stat2_label","stat3_value","stat3_label","stat4_value","stat4_label"],
    "Meta": ["cities_of_operation","website_url","rep_founder"],
    "Narratives": ["content","rep_opinion","rep_category","rep_category_brief","csr_activities","ikf_activities"],
}
LABEL_BY_SLUG = dict(ONBOARDING_FIELDS)

def grouped_choices():
    """Produce optgroup choices for a nicer FilteredSelectMultiple."""
    groups = []
    for title, slugs in SECTIONS.items():
        opts = [(s, LABEL_BY_SLUG.get(s, s)) for s in slugs if s in FIELD_SLUGS]
        if opts:
            groups.append((title, opts))
    return groups


# main/admin.py
from django import forms
from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html
from django.urls import reverse, NoReverseMatch
from django.conf import settings

from .models import (
    RepTemplate, RepHighlight, RepPlayer, RepSocialLink,
    Status, ONBOARDING_FIELDS, FIELD_SLUGS
)

# ------------- Grouping for nicer layout -------------
# ===========================
# Status (Plan) admin (NO JSON)
# ===========================

# Group fields into sections for nicer checkbox groups
SECTIONS = {
    "Branding":   ["rep_logo", "rep_banner", "players_bg"],
    "Theme":      ["theme", "show_pills", "show_stats", "brand_color", "hero_bg_color", "card_color", "text_color"],
    "Stats":      ["stat1_value","stat1_label","stat2_value","stat2_label","stat3_value","stat3_label","stat4_value","stat4_label"],
    "Meta":       ["cities_of_operation","website_url","rep_founder"],
    "Narratives": ["content","rep_opinion","rep_category","rep_category_brief","csr_activities","ikf_activities"],
}
LABEL_BY_SLUG = dict(ONBOARDING_FIELDS)

CHOICES_BRANDING   = [(s, LABEL_BY_SLUG.get(s, s)) for s in SECTIONS["Branding"]]
CHOICES_THEME      = [(s, LABEL_BY_SLUG.get(s, s)) for s in SECTIONS["Theme"]]
CHOICES_STATS      = [(s, LABEL_BY_SLUG.get(s, s)) for s in SECTIONS["Stats"]]
CHOICES_META       = [(s, LABEL_BY_SLUG.get(s, s)) for s in SECTIONS["Meta"]]
CHOICES_NARRATIVES = [(s, LABEL_BY_SLUG.get(s, s)) for s in SECTIONS["Narratives"]]

class StatusAdminForm(forms.ModelForm):
    # Basics
    name = forms.SlugField(
        label="Name (lowercase only)",
        help_text="Lowercase key used to match RepTemplate ‘next_status’ (e.g. premium, normal).",
        max_length=32,
    )
    label = forms.CharField(
        label="Label",
        help_text="Friendly name visible to reps/admins (e.g. Premium).",
        max_length=64,
        required=False,
    )
    # Checkbox groups
    enabled_branding = forms.MultipleChoiceField(
        label="Branding", required=False, choices=CHOICES_BRANDING,
        widget=forms.CheckboxSelectMultiple(attrs={"class": "checkbox-grid"}),
    )
    enabled_theme = forms.MultipleChoiceField(
        label="Theme", required=False, choices=CHOICES_THEME,
        widget=forms.CheckboxSelectMultiple(attrs={"class": "checkbox-grid"}),
    )
    enabled_stats = forms.MultipleChoiceField(
        label="Stats", required=False, choices=CHOICES_STATS,
        widget=forms.CheckboxSelectMultiple(attrs={"class": "checkbox-grid"}),
    )
    enabled_meta = forms.MultipleChoiceField(
        label="Meta", required=False, choices=CHOICES_META,
        widget=forms.CheckboxSelectMultiple(attrs={"class": "checkbox-grid"}),
    )
    enabled_narratives = forms.MultipleChoiceField(
        label="Narratives", required=False, choices=CHOICES_NARRATIVES,
        widget=forms.CheckboxSelectMultiple(attrs={"class": "checkbox-grid"}),
    )
    # Optional explicit ordering (subset of enabled)
    field_order_csv = forms.CharField(
        label="Field order (CSV)",
        required=False,
        help_text="Optional: comma-separated field names to control order (must be a subset of Enabled).",
    )

    class Meta:
        model = Status
        fields = ("name", "label")

    class Media:
        css = {"all": ("main/admin_status.css",)}  # optional

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        enabled = list(self.instance.enabled_fields or [])
        self.fields["enabled_branding"].initial   = [s for s in SECTIONS["Branding"]   if s in enabled]
        self.fields["enabled_theme"].initial      = [s for s in SECTIONS["Theme"]      if s in enabled]
        self.fields["enabled_stats"].initial      = [s for s in SECTIONS["Stats"]      if s in enabled]
        self.fields["enabled_meta"].initial       = [s for s in SECTIONS["Meta"]       if s in enabled]
        self.fields["enabled_narratives"].initial = [s for s in SECTIONS["Narratives"] if s in enabled]
        if enabled:
            self.fields["field_order_csv"].initial = ",".join(enabled)

    def clean(self):
        cleaned = super().clean()

        # Collect enabled from groups, keep order & dedupe
        seq = (
            cleaned.get("enabled_branding", []) +
            cleaned.get("enabled_theme", []) +
            cleaned.get("enabled_stats", []) +
            cleaned.get("enabled_meta", []) +
            cleaned.get("enabled_narratives", [])
        )
        seen, enabled_flat = set(), []
        for s in seq:
            if s not in seen:
                enabled_flat.append(s)
                seen.add(s)

        # Validate names are known
        unknown = set(enabled_flat) - set(FIELD_SLUGS)
        if unknown:
            raise forms.ValidationError(f"Unknown fields: {', '.join(sorted(unknown))}")

        # Optional order CSV — if provided, reorder enabled fields to match it
        order_csv = (cleaned.get("field_order_csv") or "").strip()
        if order_csv:
            requested = [x.strip() for x in order_csv.split(",") if x.strip()]
            # keep only enabled and dedupe
            requested = [x for x in requested if x in enabled_flat]
            # append any enabled that weren't in requested
            enabled_ordered = requested + [x for x in enabled_flat if x not in requested]
        else:
            enabled_ordered = enabled_flat

        # Save back to model (this writes pipe-CSV under the hood)
        self.instance.enabled_fields = enabled_ordered

        # Ensure slug normalized
        if self.instance.name:
            self.instance.name = self.instance.name.lower()

        return cleaned

@admin.register(Status)
class StatusAdmin(admin.ModelAdmin):
    form = StatusAdminForm
    list_display = ("name", "label", "enabled_count")

    fieldsets = (
        ("Basics", {"fields": (("name", "label"),)}),
        ("Onboarding fields", {
            "fields": (
                "enabled_branding",
                "enabled_theme",
                "enabled_stats",
                "enabled_meta",
                "enabled_narratives",
            ),
            "description": "Pick which fields appear on the onboarding form.",
            "classes": ("collapse",),
        }),
        ("Field order", {"fields": ("field_order_csv",)}),
    )

    @admin.display(description="Enabled")
    def enabled_count(self, obj):
        return len(obj.enabled_fields or [])


# ===========================
# RepTemplate admin (with inlines)
# ===========================

class RepHighlightInline(admin.TabularInline):
    model = RepHighlight
    extra = 0
    fields = ("order", "title", "text")
    ordering = ("order",)

class RepPlayerInline(admin.TabularInline):
    model = RepPlayer
    extra = 0
    fields = ("order", "name", "subtitle", "photo", "bio")
    ordering = ("order",)

class RepSocialLinkInline(admin.TabularInline):
    model = RepSocialLink
    extra = 0
    fields = ("platform", "url")

@admin.action(description="Export onboarding links (CSV)")
def export_onboarding_links(modeladmin, request, queryset):
    base = getattr(settings, "SITE_BASE_URL", request.build_absolute_uri("/").rstrip("/"))
    resp = HttpResponse(content_type="text/csv")
    resp["Content-Disposition"] = 'attachment; filename="rep_onboarding_links.csv"'
    w = csv.writer(resp)
    w.writerow(["rep_name", "rep_num", "onboarding_token", "onboarding_url"])
    for rep in queryset:
        path = reverse("rep_onboarding", args=[rep.onboarding_token])
        w.writerow([rep.rep_name, rep.rep_num, rep.onboarding_token, f"{base}{path}"])
    return resp

@admin.register(RepTemplate)
class RepTemplateAdmin(admin.ModelAdmin):
    list_display = (
        "rep_name", "rep_num", "next_status",
        "is_approved", "is_submitted", "created_at",
        "onboarding_link", "preview_link",
    )
    list_filter  = ("next_status", "is_approved", "is_submitted", "created_at")
    search_fields = ("rep_name", "rep_num", "template_link", "onboarding_token")
    readonly_fields = (
        "onboarding_token", "created_at", "submitted_at",
        "approved_at", "approved_by", "onboarding_link", "preview_link", "public_link",
    )
    actions = [export_onboarding_links]
    inlines = [RepHighlightInline, RepPlayerInline, RepSocialLinkInline]

    fieldsets = (
        ("Identity", {"fields": (("rep_name", "rep_num"), "template_link")}),
        ("Visuals", {"fields": ("rep_logo", "rep_banner", "players_bg")}),
        ("Theme & Colors", {"fields": ("theme", ("brand_color","hero_bg_color","card_color","text_color"), ("show_pills","show_stats"))}),
        ("Stats", {"fields": (("stat1_value","stat1_label"), ("stat2_value","stat2_label"),
                              ("stat3_value","stat3_label"), ("stat4_value","stat4_label"))}),
        ("Meta", {"fields": ("cities_of_operation","website_url","rep_founder","content","rep_opinion","rep_category","rep_category_brief","csr_activities","ikf_activities")}),
        ("Workflow", {"fields": (("next_status","is_locked"),
                                 ("is_submitted","submitted_at"),
                                 ("is_approved","approved_at","approved_by"))}),
        ("System", {"fields": (("onboarding_token", "created_at"), "onboarding_link", "preview_link", "public_link")}),
    )

    # Handy links
    @admin.display(description="Onboarding URL")
    def onboarding_link(self, obj):
        try:
            url = reverse("rep_onboarding", args=[obj.onboarding_token])
            base = getattr(settings, "SITE_BASE_URL", "")
            full = f"{base}{url}" if base else url
            return format_html('<a href="{}" target="_blank" rel="noopener">Open</a>', full)
        except NoReverseMatch:
            return "-"

    @admin.display(description="Preview URL")
    def preview_link(self, obj):
        try:
            url = reverse("rep_preview", args=[obj.onboarding_token])
            base = getattr(settings, "SITE_BASE_URL", "")
            full = f"{base}{url}" if base else url
            return format_html('<a href="{}" target="_blank" rel="noopener">Open</a>', full)
        except NoReverseMatch:
            return "-"

    @admin.display(description="Public URL")
    def public_link(self, obj):
        try:
            url = reverse("rep_public", args=[obj.template_link])
            base = getattr(settings, "SITE_BASE_URL", "")
            full = f"{base}{url}" if base else url
            return format_html('<a href="{}" target="_blank" rel="noopener">Open</a>', full)
        except NoReverseMatch:
            return "-"

from django.contrib import admin
from django.utils.html import format_html
from .models import Lawyer

@admin.register(Lawyer)
class LawyerAdmin(admin.ModelAdmin):
    list_display = ("thumb", "name", "city", "expertise_area", "is_featured", "template_link")
    list_display_links = ("thumb", "name")
    search_fields = ("name", "city", "expertise_area", "template_link")
    list_filter = ("city", "is_featured")
    prepopulated_fields = {"template_link": ("name",)}
    readonly_fields = ("preview",)
    fields = ("name", "template_link", "photo", "preview", "city", "expertise_area", "linkedin_url", "is_featured")

    def thumb(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="height:38px;width:38px;object-fit:cover;border-radius:6px;" />', obj.photo.url)
        return "—"

    def preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="max-width:220px;border-radius:10px;" />', obj.photo.url)
        return "No image"







@admin.register(MasterLabels)
class MasterLabelsAdmin(admin.ModelAdmin):
    list_display = ("id", "keydata", "lang")


def export_as_csv(self, request, queryset):

    meta = self.model._meta
    field_names = [field.name for field in meta.fields]

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename={}.csv'.format(
        meta)
    writer = csv.writer(response)

    writer.writerow(field_names)
    for obj in queryset:
        row = writer.writerow([getattr(obj, field) for field in field_names])

    return response


admin.site.add_action(export_as_csv)

from django.contrib import admin
from .models import Career360Partner

@admin.register(Career360Partner)
class Career360PartnerAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "is_active")
    list_editable = ("order", "is_active")
    search_fields = ("name",)

@admin.register(Lang)
class LangAdmin(admin.ModelAdmin):
    list_display = ('id', 'lang')
    search_fields = ('id', 'lang',)



    


from django.contrib import admin
from .models import FAQItem

@admin.register(FAQItem)
class FAQItemAdmin(admin.ModelAdmin):
    list_display = ("question", "page", "language", "order", "is_active", "updated_at")
    list_filter  = ("page", "language", "is_active")
    search_fields = ("question", "answer")
    ordering = ("order", "id")
    list_editable = ("order", "is_active")

    fields = (
        "page",
        "language",
        "question",
        "answer",
        "order",
        "is_active",
    )

from django.contrib import admin
from django.utils.html import format_html
from django.conf import settings
from .models import MessageWeblink

@admin.register(MessageWeblink)
class MessageWeblinkAdmin(admin.ModelAdmin):
    list_display = ("code", "heading", "view_page", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = (
        "code",
        "heading",
        "heading_hi",
        "message_en",
        "message_hi",
        "outro_en",
        "outro_hi",
    )
    readonly_fields = ("updated_at",)

    def view_page(self, obj):
        base = getattr(settings, "PUBLIC_SITE_URL", "").rstrip("/")
        url = obj.get_absolute_url()  # e.g. "/smseast/"
        full = f"{base}{url}" if base else url
        return format_html('<a href="{}" target="_blank">View page</a>', full)

    view_page.short_description = "Public link"

    # Optional: show "View on site" button on edit page too
    view_on_site = True

from django.contrib import admin
from django.utils.html import format_html
from django.conf import settings
from .models import ConsentNocWeblink


@admin.register(ConsentNocWeblink)
class ConsentNocWeblinkAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "view_page", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("code", "title", "event_name", "venue_value", "date_value")
    readonly_fields = ("updated_at",)

    fieldsets = (
        ("URL + Status", {
            "fields": ("code", "is_active", "updated_at")
        }),
        ("Branding", {
            "fields": ("watermark_logo_url",)
        }),
        ("Top Content", {
            "fields": ("title", "event_name", "venue_label", "venue_value", "date_label", "date_value", "intro_text")
        }),
        ("Section Headings", {
            "fields": ("player_details_heading", "declaration_heading", "guardian_heading")
        }),
        ("Player Details Fields", {
            "fields": ("player_fields",)
        }),
        ("Declaration", {
            "fields": ("declaration_lead", "declaration_points")
        }),
        ("Guardian + Signature", {
            "fields": ("guardian_text", "signature_fields")
        }),
    )

    def view_page(self, obj):
        base = getattr(settings, "PUBLIC_SITE_URL", "").rstrip("/")
        url = obj.get_absolute_url()  # "/noc/<code>/"
        full = f"{base}{url}" if base else url
        return format_html('<a href="{}" target="_blank">View NOC</a>', full)

    view_page.short_description = "Public link"
    view_on_site = True





from django.contrib import admin
from .models import PageContent, PageImage, PartnerInterest


class PageImageInline(admin.TabularInline):
    model = PageImage
    extra = 1
    fields = ("image", "caption", "is_active")

from django.contrib import admin
from .models import StateAssociationPartner, StateAssociationPartnerStat

class StateAssociationPartnerStatInline(admin.TabularInline):
    model = StateAssociationPartnerStat
    extra = 1

@admin.register(StateAssociationPartner)
class StateAssociationPartnerAdmin(admin.ModelAdmin):
    list_display = ("name", "state_name", "lang", "is_active", "sort_order")
    list_filter = ("lang", "is_active")
    search_fields = ("name", "state_name")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [StateAssociationPartnerStatInline]
from django.contrib import admin
from django.utils.html import format_html
from .models import ScoutOnWheel, ScoutOnWheelImage, ScoutOnWheelMediaArticle


class ScoutOnWheelImageInline(admin.TabularInline):
    model = ScoutOnWheelImage
    extra = 1
    fields = ("preview", "image", "caption", "sort_order", "is_active")
    readonly_fields = ("preview",)
    ordering = ("sort_order", "-created_at")

    def preview(self, obj):
        if obj and obj.image:
            return format_html(
                '<img src="{}" style="height:48px;width:72px;object-fit:cover;border-radius:8px;" />',
                obj.image.url
            )
        return "—"


class ScoutOnWheelMediaInline(admin.TabularInline):
    model = ScoutOnWheelMediaArticle
    extra = 1
    fields = ("title", "source", "link", "cover_image", "sort_order", "is_active")
    ordering = ("sort_order", "-created_at")


@admin.register(ScoutOnWheel)
class ScoutOnWheelAdmin(admin.ModelAdmin):
    list_display = ("title", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("title",)
    inlines = [ScoutOnWheelImageInline, ScoutOnWheelMediaInline]

@admin.register(PageContent)
class PageContentAdmin(admin.ModelAdmin):
    # 🔹 removed admin_label from list_display
    # and show a human-readable name from the choices instead
    list_display = ("page_key", "page_name")
    list_filter = ("page_key",)
    search_fields = ("page_key",)
    inlines = [PageImageInline]

    def page_name(self, obj):
        # uses the label from PAGE_CHOICES (e.g. "IKF Trials")
        return obj.get_page_key_display()
    page_name.short_description = "Page"
    
    exclude = ("admin_label",)

@admin.register(PartnerInterest)
class PartnerInterestAdmin(admin.ModelAdmin):
    list_display  = ("org_name","contact_person","email","city","focus_areas","created_at")
    search_fields = ("org_name","contact_person","email","city","focus_areas")
    list_filter   = ("created_at",)



from .models import ScoutOnWheelsMedia

class ScoutOnWheelsMediaInline(admin.TabularInline):
    model = ScoutOnWheelsMedia
    extra = 0
    fields = ("title", "youtube_url_or_id", "is_active", "sort_order", "created_at")
    readonly_fields = ("created_at",)
    ordering = ("sort_order",)



from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.conf import settings
from .models import RepTemplate

@admin.action(description="Export onboarding links (CSV)")
def export_onboarding_links(modeladmin, request, queryset):
    import csv
    from django.http import HttpResponse
    base = getattr(settings, "SITE_BASE_URL", request.build_absolute_uri("/").rstrip("/"))
    resp = HttpResponse(content_type="text/csv")
    resp["Content-Disposition"] = 'attachment; filename="rep_onboarding_links.csv"'
    w = csv.writer(resp)
    w.writerow(["rep_name", "rep_num", "onboarding_token", "onboarding_url"])
    for rep in queryset:
        path = reverse("rep_onboarding", args=[rep.onboarding_token])
        w.writerow([rep.rep_name, rep.rep_num, rep.onboarding_token, f"{base}{path}"])
    return resp




@admin.register(HomeImages)
class HomeImagesAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Navbar)
class NavbarAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'urlitem', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(HomeBanner)
class HomeBannerAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'heading_1', 'heading_2_colored', 'description', 'button1_text', 'button2_text', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(AboutUs)
class AboutUsAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic_1', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Winners)
class WinnersAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'name', 'pic', 'category', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Partners)
class PartnersAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'pic', 'description', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Initiatives)
class InitiativesAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'name', 'pic', 'description', 'initiative_href', 'button_text', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(MoreaboutIKF)
class moreaboutIKFAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'name', 'pic', 'description', 'initiative_href', 'button_text', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Buttons_IKF_FOR_ALL)
class Buttons_IKF_FOR_ALLAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'button_text', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Photos_IKF_FOR_ALL)
class Photos_IKF_FOR_ALLAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'relationkey', 'relationkeysecondary', 'relationkeytertiary', 'relationkeyquaternary', 'relationkeyfifth', 'relationkeysixth', 'size', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'heading', 'description', 'button_text', 'lang', 'attr1', 'attr2', 'attr3', 'attr4', 'publisher', 'priority', 'type'
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(WorkshopNews)
class WorkshopNewsAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'heading', 'description', 'button_text', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Tab)
class TabAdmin(admin.ModelAdmin):
    list_display = ('id', 'tab', 'extra', )


@admin.register(SubTab)
class SubTabAdmin(admin.ModelAdmin):
    list_display = ('id', 'subtab', 'tab', )


@admin.register(AboutTrials_BannerPhoto)
class AboutTrials_BannerPhoto(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'lang')
    search_fields = ('id', 'keydata', 'name')


@admin.register(ActiveStatusNav)
class ActiveStatusNavAdmin(admin.ModelAdmin):
    list_display = ('id',)
    search_fields = ('id', )


@admin.register(TrialsAndInitiativeType)
class TrialsAndInitiativeTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata')
    search_fields = ('id', 'keydata',)


@admin.register(TrialsAndInitiativeNav)
class TrialsAndInitiativeNavAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'pic', 'name', 'href', 'description', 'bottomtext', 'listtext', 'pagetype', 'activestatus', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    list_filter = ('pagetype',)
    search_fields = ('id', 'keydata', 'name')


@admin.register(AboutTrials_Feature)
class AboutTrials_Feature(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'description', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Season1_Feature)
class Season1_Feature(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'description', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Season1_Tabs)
class Season1_Tabs(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'name', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Season1_Bottom)
class Season1_Buttom(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'description', 'button_text', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(About_section1)
class About_section1(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading1', 'paragraph1', 'heading2', 'paragraph2', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(TeamVideoCarousel)
class TeamVideoCarousel(admin.ModelAdmin):
    list_display = ('id',  'about' , 'video_url'
                    )
    search_fields = ('id', 'name')
@admin.register(About_TeamAdvisors)
class About_Team1(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'post', 'about', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(About_TeamCore_Team)
class About_TeamCore_Team(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'post', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',)
    search_fields = ('id', 'keydata', 'name')


@admin.register(About_OURTEAM_of_IkF)
class About_TeamSupporters_of_IkF(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'post', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(IKF_Tech1)
class IKF_Tech1(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'heading', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(IKF_Tech2)
class IKF_Tech2(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'heading', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

from django.contrib import admin
from .models import ContactUs

@admin.register(ContactUs)
class ContactUsAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'mobile', 'message', 'created_at')
    search_fields = ('name', 'email', 'mobile', 'subject', 'message')
    list_filter = ('created_at',)
    ordering = ('-created_at',)

@admin.register(IKF_Tech3)
class IKF_Tech3(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(IKF_Tech4)
class IKF_Tech4(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'heading', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Regional_Partners1)
class Regional_Partners1(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'heading', 'paragraph', 'button1_text', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(National_Partners1)
class National_Partners1(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'heading', 'paragraph', 'button1_text', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(International_Partners1)
class International_Partners1(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'heading', 'paragraph', 'button1_text', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Corporate_Partners1)
class Corporate_Partners1(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'heading', 'paragraph', 'button1_text', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Clubs_Partners1)
class Clubs_Partners1(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'heading', 'paragraph', 'button1_text', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(WorkshopInternationalLogo)
class WorkshopInternationalLogoAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'heading', 'paragraph', 'button1_text', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')



@admin.register(Playabroad)
class playabroad(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'button_text', 'button_href', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TabelWorkshops)
class TabelWorkshops(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'First_Column', 'Second_Column', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(TabelPastTrial)
class TabelPastTrial(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'First_Column', 'Second_Column', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')
@admin.register(WorkShopsButton)
class WorkShopsButton(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'button_text', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(WorkShopsFeatureStrip)
class WorkShopsFeatureStrip(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading', 'paragraph', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(WorkShopsExperts)
class WorkShopsExperts(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading1', 'heading2', 'button_text', 'paragraph', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(AboutTrials_Images)
class AboutTrials_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Season1_Images)
class Season1_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Season2_Images)
class Season2_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(ScoutingCertification_Images)
class ScoutingCertification_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(PlayAbroad_Images)
class PlayAbroad_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(WorkShops_Images)
class WorkShops_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(IKF_Technology_Images)
class IKF_Technology_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(About_Us_Images)
class About_Us_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Reginoal_Images)
class Reginoal_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(National_Images)
class National_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(International_Images)
class International_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Corporate_Images)
class Corporate_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Clubs)
class Clubs(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Season1_Button)
class Season1_Button(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'button_text', 'button_href', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Associate_Corporate_Images)
class Associate_Corporate_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(HomePage)
class HomePage(admin.ModelAdmin):
    list_display = ('id',  'image', 'en', 'marathi', 'hindi',
                    )
    search_fields = ('id', 'name')
@admin.register(Associate_Philanthropists_Images)
class Associate_Philanthropists_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Associate_PSUS_Images)
class Associate_PSUS_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Associate_Academy_Images)
class Associate_Academy_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Associate_Corporate_Main)
class Associate_Corporate_Main(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading1', 'paragraph1', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


from django.contrib import admin
from .models import TrialSchedule, TrialDay

class TrialDayInline(admin.TabularInline):  # or use StackedInline for full-width fields
    model = TrialDay
    extra = 1  # how many empty forms to show
    fields = ('order', 'day_title', 'description')
    ordering = ('order',)

@admin.register(TrialSchedule)
class TrialScheduleAdmin(admin.ModelAdmin):
    list_display = ('city', 'updated_at')
    inlines = [TrialDayInline]
    search_fields = ('city',)
    ordering = ('city',)


from django.contrib import admin
from .models import HomePageClub

@admin.register(HomePageClub)
class HomePageClubAdmin(admin.ModelAdmin):
    list_display = ('name', 'pic')

from django.contrib import admin
from .models import WorkshopLocation

@admin.register(WorkshopLocation)
class WorkshopLocationAdmin(admin.ModelAdmin):
    list_display = ('city', 'dates', 'venue', 'maps_link', 'price', 'priority')
    search_fields = ('city', 'venue')
    ordering = ('priority',)


@admin.register(Associate_Philanthropists_Main)
class Associate_Philanthropists_Main(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading1', 'paragraph1', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Associate_PSUS_Main)
class Associate_PSUS_Main(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading1', 'paragraph1', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Associate_Corporate_Right)
class Associate_Corporate_Right(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading2', 'paragraph2', 'button_text', 'href', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Associate_Philanthropists_Right)
class Associate_Philanthropists_Right(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading2', 'paragraph2', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Associate_PSUS_Right)
class Associate_PSUS_Right(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading2', 'paragraph2', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(UpCommingMatchs)
class UpCommingMatchs(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'teamname_1st', 'teamname_2nd', 'include', 'Match_Month', 'day_remaining', 'date_year', 'Match_Time', 'Match_City', 'Team1_pic', 'Team2_pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4', 'matchdate'
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(MasterState)
class MasterStateAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'include',)
    search_fields = ('id', 'name',)


@admin.register(MasterCity)
class MasterCityAdmin(admin.ModelAdmin):
    list_display = ('id', 'city', 'state', 'include')
    search_fields = ('id', 'city',)


@admin.register(MasterPosition)
class MasterPositionAdmin(admin.ModelAdmin):
    list_display = ('id', 'position', 'label')
    search_fields = ('position', 'label',)


@admin.register(MasterIkfSeasonUi)
class MasterIkfSeasonUiAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'include')
    search_fields = ('id', 'name')


@admin.register(MasterSeason)
class MasterSeasonAdmin(admin.ModelAdmin):
    list_display = ('id', 'en', 'year')
    search_fields = ('id',)


@admin.register(TabelSeason2)
class TabelSeason2(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'First_Column', 'Second_Column', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Season2_Features)
class Season2_Features(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'description', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TabelScoutingCertification)
class TabelScoutingCertification(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'First_Column', 'Second_Column', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Scouting_Features)
class Scouting_Features(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'description', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Scouting_Initiatives)
class Scouting_Initiatives(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'name', 'pic', 'description', 'initiative_href', 'button_text', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TabelPlayabroad)
class TabelPlayabroad(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'First_Column', 'Second_Column', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Playabroad_Features)
class Playabroad_Features(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'description', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Playabroad_Initiatives)
class Playabroad_Initiatives(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'name', 'pic', 'description', 'initiative_href', 'button_text', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(NavTabs)
class Playabroad_Initiatives(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'tab', 'subtab', 'tab_href', 'tab_href', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TakeaWay1_Corporate)
class TakeaWay1_Corporate(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TakeaWay2_Corporate)
class TakeaWay2_Corporate(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TakeaWay2_Philanthropists)
class TakeaWay2_Philanthropists(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TakeaWay1_Philanthropists)
class TakeaWay1_Philanthropists(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TakeaWay1_PSUS)
class TakeaWay1_PSUS(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TakeaWay2_PSUS)
class TakeaWay2_PSUS(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TakeaWay3_PSUS)
class TakeaWay3_PSUS(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TabelWorkshopsReg)
class TabelWorkshopsReg(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'First_Column', 'Second_Column', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(WorkShopsRegButton)
class WorkShopsRegButton(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'button_text', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(WorkShopsRegFeatureStrip)
class WorkShopsRegFeatureStrip(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading', 'paragraph', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(WorkShopsRegExperts)
class WorkShopsRegExperts(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading1', 'heading2', 'button_text', 'paragraph', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(WorkShopsReg_Images)
class WorkShopsReg_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Selected_Players_Season1)
class Selected_Players_Season1(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'Name', 'Age', 'Information', 'pic', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Selected_Players_Season2)
class Selected_Players_Season2(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'Name', 'Age', 'Information', 'pic', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TakeaWay1_Academy)
class TakeaWay1_Academy(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TakeaWay2_Academy)
class TakeaWay2_Academy(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Associate_Clubs_Images)
class Associate_Clubs_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Associate_TournamentOrganizer_Images)
class Associate_TournamentOrganizer_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Associate_Clubs_Right)
class Associate_Clubs_Right(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading2', 'paragraph2', 'button_text', 'href', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(TakeaWay1_Clubs)
class TakeaWay1_Clubs(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TakeaWay2_Clubs)
class TakeaWay2_Clubs(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(TakeaWay3_Clubs)
class TakeaWay3_Clubs(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Clubs_Parter_Home)
class Clubs_Partner_HomeAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4', 'is_international','is_participated')
    search_fields = ('id', 'keydata', 'name')


@admin.register(Clubs_Parter_Season1)
class Clubs_Partner_Season1Admin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Clubs_Parter_Season2)
class Clubs_Partner_Season2Admin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Season3_Images)
class Season3_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TabelSeason3)
class TabelSeason3(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'First_Column', 'Second_Column', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(Season3_Features)
class Season3_Features(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'description', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TakeaWay1_TournamentOrganizer)
class TakeaWay1_TournamentOrganizer(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')


@admin.register(TakeaWay2_TournamentOrganizer)
class TakeaWay2_TournamentOrganizer(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'paragraph', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Associate_TournamentOrganizer_Right)
class Associate_TournamentOrganizer_Right(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading2', 'paragraph2', 'button_text', 'href', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Previous_Workshop_Images)
class Previous_Workshop_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Winners_Workshop_Images)
class Winners_Workshop_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Testimonials)
class Testimonials(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic','description', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Mentor)
class Mentor(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic','description',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Clubs_Parter_abouttrials)
class Clubs_Parter_abouttrials(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Youtube)
class YoutubeAdmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'heading', 'description', 'button_text', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(UserFlow_Season3)
class UserFlow_Season3(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading1', 'paragraph1', 'heading2', 'paragraph2', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Calendar_Season3)
class Calendar_Season3(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'Description', 'Month','lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Winners_Season2)
class Winners_Season2Admin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'name', 'pic', 'category', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(InstaFeed)
class InstaFeed(admin.ModelAdmin):
    list_display = ('id', 'keydata','Link','lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Photo_Gallery_Images)
class Photo_Gallery_Images(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'size', 'pic', 'name', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Gallery_Buttons)
class Gallery_Buttons(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'BCity', 'Bname','BBehavior','Image', 'lang',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(Resources)
class Resourcesadmin(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'document', 'lang', 'link', 'description', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(SupportedByFinancial)
class SupportedByFinancialAdmin(admin.ModelAdmin):
    list_display = ('id', 'financial_year', 'order_by')
    search_fields = ('id','financial_year',)

@admin.register(SupportedBy)
class SupportedByAdmin(admin.ModelAdmin):
    list_display = ('id', 'logo_pic', 'company_name', 'company_address', 'project_brief', 'partners', 'button_link', 'order_by', 'button_text', 'attr1', 'attr2', 'attr3', 'attr4', 'attr5')
    search_fields = ('id', 'company_name', 'company_address',)

@admin.register(SupportedByImages)
class SupportedByImagesAdmin(admin.ModelAdmin):
    list_display = ('id', 'pic',)

from django.utils.html import format_html

@admin.register(Donate_Images)
class DonateImagesAdmin(admin.ModelAdmin):
    list_display = ('image_preview',)  # ✅ Only show image preview in the list
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.pic:
            return format_html('<img loading="lazy" src="{}" style="height:100px;" />', obj.pic.url)
        return "No image uploaded"

    image_preview.short_description = 'Image'






@admin.register(TabelDonate)
class TabelDonateAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'keydata', 'First_Column', 'Second_Column', 'lang', 
        'attr1', 'attr2', 'attr3', 'attr4', 'image_tag'  # Show image preview
    )
    search_fields = ('id', 'keydata', 'First_Column', 'Second_Column')
    readonly_fields = ('image_tag',)

    def image_tag(self, obj):
        if obj.image:
            return format_html('<img loading="lazy" src="{}" width="60" height="60" style="object-fit: cover;" />', obj.image.url)
        return "-"
    image_tag.short_description = 'Image'


@admin.register(DonateFeatureStrip)
class DonateFeatureStrip(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading', 'paragraph', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')

@admin.register(PaymentFeatureStrip)
class PaymentFeatureStrip(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading', 'paragraph', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',
                    )
    search_fields = ('id', 'keydata', 'name')
from django.utils.html import format_html

@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'email',
        'mobile',
        'amount',
        'status',
        'razorpay_order_id',
        'created_at',
        'fc_icon',
        'bb_icon',
        'hp_icon',
        'mr_icon',
        'tk_icon',
        'trials_icon',
        'anaya_icon',
    )

    # Custom icon methods
    def fc_icon(self, obj):
        return self._bool_icon(obj.future_champions)
    def bb_icon(self, obj):
        return self._bool_icon(obj.books_and_boots)
    def hp_icon(self, obj):
        return self._bool_icon(obj.heal_to_play)
    def mr_icon(self, obj):
        return self._bool_icon(obj.maidaan_ki_rani)
    def tk_icon(self, obj):
        return self._bool_icon(obj.that_kicks)
    def trials_icon(self, obj):
        return self._bool_icon(obj.ikf_trials)
    def anaya_icon(self, obj):
        return self._bool_icon(obj.anayas_goal)

    fc_icon.short_description = 'Future Champs'
    bb_icon.short_description = 'Books & Boots'
    hp_icon.short_description = 'Heal to Play'
    mr_icon.short_description = 'Maidaan Ki Rani'
    tk_icon.short_description = 'That Kicks'
    trials_icon.short_description = 'IKF Trials'
    anaya_icon.short_description = 'Anaya’s Goal'

    def _bool_icon(self, value):
        if value:
            return format_html('<span style="color: green;">✔️</span>')
        return format_html('<span style="color: red;">❌</span>')

    # Other fields same as before
    list_filter = ('status', 'created_at')
    search_fields = ('name', 'email', 'mobile', 'razorpay_order_id')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Donor Info', {
            'fields': ('name', 'email', 'mobile', 'address', 'amount', 'photo')
        }),
        ('Donation Purpose', {
            'fields': (
                'future_champions',
                'books_and_boots',
                'heal_to_play',
                'maidaan_ki_rani',
                'that_kicks',
                'ikf_trials',
                'anayas_goal',
            )
        }),
        ('Payment Info', {
            'fields': ('status', 'razorpay_order_id', 'razorpay_payment_id', 'razorpay_signature')
        }),
        ('Errors (if any)', {
            'classes': ('collapse',),
            'fields': (
                'error_code',
                'error_description',
                'error_source',
                'error_reason',
                'error_meta_order_id',
                'error_meta_payment_id'
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )




@admin.register(SupportIkfFeatureStrip)
class SupportIkfFeatureStrip(admin.ModelAdmin):
    list_display = ('id', 'keydata',  'heading', 'paragraph', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4',)
    search_fields = ('id', 'keydata', 'name')

@admin.register(PartnerSeasonSupportIKF)
class PartnerSeasonSupportIKF(admin.ModelAdmin):
    list_display = ('id', 'keydata', 'name', 'pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4')
    search_fields = ('id', 'keydata', 'name')

@admin.register(Calender)
class CalenderIKF(admin.ModelAdmin):
    list_display = ('id', 'date','second_date','third_date', 'project_id', 'project_city_id', 'project_city', 'project_state_id', 'project_state', 'project_country_id', 'project_country','pic', 'lang', 'attr1', 'attr2', 'attr3', 'attr4')
    list_filter = ('project','project_city','project_state')
    search_fields = ('id', 'project_city', 'project_state')

@admin.register(Finalists)
class FinalistsAdmin(admin.ModelAdmin):
    list_display = ('id', 'pic', 'name',)
    list_filter = ('name',)
    search_fields = ('name',)

@admin.register(Coaches)
class Coaches(admin.ModelAdmin):
    list_display = ('id', 'pic', 'name', 'description')
    list_filter = ('name',)
    search_fields = ('name',)

from django.contrib import admin
from .models import Scout

@admin.register(Scout)
class ScoutAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'ikf_id',
        'full_name',
        'location',
        'mobile_number',
        'gmail_id',
        'linkedin',
        'instagram',
        'facebook',
        'ikf_tshirt',
        'ishidden',
        'profile_photo'
    )
    search_fields = ('full_name', 'mobile_number', 'gmail_id')
    list_filter = ('ikf_tshirt', 'ishidden', 'location')


from .models import OfficialScoutingPartner

@admin.register(OfficialScoutingPartner)
class OfficialScoutingPartnerAdmin(admin.ModelAdmin):
    list_display = ['name', 'image']




from django.contrib import admin
from django.utils.html import format_html
from .models import IWLPartner

@admin.register(IWLPartner)
class IWLPartnerAdmin(admin.ModelAdmin):
    list_display = ('name', 'image_display')
    search_fields = ('name',)

    def image_display(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="80" height="50" style="object-fit: contain;" />', obj.image.url)
        return "-"
    image_display.short_description = 'Image'


from django.contrib import admin
from .models import Faq

@admin.register(Faq)
class FaqAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'priority', 'question')
    list_filter = ('page_name',)
    ordering = ('page_name', 'priority')



   



    

