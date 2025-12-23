let calendar;
let currentPlanId = null;
let ignoreWarning = false;

// CSRF token helper
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Dohvati CSRF token
const csrftoken = document.querySelector('meta[name="csrf-token"]')?.content || getCookie('csrftoken');

document.addEventListener('DOMContentLoaded', function() {
    const calendarEl = document.getElementById('calendar');
    const userSelect = document.getElementById('userSelect');
    const planModal = new bootstrap.Modal(document.getElementById('planModal'));
    
    // Inicijaliziraj FullCalendar
    calendar = new FullCalendar.Calendar(calendarEl, {
        initialView: 'dayGridMonth',
        locale: 'hr',
        firstDay: 1,
        headerToolbar: {
            left: 'prev,next today',
            center: 'title',
            right: 'dayGridMonth,dayGridWeek'
        },
        buttonText: {
            today: 'Danas',
            month: 'Mjesec',
            week: 'Tjedan'
        },
        events: '/api/planovi/',
        editable: true,
        eventClick: function(info) {
            if (!checkUser()) {
                info.jsEvent.preventDefault();
                return;
            }
            openEditModal(info.event.id);
        },
        dateClick: function(info) {
            if (!checkUser()) {
                return;
            }
            openCreateModal(info.dateStr);
        },
        eventDrop: function(info) {
            if (!checkUser()) {
                info.revert();
                return;
            }
            updatePlanDate(info.event.id, info.event.startStr);
        }
    });
    
    calendar.render();
    
    // Funkcija za provjeru odabranog korisnika
    function checkUser() {
        const userName = userSelect.value;
        if (!userName) {
            userSelect.classList.add('is-invalid');
            const hint = document.getElementById('userHint');
            hint.style.color = '#dc2626';
            hint.innerHTML = '<i class="fas fa-exclamation-triangle me-1"></i>OBAVEZNO odaberite svoje ime!';
            
            userSelect.scrollIntoView({ behavior: 'smooth', block: 'center' });
            
            setTimeout(() => {
                userSelect.classList.remove('is-invalid');
                hint.style.color = '';
                hint.innerHTML = '<i class="fas fa-info-circle me-1"></i>Molimo odaberite svoje ime prije rada s kalendarom';
            }, 3000);
            
            return false;
        }
        userSelect.classList.remove('is-invalid');
        return true;
    }
    
    // Otvori modal za kreiranje
    function openCreateModal(date) {
        currentPlanId = null;
        ignoreWarning = false;
        document.getElementById('planModalTitle').innerHTML = '<i class="fas fa-calendar-plus me-2"></i>Novi plan';
        document.getElementById('planForm').reset();
        document.getElementById('datum').value = date;
        document.getElementById('deleteBtn').style.display = 'none';
        document.getElementById('warningMessage').classList.add('d-none');
        planModal.show();
    }
    
    // Otvori modal za uređivanje
    function openEditModal(planId) {
        currentPlanId = planId;
        ignoreWarning = false;
        document.getElementById('planModalTitle').innerHTML = '<i class="fas fa-edit me-2"></i>Uredi plan';
        document.getElementById('deleteBtn').style.display = 'block';
        document.getElementById('warningMessage').classList.add('d-none');
        
        fetch(`/api/plan/${planId}/`)
            .then(response => response.json())
            .then(data => {
                document.getElementById('datum').value = data.datum;
                document.getElementById('mjesto').value = data.mjesto;
                document.getElementById('svrha').value = data.svrha;
                document.getElementById('vozilo').value = data.vozilo_id;
                document.getElementById('vozac').value = data.vozac_id;
                document.getElementById('suvozac').value = data.suvozac_id || '';
                document.getElementById('napomena').value = data.napomena;
                planModal.show();
            });
    }
    
    // Spremi plan
    document.getElementById('saveBtn').addEventListener('click', function() {
        if (!checkUser()) return;
        
        const data = {
            datum: document.getElementById('datum').value,
            mjesto: document.getElementById('mjesto').value,
            svrha: document.getElementById('svrha').value,
            vozilo_id: document.getElementById('vozilo').value,
            vozac_id: document.getElementById('vozac').value,
            suvozac_id: document.getElementById('suvozac').value || null,
            napomena: document.getElementById('napomena').value,
            korisnik: userSelect.value,
            ignore_warning: ignoreWarning
        };
        
        const url = currentPlanId ? `/api/plan/${currentPlanId}/` : '/api/plan/create/';
        
        fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken
            },
            body: JSON.stringify(data)
        })
        .then(response => response.json())
        .then(result => {
            if (result.status === 'warning') {
                const warningDiv = document.getElementById('warningMessage');
                warningDiv.textContent = result.message + ' Želite li svejedno spremiti?';
                warningDiv.classList.remove('d-none');
                ignoreWarning = true;
            } else if (result.status === 'success') {
                planModal.hide();
                calendar.refetchEvents();
                ignoreWarning = false;
                showNotification('Uspješno spremljeno!', 'success');
            } else {
                showNotification('Greška: ' + result.message, 'error');
            }
        })
        .catch(error => {
            showNotification('Greška pri spremanju: ' + error, 'error');
        });
    });
    
    // Obriši plan
    document.getElementById('deleteBtn').addEventListener('click', function() {
        if (!checkUser()) return;
        if (!confirm('Jeste li sigurni da želite obrisati ovaj plan?')) return;
        
        fetch(`/api/plan/${currentPlanId}/delete/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken
            },
            body: JSON.stringify({ korisnik: userSelect.value })
        })
        .then(response => response.json())
        .then(result => {
            if (result.status === 'success') {
                planModal.hide();
                calendar.refetchEvents();
                showNotification('Plan uspješno obrisan!', 'success');
            }
        });
    });
    
    // Ažuriraj datum drag & drop
    function updatePlanDate(planId, newDate) {
        fetch(`/api/plan/${planId}/`)
            .then(response => response.json())
            .then(plan => {
                plan.datum = newDate;
                plan.korisnik = userSelect.value;
                
                return fetch(`/api/plan/${planId}/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrftoken
                    },
                    body: JSON.stringify(plan)
                });
            })
            .then(response => response.json())
            .then(result => {
                if (result.status === 'success') {
                    calendar.refetchEvents();
                    showNotification('Datum promijenjen!', 'success');
                }
            });
    }
    
    // Notification helper
    function showNotification(message, type) {
        const bgColor = type === 'success' ? '#10b981' : '#ef4444';
        
        const notification = document.createElement('div');
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${bgColor};
            color: white;
            padding: 1rem 1.5rem;
            border-radius: 12px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            z-index: 9999;
            font-weight: 600;
            animation: slideIn 0.3s ease;
        `;
        notification.textContent = message;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => notification.remove(), 300);
        }, 3000);
    }
});