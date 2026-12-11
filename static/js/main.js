/**
 * Core interactions for Valuable Properties
 * - Sticky header shadow
 * - Mobile navigation drawer
 * - Project and testimonial carousels
 * - Property gallery thumbnail switcher
 * - Mobile filter drawer toggle
 * - Scroll reveal observer
 * - AJAX enquiry form validation & loading feedback
 */
(function () {
  'use strict';

  // Sticky header scroll elevation
  var header = document.getElementById('site-header');
  if (header) {
    window.addEventListener('scroll', function () {
      if (window.scrollY > 12) {
        header.classList.add('is-scrolled');
      } else {
        header.classList.remove('is-scrolled');
      }
    }, { passive: true });
  }

  // Mobile menu toggle
  var menuBtn = document.getElementById('mobile-menu-toggle');
  var mobileDrawer = document.getElementById('mobile-drawer');
  if (menuBtn && mobileDrawer) {
    menuBtn.addEventListener('click', function () {
      var expanded = menuBtn.getAttribute('aria-expanded') === 'true';
      menuBtn.setAttribute('aria-expanded', expanded ? 'false' : 'true');
      mobileDrawer.classList.toggle('is-open');
    });
  }

  // Mobile sidebar filter toggle (Properties page)
  var filterBtn = document.getElementById('mobile-filter-btn');
  var filterSidebar = document.getElementById('filter-sidebar');
  if (filterBtn && filterSidebar) {
    filterBtn.addEventListener('click', function () {
      filterSidebar.classList.toggle('is-open');
      var isOpen = filterSidebar.classList.contains('is-open');
      filterBtn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    });
  }

  // Generic carousel helper (Projects & Testimonials)
  function initCarousel(rootId, slideSelector, prevId, nextId) {
    var root = document.getElementById(rootId);
    if (!root) return;
    var slides = root.querySelectorAll(slideSelector);
    if (slides.length <= 1) return;

    var current = 0;
    var prevBtn = document.getElementById(prevId);
    var nextBtn = document.getElementById(nextId);

    function show(index) {
      slides[current].classList.remove('is-active');
      current = (index + slides.length) % slides.length;
      slides[current].classList.add('is-active');
    }

    if (prevBtn) prevBtn.addEventListener('click', function () { show(current - 1); });
    if (nextBtn) nextBtn.addEventListener('click', function () { show(current + 1); });
  }

  initCarousel('projects-carousel', '.project-slide', 'projects-prev', 'projects-next');
  initCarousel('testimonials-carousel', '.testimonial-slide', 'testimonials-prev', 'testimonials-next');

  // Property Detail Image Gallery
  var galleryMain = document.getElementById('gallery-main-img');
  var thumbs = document.querySelectorAll('.gallery-thumb');
  var galleryPrev = document.getElementById('gallery-prev');
  var galleryNext = document.getElementById('gallery-next');
  if (galleryMain && thumbs.length > 0) {
    var activeGalleryIndex = 0;
    function setGallerySlide(index) {
      activeGalleryIndex = (index + thumbs.length) % thumbs.length;
      thumbs.forEach(function (btn, idx) {
        btn.classList.toggle('is-active', idx === activeGalleryIndex);
      });
      var selectedSrc = thumbs[activeGalleryIndex].getAttribute('data-src');
      if (selectedSrc) {
        galleryMain.setAttribute('src', selectedSrc);
      }
    }

    thumbs.forEach(function (btn, idx) {
      btn.addEventListener('click', function () {
        setGallerySlide(idx);
      });
    });

    if (galleryPrev) galleryPrev.addEventListener('click', function () { setGallerySlide(activeGalleryIndex - 1); });
    if (galleryNext) galleryNext.addEventListener('click', function () { setGallerySlide(activeGalleryIndex + 1); });
  }

  // Scroll-triggered reveal animations
  var revealEls = document.querySelectorAll('.reveal');
  if (revealEls.length > 0) {
    var prefersReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReduced || !('IntersectionObserver' in window)) {
      revealEls.forEach(function (el) { el.classList.add('is-revealed'); });
    } else {
      var observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-revealed');
            observer.unobserve(entry.target);
          }
        });
      }, { threshold: 0.1 });

      revealEls.forEach(function (el) { observer.observe(el); });
    }
  }

  // Progressive AJAX enhancement for enquiry forms (contact, footer quick, detail)
  var enquiryForms = document.querySelectorAll('form[data-ajax-enquiry="true"]');
  enquiryForms.forEach(function (form) {
    form.addEventListener('submit', function (e) {
      var nameInput = form.querySelector('input[name="name"]');
      var phoneInput = form.querySelector('input[name="phone"]');
      var statusBox = form.querySelector('.form-status-box');
      var submitBtn = form.querySelector('button[type="submit"]');

      // Client-side validation
      var nameVal = nameInput ? nameInput.value.trim() : '';
      var phoneVal = phoneInput ? phoneInput.value.replace(/\D/g, '') : '';
      if (nameVal.length < 2) {
        e.preventDefault();
        if (statusBox) {
          statusBox.innerHTML = '<div class="alert alert-error">Please enter your full name (at least 2 characters).</div>';
        }
        if (nameInput) nameInput.focus();
        return;
      }
      if (phoneVal.length < 10 || phoneVal.length > 15) {
        e.preventDefault();
        if (statusBox) {
          statusBox.innerHTML = '<div class="alert alert-error">Please enter a valid 10-digit phone or WhatsApp number.</div>';
        }
        if (phoneInput) phoneInput.focus();
        return;
      }

      // Only intercept with fetch when data-fetch="true" (e.g. footer quick bar or contact form)
      if (form.getAttribute('data-fetch') !== 'true') {
        if (submitBtn) {
          submitBtn.disabled = true;
          submitBtn.textContent = 'Sending...';
        }
        return;
      }

      e.preventDefault();
      var originalBtnHtml = submitBtn ? submitBtn.innerHTML : '';
      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.textContent = 'Sending...';
      }
      if (statusBox) {
        statusBox.innerHTML = '';
      }

      var formData = new FormData(form);
      fetch(form.action || window.location.href, {
        method: 'POST',
        headers: { 'X-Requested-With': 'XMLHttpRequest' },
        body: formData
      })
        .then(function (res) {
          return res.json().then(function (data) {
            return { ok: res.ok, data: data };
          });
        })
        .then(function (result) {
          if (result.ok && result.data.ok) {
            if (statusBox) {
              statusBox.innerHTML = '<div class="alert alert-success">' + result.data.message + '</div>';
            }
            form.reset();
          } else {
            var errorMsg = 'Please check your details and try again.';
            if (result.data && result.data.errors) {
              var firstKey = Object.keys(result.data.errors)[0];
              if (firstKey && result.data.errors[firstKey].length) {
                errorMsg = result.data.errors[firstKey][0];
              }
            }
            if (statusBox) {
              statusBox.innerHTML = '<div class="alert alert-error">' + errorMsg + '</div>';
            }
          }
        })
        .catch(function () {
          if (statusBox) {
            statusBox.innerHTML = '<div class="alert alert-error">Unable to submit right now. Please call or WhatsApp us directly.</div>';
          }
        })
        .finally(function () {
          if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.innerHTML = originalBtnHtml;
          }
        });
    });
  });
})();
