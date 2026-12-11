/**
 * Custom Desktop Cursor for Valuable Properties
 * - Plain vanilla JS, requestAnimationFrame() + lerp()
 * - Native OS cursor remains visible at all times
 * - Hidden on touch devices, coarse pointers, and reduced-motion preferences
 */
(function () {
  'use strict';

  var finePointer = window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var reducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!finePointer || reducedMotion) {
    return;
  }

  var dot = document.getElementById('vp-cursor-dot');
  var ring = document.getElementById('vp-cursor-ring');
  if (!dot || !ring) {
    return;
  }

  function lerp(start, end, amount) {
    return start + (end - start) * amount;
  }

  var mouseX = -100;
  var mouseY = -100;
  var ringX = -100;
  var ringY = -100;
  var isVisible = false;
  var rafId = null;

  function render() {
    ringX = lerp(ringX, mouseX, 0.16);
    ringY = lerp(ringY, mouseY, 0.16);

    dot.style.transform = 'translate3d(' + mouseX + 'px, ' + mouseY + 'px, 0)';
    ring.style.transform = 'translate3d(' + ringX.toFixed(2) + 'px, ' + ringY.toFixed(2) + 'px, 0)';

    rafId = window.requestAnimationFrame(render);
  }

  document.addEventListener('mousemove', function (e) {
    mouseX = e.clientX;
    mouseY = e.clientY;
    if (!isVisible) {
      ringX = mouseX;
      ringY = mouseY;
      isVisible = true;
      dot.classList.add('is-visible');
      ring.classList.add('is-visible');
      if (!rafId) {
        rafId = window.requestAnimationFrame(render);
      }
    }
  }, { passive: true });

  document.addEventListener('mouseleave', function () {
    isVisible = false;
    dot.classList.remove('is-visible');
    ring.classList.remove('is-visible');
  });

  var interactiveSelector = 'a, button, input, select, textarea, .property-card, .project-card, .category-card';
  document.addEventListener('mouseover', function (e) {
    if (e.target && e.target.closest(interactiveSelector)) {
      ring.classList.add('is-hovering');
    }
  });

  document.addEventListener('mouseout', function (e) {
    if (e.target && e.target.closest(interactiveSelector)) {
      ring.classList.remove('is-hovering');
    }
  });
})();
