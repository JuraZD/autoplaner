"""
Poboljšan Django Admin za lakši unos podataka
Kopiraj u planer/admin.py
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import Osoba, Vozilo, Plan, Praznik, DnevnikPromjena


@admin.register(Osoba)
class OsobaAdmin(admin.ModelAdmin):
    list_display = ("ime_prezime", "aktivan", "broj_planova")
    list_filter = ("aktivan",)
    search_fields = ("ime_prezime",)
    list_editable = ("aktivan",)
    ordering = ("ime_prezime",)

    fieldsets = (("Osnovni podaci", {"fields": ("ime_prezime", "aktivan")}),)

    def broj_planova(self, obj):
        """Prikaži broj planova gdje je osoba vozač ili suvozač"""
        count_vozac = Plan.objects.filter(vozac=obj).count()
        count_suvozac = Plan.objects.filter(suvozac=obj).count()
        total = count_vozac + count_suvozac
        if total > 0:
            return format_html(
                '<strong style="color: green;">{}</strong> (vozač: {}, suvozač: {})',
                total,
                count_vozac,
                count_suvozac,
            )
        return format_html('<span style="color: gray;">0</span>')

    broj_planova.short_description = "Broj planova"


@admin.register(Vozilo)
class VoziloAdmin(admin.ModelAdmin):
    list_display = (
        "registracija_display",
        "marka_model",
        "vrsta_vozila",
        "status",
        "aktivno",
        "broj_planova",
    )
    list_filter = ("vrsta_vozila", "status", "aktivno")
    search_fields = ("registracija", "marka_model")
    list_editable = ("status", "aktivno")
    ordering = ("registracija",)

    fieldsets = (
        ("Osnovni podaci", {"fields": ("registracija", "marka_model")}),
        ("Kategorija", {"fields": ("vrsta_vozila", "status")}),
        ("Status", {"fields": ("aktivno",)}),
    )

    def registracija_display(self, obj):
        """Prikaži registraciju s bojom prema statusu"""
        colors = {
            "dostupno": "green",
            "servis": "orange",
            "pranje": "blue",
            "zamjena_guma": "purple",
            "transfer": "gray",
        }
        color = colors.get(obj.status, "black")
        return format_html(
            '<strong style="color: {};">{}</strong>', color, obj.registracija
        )

    registracija_display.short_description = "Registracija"

    def broj_planova(self, obj):
        """Prikaži broj planova za vozilo"""
        count = Plan.objects.filter(vozilo=obj).count()
        if count > 0:
            return format_html('<strong style="color: green;">{}</strong>', count)
        return format_html('<span style="color: gray;">0</span>')

    broj_planova.short_description = "Broj planova"


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = (
        "datum",
        "mjesto",
        "svrha_display",
        "vozilo",
        "vozac",
        "suvozac",
        "je_vikend_display",
        "je_praznik_display",
        "zadnji_izmijenio",
        "zadnja_izmjena",
    )
    list_filter = ("svrha", "datum", "vozilo", "vozac")
    search_fields = ("mjesto", "napomena", "vozilo__registracija", "vozac__ime_prezime")
    date_hierarchy = "datum"
    ordering = ("-datum",)

    readonly_fields = (
        "je_vikend",
        "je_praznik",
        "je_dio_grupe",
        "grupa_id",
        "zadnja_izmjena",
    )

    fieldsets = (
        ("Datum i Mjesto", {"fields": ("datum", "datum_od", "datum_do", "mjesto")}),
        ("Svrha", {"fields": ("svrha", "napomena")}),
        ("Vozilo i Osobe", {"fields": ("vozilo", "vozac", "suvozac")}),
        (
            "Grupiranje (višednevni planovi)",
            {"fields": ("grupa_id", "je_dio_grupe"), "classes": ("collapse",)},
        ),
        (
            "Automatski podaci",
            {"fields": ("je_vikend", "je_praznik"), "classes": ("collapse",)},
        ),
        (
            "Audit",
            {
                "fields": ("zadnji_izmijenio", "zadnja_izmjena"),
                "classes": ("collapse",),
            },
        ),
    )

    def svrha_display(self, obj):
        """Obojeni prikaz svrhe"""
        colors = {
            "kontrola_izravna_placanja_trzisne_intervencije": "#007bff",
            "kontrola_ruralni_razvoj": "#007bff",
            "servis": "#ffc107",
            "pranje": "#17a2b8",
            "zamjena_guma": "#fd7e14",
            "transfer": "#6c757d",
            "rent_a_car": "#6f42c1",
        }
        color = colors.get(obj.svrha, "#000")
        label = obj.get_svrha_display()
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>', color, label
        )

    svrha_display.short_description = "Svrha"

    def je_vikend_display(self, obj):
        if obj.je_vikend():
            return format_html('<span style="color: orange;">⚠️ VIKEND</span>')
        return "—"

    je_vikend_display.short_description = "Vikend"

    def je_praznik_display(self, obj):
        if obj.je_praznik():
            return format_html('<span style="color: red;">🎉 PRAZNIK</span>')
        return "—"

    je_praznik_display.short_description = "Praznik"


@admin.register(Praznik)
class PraznikAdmin(admin.ModelAdmin):
    list_display = ("datum", "naziv", "godina", "dan_u_tjednu", "aktivan")
    list_filter = ("aktivan", "datum")
    search_fields = ("naziv",)
    list_editable = ("aktivan",)
    date_hierarchy = "datum"
    ordering = ("datum",)

    fieldsets = (
        ("Osnovni podaci", {"fields": ("datum", "naziv")}),
        ("Status", {"fields": ("aktivan",)}),
    )

    def godina(self, obj):
        return obj.datum.year

    godina.short_description = "Godina"

    def dan_u_tjednu(self, obj):
        dani = {
            0: "Ponedjeljak",
            1: "Utorak",
            2: "Srijeda",
            3: "Četvrtak",
            4: "Petak",
            5: "Subota",
            6: "Nedjelja",
        }
        dan = dani.get(obj.datum.weekday())

        if obj.datum.weekday() in [5, 6]:  # vikend
            return format_html('<span style="color: orange;">{}</span>', dan)
        return dan

    dan_u_tjednu.short_description = "Dan u tjednu"


@admin.register(DnevnikPromjena)
class DnevnikPromjenaAdmin(admin.ModelAdmin):
    list_display = ("kada", "tko", "radnja", "plan_link")
    list_filter = ("radnja", "kada")
    search_fields = ("tko", "promjene")
    date_hierarchy = "kada"
    ordering = ("-kada",)
    readonly_fields = ("plan", "radnja", "promjene", "tko", "kada")

    def plan_link(self, obj):
        if obj.plan:
            return format_html(
                '<a href="/admin/planer/plan/{}/change/">{} - {}</a>',
                obj.plan.id,
                obj.plan.datum,
                obj.plan.vozilo,
            )
        return "—"

    plan_link.short_description = "Plan"

    def has_add_permission(self, request):
        # Ne dozvoljavaj ručno dodavanje
        return False

    def has_delete_permission(self, request, obj=None):
        # Ne dozvoljavaj brisanje audit loga
        return False


# Customizacija Admin naslovnice
admin.site.site_header = "🚗 Planer Terena i Vozila - Administracija"
admin.site.site_title = "Planer Admin"
admin.site.index_title = "Dobrodošli u administraciju Planera"
