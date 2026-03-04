// ===== Fonctions utilitaires =====
function formatDate(date) {
    return new Date(date).toLocaleDateString('fr-FR', { year: 'numeric', month: 'long', day: 'numeric' });
}

function formatPrice(price) {
    return new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' }).format(price);
}

function formatTime(date) {
    return new Date(date).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
}

// ===== Gestion des notifications améliorée =====
function showNotification(message, type = 'success', duration = 5000) {
    const notification = document.createElement('div');
    
    const icons = {
        'success': 'bi-check-circle-fill',
        'danger': 'bi-exclamation-circle-fill',
        'warning': 'bi-exclamation-triangle-fill',
        'info': 'bi-info-circle-fill'
    };
    
    const bgClass = {
        'success': 'alert-success',
        'danger': 'alert-danger',
        'warning': 'alert-warning',
        'info': 'alert-info'
    };
    
    notification.className = `alert ${bgClass[type] || bgClass['info']} alert-dismissible fade show position-fixed top-0 end-0 m-3`;
    notification.style.zIndex = '9999';
    notification.style.maxWidth = '400px';
    notification.style.animation = 'slideInRight 0.4s ease';
    
    notification.innerHTML = `
        <div class="d-flex align-items-center">
            <i class="bi ${icons[type]} me-2"></i>
            <span>${message}</span>
        </div>
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'fadeOut 0.4s ease';
        setTimeout(() => notification.remove(), 400);
    }, duration);
}

// ===== Confirmation avant suppression =====
function confirmDelete(event, message = 'Êtes-vous sûr de vouloir supprimer cet élément ?') {
    // Utiliser une modal Bootstrap au lieu de confirm()
    const modal = document.createElement('div');
    modal.className = 'modal fade';
    modal.id = 'confirmModal';
    modal.tabIndex = '-1';
    modal.innerHTML = `
        <div class="modal-dialog modal-dialog-centered">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">
                        <i class="bi bi-exclamation-triangle"></i> Confirmation
                    </h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body">
                    <p>${message}</p>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                        Annuler
                    </button>
                    <button type="button" class="btn btn-danger" id="confirmDeleteBtn">
                        <i class="bi bi-trash"></i> Supprimer
                    </button>
                </div>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    const confirmModal = new bootstrap.Modal(modal);
    confirmModal.show();
    
    document.getElementById('confirmDeleteBtn').onclick = () => {
        confirmModal.hide();
        if (event.target.tagName === 'A') {
            window.location.href = event.target.href;
        } else if (event.target.tagName === 'FORM') {
            event.target.submit();
        }
    };
}

// ===== Validation des dates =====
function validateDates(checkIn, checkOut) {
    const start = new Date(checkIn);
    const end = new Date(checkOut);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    
    if (start < today) {
        showNotification('La date d\'arrivée ne peut pas être dans le passé', 'danger');
        return false;
    }
    
    if (end <= start) {
        showNotification('La date de départ doit être postérieure à la date d\'arrivée', 'danger');
        return false;
    }
    
    return true;
}

// ===== Chargement des données avec indicateur =====
async function fetchWithLoading(url, options = {}) {
    const backdrop = document.createElement('div');
    backdrop.className = 'spinner-border position-fixed top-50 start-50 translate-middle';
    backdrop.style.zIndex = '9998';
    backdrop.role = 'status';
    backdrop.innerHTML = '<span class="visually-hidden">Chargement...</span>';
    
    document.body.appendChild(backdrop);
    
    try {
        const response = await fetch(url, options);
        if (!response.ok) {
            throw new Error('Erreur réseau');
        }
        const data = await response.json();
        return data;
    } catch (error) {
        showNotification('Erreur lors du chargement des données', 'danger');
        console.error(error);
        return null;
    } finally {
        backdrop.remove();
    }
}

// ===== Animations au chargement =====
document.addEventListener('DOMContentLoaded', () => {
    // Animer les éléments avec les classes d'animation
    const fadeInElements = document.querySelectorAll('.fade-in');
    fadeInElements.forEach((el, index) => {
        el.style.animation = `fadeInUp 0.6s ease ${index * 0.1}s both`;
    });
    
    // Animer les cartes
    const cards = document.querySelectorAll('.card');
    cards.forEach((card, index) => {
        card.style.animation = `fadeInUp 0.6s ease ${(index + 1) * 0.1}s both`;
    });
    
    // Ajouter l'effet de pulse aux boutons
    const buttons = document.querySelectorAll('.btn-primary');
    buttons.forEach(btn => {
        btn.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-3px) scale(1.02)';
        });
        btn.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) scale(1)';
        });
    });
});

// ===== Smooth Scroll =====
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    });
});

// ===== Animation des nombres =====
function animateValue(id, start, end, duration) {
    let obj = document.getElementById(id);
    if (!obj) return;
    
    let range = end - start;
    let increment = range / (duration / 16);
    let current = start;
    
    let interval = setInterval(function() {
        current += increment;
        if (current >= end) {
            obj.textContent = end;
            clearInterval(interval);
        } else {
            obj.textContent = Math.floor(current);
        }
    }, 16);
}

// ===== Support du mode sombre (optionnel) =====
function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    localStorage.setItem('darkMode', document.body.classList.contains('dark-mode'));
}

// Charger la préférence de mode sombre
if (localStorage.getItem('darkMode') === 'true') {
    document.body.classList.add('dark-mode');
}