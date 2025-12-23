"""
Management command za kreiranje praznika za 2025. godinu
Korištenje: python manage.py dodaj_praznike_2025
"""

from django.core.management.base import BaseCommand
from planer.models import Praznik
from datetime import date


class Command(BaseCommand):
    help = "Kreira praznike za 2025. godinu"

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS("📅 Kreiranje praznika za 2025..."))

        praznici_2025 = [
            # Siječanj
            (date(2025, 1, 1), "Nova godina"),
            (date(2025, 1, 6), "Bogojavljanje / Sveta tri kralja"),
            # Travanj
            (date(2025, 4, 18), "Uskrs"),
            (date(2025, 4, 21), "Uskrsni ponedjeljak"),
            # Svibanj
            (date(2025, 5, 1), "Međunarodni praznik rada"),
            (date(2025, 5, 30), "Dan državnosti"),
            # Lipanj
            (date(2025, 6, 19), "Tijelovo"),
            (date(2025, 6, 22), "Dan antifašističke borbe"),
            (date(2025, 6, 25), "Dan državnosti"),
            # Kolovoz
            (date(2025, 8, 5), "Dan pobjede i domovinske zahvalnosti"),
            (date(2025, 8, 15), "Velika Gospa"),
            # Listopad
            (date(2025, 10, 8), "Dan neovisnosti"),
            # Studeni
            (date(2025, 11, 1), "Dan svih svetih"),
            (date(2025, 11, 18), "Dan sjećanja na žrtve Domovinskog rata"),
            # Prosinac
            (date(2025, 12, 25), "Božić"),
            (date(2025, 12, 26), "Sveti Stjepan"),
        ]

        created_count = 0
        existing_count = 0

        for datum, naziv in praznici_2025:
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
                f"\n🎉 Gotovo! Kreirano {created_count} novih praznika, "
                f"{existing_count} već je postojalo."
            )
        )
