from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import Osoba, Vozilo, Plan, DnevnikPromjena, Praznik
from .serializers import (
    OsobaSerializer,
    VoziloSerializer,
    PlanSerializer,
    PlanCalendarSerializer,
    DnevnikPromjenaSerializer,
    PraznikSerializer,
)


class PraznikViewSet(viewsets.ModelViewSet):
    """
    API endpoint za praznike
    """

    queryset = Praznik.objects.filter(aktivan=True)
    serializer_class = PraznikSerializer


class OsobaViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint za osobe (samo čitanje)
    """

    queryset = Osoba.objects.filter(aktivan=True)
    serializer_class = OsobaSerializer


class VoziloViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint za vozila (samo čitanje)
    """

    queryset = Vozilo.objects.filter(aktivno=True)
    serializer_class = VoziloSerializer


class PlanViewSet(viewsets.ModelViewSet):
    """
    API endpoint za planove - CRUD operacije
    """

    queryset = Plan.objects.select_related("vozilo", "vozac", "suvozac").all()
    serializer_class = PlanSerializer

    def get_queryset(self):
        """
        Opcionalno filtriranje po datumu (za FullCalendar)
        """
        queryset = super().get_queryset()
        start = self.request.query_params.get("start")
        end = self.request.query_params.get("end")

        if start:
            try:
                start_date = start.split("T")[0]
                queryset = queryset.filter(datum__gte=start_date)
            except:
                pass

        if end:
            try:
                end_date = end.split("T")[0]
                queryset = queryset.filter(datum__lte=end_date)
            except:
                pass

        return queryset

    def create(self, request, *args, **kwargs):
        """
        Kreiranje novog plana s provjerom kolizija
        Podržava i višednevne planove
        """
        # Provjeri da li je višednevni plan
        datum_od = request.data.get("datum_od")
        datum_do = request.data.get("datum_do")

        if datum_od and datum_do:
            # Višednevni plan
            return self._create_multiday_plan(request, datum_od, datum_do)

        # Jednodnevni plan
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Kreiraj plan objekt bez spremanja
        plan = Plan(**serializer.validated_data)

        # Provjeri kolizije
        kolizije = plan.provjeri_kolizije()

        if (kolizije["vozilo"] or kolizije["vozac"]) and not request.data.get(
            "ignore_warning"
        ):
            upozorenja = []
            if kolizije["vozilo"]:
                upozorenja.append(
                    f"⚠️ Vozilo {plan.vozilo.registracija} je već dodijeljeno za {plan.datum}!"
                )
            if kolizije["vozac"]:
                upozorenja.append(
                    f"⚠️ Vozač {plan.vozac.ime_prezime} već vozi drugo vozilo {plan.datum}!"
                )

            return Response(
                {
                    "status": "warning",
                    "conflicts": upozorenja,
                    "message": " ".join(upozorenja),
                },
                status=status.HTTP_200_OK,
            )

        # Spremi plan
        self.perform_create(serializer)

        # Zapiši u dnevnik
        DnevnikPromjena.objects.create(
            plan=serializer.instance,
            radnja="dodano",
            promjene=f"Kreirano: {serializer.instance}",
            tko=request.data.get("zadnji_izmijenio", "Nepoznato"),
        )

        headers = self.get_success_headers(serializer.data)
        return Response(
            {
                "status": "success",
                "message": "Plan uspješno spremljen!",
                "data": serializer.data,
            },
            status=status.HTTP_201_CREATED,
            headers=headers,
        )

    def _create_multiday_plan(self, request, datum_od, datum_do):
        """
        Helper metoda za kreiranje višednevnih planova
        """
        from datetime import datetime, timedelta

        datum_od_obj = (
            datetime.fromisoformat(datum_od.replace("Z", "+00:00")).date()
            if isinstance(datum_od, str)
            else datum_od
        )
        datum_do_obj = (
            datetime.fromisoformat(datum_do.replace("Z", "+00:00")).date()
            if isinstance(datum_do, str)
            else datum_do
        )

        # Validacija datuma
        if datum_od_obj > datum_do_obj:
            return Response(
                {
                    "status": "error",
                    "message": "Početni datum mora biti prije završnog!",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Provjeri kolizije za sve dane
        konfliktni_dani = []
        vozilo_id = request.data.get("vozilo")
        vozac_id = request.data.get("vozac")

        trenutni_datum = datum_od_obj
        while trenutni_datum <= datum_do_obj:
            # Provjeri postojeće planove za ovaj dan
            postojeci = Plan.objects.filter(
                datum=trenutni_datum, vozilo_id=vozilo_id
            ).exists()

            if postojeci:
                konfliktni_dani.append(trenutni_datum.isoformat())

            trenutni_datum += timedelta(days=1)

        if konfliktni_dani and not request.data.get("ignore_warning"):
            return Response(
                {
                    "status": "warning",
                    "conflicts": [
                        f"⚠️ Vozilo je već dodijeljeno za: {', '.join(konfliktni_dani)}"
                    ],
                    "message": f"Vozilo je već dodijeljeno za {len(konfliktni_dani)} dana",
                },
                status=status.HTTP_200_OK,
            )

        # Kreiraj višednevni plan
        try:
            planovi = Plan.kreiraj_visednevni(
                datum_od=datum_od_obj,
                datum_do=datum_do_obj,
                mjesto=request.data.get("mjesto", ""),
                svrha=request.data.get("svrha"),
                vozilo_id=vozilo_id,
                vozac_id=vozac_id,
                suvozac_id=request.data.get("suvozac"),
                napomena=request.data.get("napomena", ""),
                zadnji_izmijenio=request.data.get("zadnji_izmijenio", "Nepoznato"),
            )

            # Zapiši u dnevnik
            DnevnikPromjena.objects.create(
                plan=planovi[0],
                radnja="dodano",
                promjene=f"Kreirano: Višednevni plan ({datum_od_obj} - {datum_do_obj}), {len(planovi)} dana",
                tko=request.data.get("zadnji_izmijenio", "Nepoznato"),
            )

            return Response(
                {
                    "status": "success",
                    "message": f"Višednevni plan kreiran! ({len(planovi)} dana)",
                    "count": len(planovi),
                    "grupa_id": planovi[0].grupa_id,
                },
                status=status.HTTP_201_CREATED,
            )

        except Exception as e:
            return Response(
                {"status": "error", "message": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

    def update(self, request, *args, **kwargs):
        """
        Ažuriranje plana s provjerom kolizija
        """
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        stare_vrijednosti = str(instance)

        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)

        # Provjeri kolizije
        plan_temp = Plan(**serializer.validated_data)
        plan_temp.pk = instance.pk
        kolizije = plan_temp.provjeri_kolizije()

        if (kolizije["vozilo"] or kolizije["vozac"]) and not request.data.get(
            "ignore_warning"
        ):
            upozorenja = []
            if kolizije["vozilo"]:
                upozorenja.append(
                    f"⚠️ Vozilo {plan_temp.vozilo.registracija} je već dodijeljeno za {plan_temp.datum}!"
                )
            if kolizije["vozac"]:
                upozorenja.append(
                    f"⚠️ Vozač {plan_temp.vozac.ime_prezime} već vozi drugo vozilo {plan_temp.datum}!"
                )

            return Response(
                {
                    "status": "warning",
                    "conflicts": upozorenja,
                    "message": " ".join(upozorenja),
                },
                status=status.HTTP_200_OK,
            )

        # Spremi izmjene
        self.perform_update(serializer)

        # Zapiši u dnevnik
        DnevnikPromjena.objects.create(
            plan=serializer.instance,
            radnja="izmijenjeno",
            promjene=f"Izmjena: {stare_vrijednosti} → {serializer.instance}",
            tko=request.data.get("zadnji_izmijenio", "Nepoznato"),
        )

        return Response(
            {
                "status": "success",
                "message": "Plan uspješno ažuriran!",
                "data": serializer.data,
            }
        )

    def destroy(self, request, *args, **kwargs):
        """
        Brisanje plana
        """
        instance = self.get_object()
        plan_info = str(instance)

        # Zapiši u dnevnik prije brisanja
        DnevnikPromjena.objects.create(
            plan=None,
            radnja="obrisano",
            promjene=f"Obrisano: {plan_info}",
            tko=request.data.get("zadnji_izmijenio", "Nepoznato"),
        )

        self.perform_destroy(instance)

        return Response(
            {"status": "success", "message": "Plan uspješno obrisan!"},
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"])
    def calendar(self, request):
        """
        Poseban endpoint za FullCalendar format
        URL: /api/planovi/calendar/
        """
        queryset = self.get_queryset()
        serializer = PlanCalendarSerializer(queryset, many=True)
        return Response(serializer.data)


@api_view(["GET"])
def provijeri_koliziju(request):
    """
    API endpoint za provjeru kolizija
    GET /api/provijeri-koliziju/?datum=2025-12-20&vozilo=1&vozac=2&exclude=5
    """
    datum = request.GET.get("datum")
    vozilo_id = request.GET.get("vozilo")
    vozac_id = request.GET.get("vozac")
    exclude_id = request.GET.get("exclude")

    if not all([datum, vozilo_id, vozac_id]):
        return Response(
            {"error": "Nedostaju parametri: datum, vozilo, vozac"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        vozilo = Vozilo.objects.get(id=vozilo_id)
        vozac = Osoba.objects.get(id=vozac_id)
    except (Vozilo.DoesNotExist, Osoba.DoesNotExist):
        return Response(
            {"error": "Vozilo ili vozač ne postoje"}, status=status.HTTP_404_NOT_FOUND
        )

    conflicts = []

    # Provjeri vozilo
    vozilo_planovi = Plan.objects.filter(datum=datum, vozilo=vozilo)
    if exclude_id:
        vozilo_planovi = vozilo_planovi.exclude(pk=exclude_id)

    if vozilo_planovi.exists():
        conflicts.append(
            f"⚠️ Vozilo {vozilo.registracija} je već dodijeljeno za {datum}!"
        )

    # Provjeri vozača
    vozac_planovi = Plan.objects.filter(datum=datum, vozac=vozac)
    if exclude_id:
        vozac_planovi = vozac_planovi.exclude(pk=exclude_id)

    if vozac_planovi.exists():
        conflicts.append(f"⚠️ Vozač {vozac.ime_prezime} već vozi drugo vozilo {datum}!")

    return Response({"conflicts": conflicts, "has_conflicts": len(conflicts) > 0})


class DnevnikPromjenaViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint za dnevnik promjena (samo čitanje)
    """

    queryset = DnevnikPromjena.objects.all().order_by("-kada")[:100]
    serializer_class = DnevnikPromjenaSerializer
