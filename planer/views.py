from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import datetime, timedelta
import json
from .models import Osoba, Vozilo, Plan, DnevnikPromjena
from django.views.decorators.csrf import ensure_csrf_cookie


@ensure_csrf_cookie
def kalendar_view(request):
    """
    Glavni view s kalendarom
    """
    osobe = Osoba.objects.filter(aktivan=True)
    vozila = Vozilo.objects.filter(aktivno=True)

    context = {
        "osobe": osobe,
        "vozila": vozila,
    }
    return render(request, "planer/kalendar.html", context)


def plan_list_json(request):
    """
    API endpoint za FullCalendar - vraća sve planove kao JSON
    """
    start = request.GET.get("start")
    end = request.GET.get("end")

    planovi = Plan.objects.select_related("vozilo", "vozac", "suvozac").all()

    # Parse datetime strings iz FullCalendar formata
    if start:
        try:
            # FullCalendar šalje ISO format sa timezone, uzimamo samo datum
            start_date = start.split("T")[0]
            planovi = planovi.filter(datum__gte=start_date)
        except:
            pass

    if end:
        try:
            end_date = end.split("T")[0]
            planovi = planovi.filter(datum__lte=end_date)
        except:
            pass

    events = []
    for plan in planovi:
        # Boje prema svrsi
        color_map = {
            "kontrola_izravna_placanja": "#2563eb",  # plava
            "kontrola_ruralni": "#16a34a",  # zelena
            "servis": "#dc2626",  # crvena
            "pranje": "#0891b2",  # cyan
            "zamjena_guma": "#ca8a04",  # žuta
            "transfer": "#9333ea",  # ljubičasta
            "rent_a_car": "#ea580c",  # narančasta
        }

        title_parts = [plan.vozilo.registracija]
        if plan.mjesto:
            title_parts.append(plan.mjesto)
        title_parts.append(f"Voz: {plan.vozac.ime_prezime}")
        if plan.suvozac:
            title_parts.append(f"Suv: {plan.suvozac.ime_prezime}")

        events.append(
            {
                "id": plan.id,
                "title": " | ".join(title_parts),
                "start": plan.datum.isoformat(),
                "backgroundColor": color_map.get(plan.svrha, "#6b7280"),
                "borderColor": color_map.get(plan.svrha, "#6b7280"),
                "extendedProps": {
                    "svrha": plan.get_svrha_display(),
                    "napomena": plan.napomena,
                    "zadnji_izmijenio": plan.zadnji_izmijenio,
                },
            }
        )

    return JsonResponse(events, safe=False)


@require_http_methods(["GET", "POST"])
def plan_create(request):
    """
    Kreiranje novog plana
    """
    if request.method == "POST":
        data = json.loads(request.body)

        # Validacija
        try:
            vozilo = Vozilo.objects.get(id=data["vozilo_id"])
            vozac = Osoba.objects.get(id=data["vozac_id"])
            suvozac = None
            if data.get("suvozac_id"):
                suvozac = Osoba.objects.get(id=data["suvozac_id"])

            # Kreiraj plan
            plan = Plan(
                datum=data["datum"],
                mjesto=data.get("mjesto", ""),
                svrha=data["svrha"],
                vozilo=vozilo,
                vozac=vozac,
                suvozac=suvozac,
                napomena=data.get("napomena", ""),
                zadnji_izmijenio=data["korisnik"],
            )

            # Provjeri kolizije
            kolizije = plan.provjeri_kolizije()

            # Ako postoje kolizije i korisnik nije potvrdio
            if (kolizije["vozilo"] or kolizije["vozac"]) and not data.get(
                "ignore_warning"
            ):
                upozorenja = []
                if kolizije["vozilo"]:
                    upozorenja.append(
                        f"Vozilo {vozilo.registracija} je već dodijeljeno za {plan.datum}!"
                    )
                if kolizije["vozac"]:
                    upozorenja.append(
                        f"Vozač {vozac.ime_prezime} već vozi drugo vozilo {plan.datum}!"
                    )

                return JsonResponse(
                    {"status": "warning", "message": " ".join(upozorenja)}, status=200
                )

            # Spremi plan
            plan.save()

            # Zapiši u dnevnik
            DnevnikPromjena.objects.create(
                plan=plan,
                radnja="dodano",
                promjene=f"Kreirano: {plan}",
                tko=data["korisnik"],
            )

            return JsonResponse(
                {
                    "status": "success",
                    "message": "Plan uspješno spremljen!",
                    "plan_id": plan.id,
                }
            )

        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)

    return JsonResponse({"status": "error", "message": "Invalid method"}, status=405)


