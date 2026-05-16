/**
 * medipredict.js — Global JS utilities
 */

// Animate all .confidence-bar elements on page load
document.addEventListener('DOMContentLoaded', function () {
  // Animate confidence bars in history table
  document.querySelectorAll('.confidence-fill').forEach(function (el) {
    const targetWidth = el.style.width;
    el.style.width = '0%';
    setTimeout(function () {
      el.style.width = targetWidth;
    }, 200);
  });

  // Auto-dismiss alerts after 4s
  document.querySelectorAll('.alert-dismissible').forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 4000);
  });

  // Animate stat values with count-up
  document.querySelectorAll('.stat-value').forEach(function (el) {
    const target = parseInt(el.textContent, 10);
    if (isNaN(target) || target === 0) return;
    let current = 0;
    const step = Math.max(1, Math.floor(target / 30));
    const timer = setInterval(function () {
      current = Math.min(current + step, target);
      el.textContent = current;
      if (current >= target) clearInterval(timer);
    }, 30);
  });
});
