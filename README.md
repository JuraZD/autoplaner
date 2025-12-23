# 🚗 Planer Terena i Vozila

Django web aplikacija za planiranje terenskih izlazaka i korištenja službenih vozila.

## 📋 Značajke

- **Kalendarski prikaz planova** s FullCalendar integrацijom
- **Višednevni planovi** - rezervacija vozila za više uzastopnih dana
- **Automatsko označavanje** vikenda i praznika (2025-2026)
- **Provjera kolizija** - upozorenje ako je vozilo/vozač već zauzet
- **Audit log** - evidencija tko je zadnji mijenjao plan
- **REST API** - puni CRUD operacije
- **Django Admin** - za upravljanje osobama, vozilima i praznicima
- **Moderni UI** - glassmorphism dizajn, animacije, gradijenti

## 🛠️ Tehnologije

- **Backend**: Django 5.2+, Django REST Framework
- **Frontend**: HTML, CSS, JavaScript, FullCalendar
- **Database**: SQLite (development), PostgreSQL/MySQL (production)
- **Deployment**: PythonAnywhere

## 📦 Instalacija

### Lokalno (Development)

```bash
# Clone repository
git clone https://github.com/VAS_USERNAME/autist-planer.git
cd autist-planer

# Kreiraj virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Instaliraj dependencies
pip install -r requirements.txt

# Kreiraj bazu i migriraj
python manage.py migrate

# Kreiraj superuser
python manage.py createsuperuser

# Dodaj praznike
python manage.py dodaj_praznike_2025
python manage.py dodaj_praznike_2026

# Pokreni development server
python manage.py runserver
```

Otvori: http://127.0.0.1:8000/

Admin panel: http://127.0.0.1:8000/admin/

### PythonAnywhere (Production)

```bash
# Clone na PythonAnywhere
git clone https://github.com/VAS_USERNAME/autist-planer.git
cd autist-planer

# Virtual environment
mkvirtualenv --python=/usr/bin/python3.10 autist-env
pip install -r requirements.txt

# Setup baze
python manage.py migrate
python manage.py createsuperuser
python manage.py dodaj_praznike_2025
python manage.py dodaj_praznike_2026

# Collect static files
python manage.py collectstatic --noinput
```

Konfiguriraj Web app:
- Source code: `/home/USERNAME/autist-planer`
- Virtualenv: `/home/USERNAME/.virtualenvs/autist-env`
- Static files: `/static/` → `/home/USERNAME/autist-planer/staticfiles`

## 📁 Struktura Projekta

```
autist-planer/
├── config/              # Django settings
├── planer/             # Glavna aplikacija
│   ├── management/
│   │   └── commands/   # Management commands
│   ├── migrations/     # Database migrations
│   ├── static/         # Static files
│   ├── templates/      # HTML templates
│   ├── admin.py        # Django Admin config
│   ├── api_views.py    # REST API viewsets
│   ├── models.py       # Database models
│   ├── serializers.py  # DRF serializers
│   ├── urls.py         # URL routing
│   └── views.py        # Views
├── manage.py
├── requirements.txt
└── README.md
```

## 💾 Modeli

### Osoba
- ime_prezime
- aktivan

### Vozilo
- registracija
- marka_model
- vrsta_vozila (službeno / rent-a-car)
- status (dostupno / servis / pranje / zamjena guma / transfer)
- aktivno

### Plan
- datum, datum_od, datum_do
- mjesto
- svrha (kontrola, servis, pranje, zamjena guma, transfer, rent-a-car)
- vozilo (FK)
- vozač (FK)
- suvozač (FK, optional)
- grupa_id (za višednevne planove)
- napomena
- zadnji_izmijenio, zadnja_izmjena

### Praznik
- datum
- naziv
- aktivan

## 🔧 Management Commands

```bash
# Dodaj praznike za 2025
python manage.py dodaj_praznike_2025

# Dodaj praznike za 2026
python manage.py dodaj_praznike_2026
```

## 🌐 API Endpoints

- `GET /api/planovi/` - Dohvati sve planove (FullCalendar format)
- `POST /api/plan/` - Kreiraj novi plan (jednodnevni ili višednevni)
- `GET /api/plan/<id>/` - Dohvati pojedini plan
- `PATCH /api/plan/<id>/` - Ažuriraj plan
- `DELETE /api/plan/<id>/` - Obriši plan
- `GET /api/praznici/` - Dohvati sve praznike
- `GET /api/provijeri-koliziju/` - Provjeri koliziju vozila/vozača

## 📚 Korištenje

### Dodavanje Osoba i Vozila (Admin)

1. Prijavi se u Admin panel: `/admin/`
2. **Osobe** → Dodaj Osoba
   - Unesi ime i prezime
   - Označi "Aktivan"
3. **Vozila** → Dodaj Vozilo
   - Unesi registraciju i model
   - Odaberi vrstu i status

### Planiranje (Glavni Kalendar)

1. Otvori glavni kalendar: `/`
2. Odaberi svoje ime iz dropdown-a
3. **Jednodnevni plan**:
   - Klik na datum
   - Popuni formu
   - Spremi
4. **Višednevni plan**:
   - Klik "Dodaj novi plan"
   - Označi "Višednevni plan"
   - Odaberi datum od/do
   - Popuni ostala polja
   - Spremi

## 🎨 UI Features

- **Glassmorphism design** - polu-prozirni elementi s blur efektom
- **Animacije** - slide-up, ripple, bounce, shake
- **Gradijenti** - svaka svrha ima svoj gradijent
- **Vikend/Praznik oznake** - automatski označeni dani
- **Responsive** - radi na svim uređajima

## 🔐 Sigurnost

- CSRF zaštita
- Content Security Policy (CSP)
- User input validation
- Audit logging

## 📄 Licenca

MIT License

## 👨‍💻 Autor

juraZD