@require_http_methods(["GET", "POST"])
def plan_update(request, plan_id):
    """
    Ažuriranje postojećeg plana
    """
    plan = get_object_or_404(Plan, id=plan_id)

    if request.method == "GET":
        return JsonResponse(
            {
                "id": plan.id,
                "datum": plan.datum.isoformat(),
                "mjesto": plan.mjesto,
                "svrha": plan.svrha,
                "vozilo_id": plan.vozilo.id,
                "vozac_id": plan.vozac.id,
                "suvozac_id": plan.suvozac.id if plan.suvozac else None,
                "napomena": plan.napomena,
            }
        )

    if request.method == "POST":
        data = json.loads(request.body)
        stare_vrijednosti = str(plan)

        try:
            plan.datum = data["datum"]
            plan.mjesto = data.get("mjesto", "")
            plan.svrha = data["svrha"]
            plan.vozilo = Vozilo.objects.get(id=data["vozilo_id"])
            plan.vozac = Osoba.objects.get(id=data["vozac_id"])
            plan.suvozac = (
                Osoba.objects.get(id=data["suvozac_id"])
                if data.get("suvozac_id")
                else None
            )
            plan.napomena = data.get("napomena", "")
            plan.zadnji_izmijenio = data["korisnik"]

            # Provjeri kolizije
            kolizije = plan.provjeri_kolizije()

            if (kolizije["vozilo"] or kolizije["vozac"]) and not data.get(
                "ignore_warning"
            ):
                upozorenja = []
                if kolizije["vozilo"]:
                    upozorenja.append(
                        f"Vozilo {plan.vozilo.registracija} je već dodijeljeno za {plan.datum}!"
                    )
                if kolizije["vozac"]:
                    upozorenja.append(
                        f"Vozač {plan.vozac.ime_prezime} već vozi drugo vozilo {plan.datum}!"
                    )

                return JsonResponse(
                    {"status": "warning", "message": " ".join(upozorenja)}, status=200
                )

            plan.save()

            # Zapiši u dnevnik
            DnevnikPromjena.objects.create(
                plan=plan,
                radnja="izmijenjeno",
                promjene=f"Izmjena: {stare_vrijednosti} → {plan}",
                tko=data["korisnik"],
            )

            return JsonResponse(
                {"status": "success", "message": "Plan uspješno ažuriran!"}
            )

        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)


@require_http_methods(["POST"])
def plan_delete(request, plan_id):
    """
    Brisanje plana
    """
    plan = get_object_or_404(Plan, id=plan_id)
    data = json.loads(request.body)

    # Zapiši u dnevnik prije brisanja
    DnevnikPromjena.objects.create(
        plan=None, radnja="obrisano", promjene=f"Obrisano: {plan}", tko=data["korisnik"]
    )

    plan.delete()

    return JsonResponse({"status": "success", "message": "Plan uspješno obrisan!"})


def dnevnik_view(request):
    """
    Prikaz dnevnika promjena
    """
    dnevnik = DnevnikPromjena.objects.all()[:100]  # Zadnjih 100 zapisa
    return render(request, "planer/dnevnik.html", {"dnevnik": dnevnik})
