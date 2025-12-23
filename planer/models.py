from django.db import models
from django.utils import timezone
import uuid


class Praznik(models.Model):
    """
    Model za evidenciju praznika i neradnih dana
    """

    naziv = models.CharField(max_length=200)
    datum = models.DateField(unique=True)
    opis = models.TextField(blank=True)
    aktivan = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Praznici"
        ordering = ["datum"]

    def __str__(self):
        return f"{self.datum} - {self.naziv}"


class Osoba(models.Model):
    ime_prezime = models.CharField(max_length=100)
    aktivan = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Osobe"
        ordering = ["ime_prezime"]

    def __str__(self):
        return self.ime_prezime


class Vozilo(models.Model):
    VRSTA_CHOICES = [
        ("sluzbeno", "Službeno"),
        ("rent", "Rent-a-car"),
    ]

    STATUS_CHOICES = [
        ("dostupno", "Dostupno"),
        ("servis", "Servis"),
        ("pranje", "Pranje"),
        ("zamjena_guma", "Zamjena guma"),
        ("transfer", "Transfer"),
    ]

    registracija = models.CharField(max_length=20, unique=True)
    marka_model = models.CharField(max_length=100)
    vrsta_vozila = models.CharField(
        max_length=20, choices=VRSTA_CHOICES, default="sluzbeno"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="dostupno")
    aktivno = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Vozila"
        ordering = ["registracija"]

    def __str__(self):
        return f"{self.registracija} - {self.marka_model}"


class Plan(models.Model):
    SVRHA_CHOICES = [
        (
            "kontrola_izravna_placanja_trzisne_intervencije",
            "Kontrola izravna plaćanja/tržišne intervencije",
        ),
        ("kontrola_ruralni_razvoj", "Kontrola ruralni razvoj"),
        ("servis", "Servis"),
        ("pranje", "Pranje"),
        ("zamjena_guma", "Zamjena guma"),
        ("transfer", "Transfer"),
        ("rent_a_car", "Rent-a-car"),
    ]

    datum = models.DateField()
    mjesto = models.CharField(max_length=200, blank=True)
    svrha = models.CharField(max_length=50, choices=SVRHA_CHOICES)
    vozilo = models.ForeignKey(Vozilo, on_delete=models.PROTECT, related_name="planovi")
    vozac = models.ForeignKey(
        Osoba, on_delete=models.PROTECT, related_name="planovi_vozac"
    )
    suvozac = models.ForeignKey(
        Osoba,
        on_delete=models.PROTECT,
        related_name="planovi_suvozac",
        null=True,
        blank=True,
    )
    napomena = models.TextField(blank=True)

    # Višednevni planovi
    grupa_id = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="UUID koji povezuje višednevne planove",
    )
    datum_od = models.DateField(
        blank=True, null=True, help_text="Početni datum za višednevne planove"
    )
    datum_do = models.DateField(
        blank=True, null=True, help_text="Završni datum za višednevne planove"
    )

    zadnja_izmjena = models.DateTimeField(auto_now=True)
    zadnji_izmijenio = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = "Planovi"
        ordering = ["-datum"]

    def __str__(self):
        if self.grupa_id and self.datum_od and self.datum_do:
            return f"{self.datum_od} - {self.datum_do} - {self.vozilo.registracija} - {self.get_svrha_display()}"
        return f"{self.datum} - {self.vozilo.registracija} - {self.get_svrha_display()}"

    def je_vikend(self):
        """Provjerava je li datum vikend (subota ili nedjelja)"""
        return self.datum.weekday() in [5, 6]  # 5=subota, 6=nedjelja

    def je_praznik(self):
        """Provjerava je li datum praznik"""
        return Praznik.objects.filter(datum=self.datum, aktivan=True).exists()

    def je_dio_grupe(self):
        """Provjerava je li plan dio višednevne grupe"""
        return self.grupa_id is not None

    @classmethod
    def kreiraj_visednevni(cls, datum_od, datum_do, **kwargs):
        """
        Kreira višednevni plan - zasebne zapise za svaki dan u rasponu
        """
        from datetime import timedelta

        grupa_id = str(uuid.uuid4())
        planovi = []

        trenutni_datum = datum_od
        while trenutni_datum <= datum_do:
            plan = cls(
                datum=trenutni_datum,
                grupa_id=grupa_id,
                datum_od=datum_od,
                datum_do=datum_do,
                **kwargs,
            )
            plan.save()
            planovi.append(plan)
            trenutni_datum += timedelta(days=1)

        return planovi

    def provjeri_kolizije(self):
        """
        Vraća dictionary s upozorenjima o kolizijama.
        """
        upozorenja = {"vozilo": [], "vozac": []}

        # Provjera vozila
        vozilo_kolizije = Plan.objects.filter(
            datum=self.datum, vozilo=self.vozilo
        ).exclude(pk=self.pk)

        if vozilo_kolizije.exists():
            upozorenja["vozilo"] = list(vozilo_kolizije)

        # Provjera vozača
        vozac_kolizije = Plan.objects.filter(
            datum=self.datum, vozac=self.vozac
        ).exclude(pk=self.pk)

        if vozac_kolizije.exists():
            upozorenja["vozac"] = list(vozac_kolizije)

        return upozorenja


class DnevnikPromjena(models.Model):
    RADNJA_CHOICES = [
        ("dodano", "Dodano"),
        ("izmijenjeno", "Izmijenjeno"),
        ("obrisano", "Obrisano"),
    ]

    plan = models.ForeignKey(
        Plan, on_delete=models.CASCADE, related_name="dnevnik", null=True, blank=True
    )
    radnja = models.CharField(max_length=20, choices=RADNJA_CHOICES)
    promjene = models.TextField()
    tko = models.CharField(max_length=100)
    kada = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name_plural = "Dnevnik promjena"
        ordering = ["-kada"]

    def __str__(self):
        return f"{self.kada.strftime('%Y-%m-%d %H:%M')} - {self.radnja} - {self.tko}"
