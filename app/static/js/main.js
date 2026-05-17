// ======================================================
// ShopKH - main.js
// ======================================================


// ======================================================
// Navbar Scroll Effect
// ======================================================
const nav = document.getElementById('mainNav');

if (nav) {

    window.addEventListener('scroll', () => {

        if (window.scrollY > 50) {

            nav.classList.add('scrolled');

        } else {

            nav.classList.remove('scrolled');

        }

    });

}


// ======================================================
// SweetAlert2 Toast Flash Messages
// ======================================================
document.addEventListener('DOMContentLoaded', () => {

    const flashMessages = document.querySelectorAll('.flash-message');

    flashMessages.forEach(msg => {

        const category = msg.dataset.category;
        const text = msg.dataset.message;

        Swal.fire({

            toast: true,

            position: 'top-end',

            icon:
                category === 'success' ? 'success' :
                category === 'danger' ? 'error' :
                category === 'warning' ? 'warning' :
                'info',

            title: text,

            showConfirmButton: false,

            timer: 3000,

            timerProgressBar: true

        });

    });

});


// ======================================================
// Auto Dismiss Bootstrap Alerts
// ======================================================
document.querySelectorAll('.alert').forEach(alert => {

    setTimeout(() => {

        const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);

        bsAlert?.close();

    }, 4000);

});


// ======================================================
// SweetAlert Delete Confirmation
// ======================================================
document.querySelectorAll('[data-confirm]').forEach(el => {

    el.addEventListener('click', async e => {

        e.preventDefault();

        const result = await Swal.fire({

            title: 'Are you sure?',

            text: el.dataset.confirm,

            icon: 'warning',

            showCancelButton: true,

            confirmButtonColor: '#dc3545',

            confirmButtonText: 'Yes, Delete',

            cancelButtonText: 'Cancel'

        });

        if (result.isConfirmed) {

            if (el.tagName === 'A') {

                window.location.href = el.href;

            } else {

                el.closest('form')?.submit();

            }

        }

    });

});


// ======================================================
// Product Image Preview
// ======================================================
const imgInput = document.getElementById('imageUrlInput');
const imgPreview = document.getElementById('imagePreview');

if (imgInput && imgPreview) {

    imgInput.addEventListener('input', () => {

        const url = imgInput.value.trim();

        if (url) {

            imgPreview.src = url;

            imgPreview.classList.remove('d-none');

        } else {

            imgPreview.classList.add('d-none');

        }

    });

}


// ======================================================
// Loading Buttons
// ======================================================
document.querySelectorAll('form').forEach(form => {

    form.addEventListener('submit', () => {

        const btn = form.querySelector('button[type="submit"]');

        if (btn) {

            btn.disabled = true;

            btn.dataset.originalText = btn.innerHTML;

            btn.innerHTML = `
                <span class="spinner-border spinner-border-sm me-2"></span>
                Processing...
            `;

        }

    });

});


// ======================================================
// Scroll To Top Button
// ======================================================
const scrollBtn = document.getElementById('scrollTopBtn');

if (scrollBtn) {

    window.addEventListener('scroll', () => {

        if (window.scrollY > 300) {

            scrollBtn.classList.remove('d-none');

        } else {

            scrollBtn.classList.add('d-none');

        }

    });

    scrollBtn.addEventListener('click', () => {

        window.scrollTo({

            top: 0,
            behavior: 'smooth'

        });

    });

}


// ======================================================
// Quantity Input Controls
// ======================================================
document.querySelectorAll('.qty-inc').forEach(btn => {

    btn.addEventListener('click', () => {

        const input = btn.previousElementSibling;

        const max = parseInt(input.max);

        let value = parseInt(input.value);

        if (value < max) {

            input.value = value + 1;

        }

    });

});


document.querySelectorAll('.qty-dec').forEach(btn => {

    btn.addEventListener('click', () => {

        const input = btn.nextElementSibling;

        let value = parseInt(input.value);

        if (value > 1) {

            input.value = value - 1;

        }

    });

});


// ======================================================
// Bootstrap Tooltips
// ======================================================
const tooltipTriggerList = document.querySelectorAll(
    '[data-bs-toggle="tooltip"]'
);

tooltipTriggerList.forEach(el => {

    new bootstrap.Tooltip(el);

});


// ======================================================
// Bootstrap Popovers
// ======================================================
const popoverTriggerList = document.querySelectorAll(
    '[data-bs-toggle="popover"]'
);

popoverTriggerList.forEach(el => {

    new bootstrap.Popover(el);

});


// ======================================================
// AJAX Helper
// ======================================================
async function fetchJSON(url, options = {}) {

    const response = await fetch(url, {

        headers: {
            'Content-Type': 'application/json'
        },

        ...options

    });

    return await response.json();

}