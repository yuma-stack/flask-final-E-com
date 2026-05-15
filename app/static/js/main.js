// ShopKH – main.js

// Navbar scroll effect
const nav = document.getElementById('mainNav');
if (nav) {
  window.addEventListener('scroll', () => {
    nav.classList.toggle('scrolled', window.scrollY > 50);
  });
}

// Auto-dismiss alerts after 4s
document.querySelectorAll('.alert').forEach(alert => {
  setTimeout(() => {
    const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
    bsAlert?.close();
  }, 4000);
});

// Confirm delete dialogs (fallback for forms without inline onsubmit)
document.querySelectorAll('[data-confirm]').forEach(el => {
  el.addEventListener('click', e => {
    if (!confirm(el.dataset.confirm)) e.preventDefault();
  });
});

// Image URL preview on product form
const imgInput = document.getElementById('imageUrlInput');
if (imgInput) {
  imgInput.addEventListener('input', () => previewImage(imgInput.value));
}
