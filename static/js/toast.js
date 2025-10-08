// static/js/toast.js
(function(){
  const toast = document.getElementById('toast-component');
  if (!toast) return;
  const titleEl = document.getElementById('toast-title');
  const msgEl = document.getElementById('toast-message');
  const iconEl = document.getElementById('toast-icon');
  let hideTimer = null;

  window.showToast = function(title, message = '', type = 'normal', duration = 3000) {
    if (!toast) return;
    toast.classList.remove('bg-red-50','border-red-500','text-red-600','bg-green-50','border-green-500','text-green-600','bg-white','border-gray-300','text-gray-800');
    toast.style.border = '';

    if (type === 'success') {
      toast.classList.add('bg-green-50','border-green-500','text-green-600');
      toast.style.border = '1px solid #22c55e';
      iconEl.textContent = '✓';
    } else if (type === 'error') {
      toast.classList.add('bg-red-50','border-red-500','text-red-600');
      toast.style.border = '1px solid #ef4444';
      iconEl.textContent = '⚠';
    } else {
      toast.classList.add('bg-white','border-gray-300','text-gray-800');
      toast.style.border = '1px solid #d1d5db';
      iconEl.textContent = 'ℹ';
    }

    titleEl.textContent = title || '';
    msgEl.textContent = message || '';

    toast.classList.remove('opacity-0','translate-y-16');
    toast.classList.add('opacity-100','translate-y-0');

    if (hideTimer) clearTimeout(hideTimer);
    hideTimer = setTimeout(() => {
      toast.classList.remove('opacity-100','translate-y-0');
      toast.classList.add('opacity-0','translate-y-16');
    }, duration);
  };
})();
