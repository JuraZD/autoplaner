from rest_framework import serializers
from .models import Osoba, Vozilo, Plan, DnevnikPromjena, Praznik


class PraznikSerializer(serializers.ModelSerializer):
    class Meta:
        model = Praznik
        fields = ["id", "naziv", "datum", "opis", "aktivan"]


class OsobaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Osoba
        fields = ["id", "ime_prezime", "aktivan"]


class VoziloSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vozilo
        fields = [
            "id",
            "registracija",
            "marka_model",
            "vrsta_vozila",
            "status",
            "aktivno",
        ]


class PlanSerializer(serializers.ModelSerializer):
    vozilo_info = serializers.SerializerMethodField()
    vozac_info = serializers.SerializerMethodField()
    suvozac_info = serializers.SerializerMethodField()
    svrha_display = serializers.CharField(source="get_svrha_display", read_only=True)
    je_vikend = serializers.BooleanField(read_only=True)
    je_praznik = serializers.BooleanField(read_only=True)
    je_dio_grupe = serializers.BooleanField(read_only=True)

    class Meta:
        model = Plan
        fields = [
            "id",
            "datum",
            "mjesto",
            "svrha",
            "svrha_display",
            "vozilo",
            "vozilo_info",
            "vozac",
            "vozac_info",
            "suvozac",
            "suvozac_info",
            "napomena",
            "zadnja_izmjena",
            "zadnji_izmijenio",
            "grupa_id",
            "datum_od",
            "datum_do",
            "je_vikend",
            "je_praznik",
            "je_dio_grupe",
        ]
        read_only_fields = ["zadnja_izmjena", "grupa_id"]

    def get_vozilo_info(self, obj):
        return {
            "id": obj.vozilo.id,
            "registracija": obj.vozilo.registracija,
            "marka_model": obj.vozilo.marka_model,
        }

    def get_vozac_info(self, obj):
        return {"id": obj.vozac.id, "ime_prezime": obj.vozac.ime_prezime}

    def get_suvozac_info(self, obj):
        if obj.suvozac:
            return {"id": obj.suvozac.id, "ime_prezime": obj.suvozac.ime_prezime}
        return None

    def validate(self, data):
        """
        Provjeri da vozač i suvozač nisu ista osoba
        """
        if data.get("suvozac") and data.get("vozac") == data.get("suvozac"):
            raise serializers.ValidationError(
                "Vozač i suvozač ne mogu biti ista osoba!"
            )
        return data


class PlanCalendarSerializer(serializers.ModelSerializer):
    """
    Serializer optimiziran za FullCalendar prikaz
    """

    title = serializers.SerializerMethodField()
    start = serializers.DateField(source="datum")
    backgroundColor = serializers.SerializerMethodField()
    borderColor = serializers.SerializerMethodField()
    extendedProps = serializers.SerializerMethodField()

    class Meta:
        model = Plan
        fields = [
            "id",
            "title",
            "start",
            "backgroundColor",
            "borderColor",
            "extendedProps",
        ]

    def get_title(self, obj):
        title_parts = [obj.vozilo.registracija]
        if obj.mjesto:
            title_parts.append(obj.mjesto)
        title_parts.append(f"Voz: {obj.vozac.ime_prezime}")
        if obj.suvozac:
            title_parts.append(f"Suv: {obj.suvozac.ime_prezime}")
        return " | ".join(title_parts)

    def get_backgroundColor(self, obj):
        # Ako je vikend ili praznik, zatamni boju
        base_colors = {
            "kontrola_izravna_placanja_trzisne_intervencije": "#007bff",
            "kontrola_ruralni_razvoj": "#28a745",
            "servis": "#ffc107",
            "pranje": "#17a2b8",
            "zamjena_guma": "#fd7e14",
            "transfer": "#6c757d",
            "rent_a_car": "#6f42c1",
        }

        dark_colors = {
            "kontrola_izravna_placanja_trzisne_intervencije": "#0056b3",
            "kontrola_ruralni_razvoj": "#1e7e34",
            "servis": "#e0a800",
            "pranje": "#117a8b",
            "zamjena_guma": "#dc6502",
            "transfer": "#495057",
            "rent_a_car": "#5a32a3",
        }

        if obj.je_vikend() or obj.je_praznik():
            return dark_colors.get(obj.svrha, "#495057")

        return base_colors.get(obj.svrha, "#6b7280")

    def get_borderColor(self, obj):
        return self.get_backgroundColor(obj)

    def get_extendedProps(self, obj):
        return {
            "svrha": obj.svrha,
            "svrha_display": obj.get_svrha_display(),
            "mjesto": obj.mjesto,
            "napomena": obj.napomena,
            "zadnji_izmijenio": obj.zadnji_izmijenio,
            "vozilo_id": obj.vozilo.id,
            "vozac_id": obj.vozac.id,
            "suvozac_id": obj.suvozac.id if obj.suvozac else None,
            "grupa_id": obj.grupa_id,
            "datum_od": obj.datum_od.isoformat() if obj.datum_od else None,
            "datum_do": obj.datum_do.isoformat() if obj.datum_do else None,
            "je_vikend": obj.je_vikend(),
            "je_praznik": obj.je_praznik(),
        }


class DnevnikPromjenaSerializer(serializers.ModelSerializer):
    plan_info = serializers.SerializerMethodField()

    class Meta:
        model = DnevnikPromjena
        fields = ["id", "plan", "plan_info", "radnja", "promjene", "tko", "kada"]

    def get_plan_info(self, obj):
        if obj.plan:
            return str(obj.plan)
        return None
