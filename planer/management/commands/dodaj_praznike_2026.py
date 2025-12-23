"""
Management command za kreiranje praznika za 2026. godinu
Korištenje: python manage.py dodaj_praznike_2026
"""

from django.core.management.base import BaseCommand
from planer.models import Praznik
from datetime import date


class Command(BaseCommand):
    help = "Kreira praznike za 2026. godinu"

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS("📅 Kreiranje praznika za 2026..."))

        praznici_2026 = [
            # Siječanj
            (date(2026, 1, 1), "Nova godina"),
            (date(2026, 1, 6), "Bogojavljanje / Sveta tri kralja"),
            # Travanj
            (date(2026, 4, 3), "Veliki petak"),
            (date(2026, 4, 5), "Uskrs"),
            (date(2026, 4, 6), "Uskrsni ponedjeljak"),
            # Svibanj
            (date(2026, 5, 1), "Međunarodni praznik rada"),
            (date(2026, 5, 30), "Dan državnosti"),
            # Lipanj
            (date(2026, 6, 4), "Tijelovo"),
            (date(2026, 6, 22), "Dan antifašističke borbe"),
            (date(2026, 6, 25), "Dan državnosti"),
            # Kolovoz
            (date(2026, 8, 5), "Dan pobjede i domovinske zahvalnosti"),
            (date(2026, 8, 15), "Velika Gospa"),
            # Listopad
            (date(2026, 10, 8), "Dan neovisnosti"),
            # Studeni
            (date(2026, 11, 1), "Dan svih svetih"),
            (date(2026, 11, 18), "Dan sjećanja na žrtve Domovinskog rata"),
            # Prosinac
            (date(2026, 12, 25), "Božić"),
            (date(2026, 12, 26), "Sveti Stjepan"),
        ]

        created_count = 0
        existing_count = 0

        for datum, naziv in praznici_2026:
            praznik, created = Praznik.objects.get_or_create(
                datum=datum, defaults={"naziv": naziv, "aktivan": True}
            )

            if created:
                created_count += 1
                self.stdout.write(f"✅ Kreiran: {datum} - {naziv}")
            else:
                existing_count += 1
                self.stdout.write(f"⏭️  Već postoji: {datum} - {naziv}")

        self.stdout.write(
            self.style.SUCCESS(
                f"\n🎉 Gotovo! Kreirano {created_count} novih praznika za 2026., "
                f"{existing_count} već je postojalo."
            )
        )

        # Prikaz ukupnog broja praznika
        ukupno_2026 = Praznik.objects.filter(datum__year=2026, aktivan=True).count()
        self.stdout.write(
            self.style.SUCCESS(f"📊 Ukupno aktivnih praznika za 2026.: {ukupno_2026}")
        )
