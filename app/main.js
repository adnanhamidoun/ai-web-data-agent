/* ════════════════════════════════════════════════════════════
   MAIN.JS — PPT-style slide engine, particles, animations
   ════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  // ── CONSTANTS ─────────────────────────────────────────────
  const DESIGN_W = 1920;
  const DESIGN_H = 1080;

  // ── STATE ──────────────────────────────────────────────────
  const slides = document.querySelectorAll('.slide');
  const dots   = document.querySelectorAll('.nav-dot');
  const total  = slides.length;
  let current  = 0;
  let transitioning = false;

  // ── HELPERS ────────────────────────────────────────────────
  const $ = (sel, ctx = document) => ctx.querySelector(sel);
  const updateCounter = () => {
    $('#current-slide').textContent = String(current + 1).padStart(2, '0');
    $('#total-slides').textContent  = String(total).padStart(2, '0');
  };
  const updateProgress = () => {
    $('#progress-fill').style.width = `${((current + 1) / total) * 100}%`;
  };
  const updateDots = () => {
    dots.forEach((d, i) => d.classList.toggle('active', i === current));
  };

  // ── VIEWPORT SCALE (PPT-style fit) ────────────────────────
  // Calculates scale so that 1920×1080 fits inside any viewport
  // with letterboxing if aspect ratios don't match.
  function updateSlideScale() {
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const scaleX = vw / DESIGN_W;
    const scaleY = vh / DESIGN_H;
    const scale = Math.min(scaleX, scaleY);
    // Apply to all slides via CSS custom property
    document.documentElement.style.setProperty('--slide-scale', scale);
  }
  updateSlideScale();
  window.addEventListener('resize', updateSlideScale);
  // Also update on fullscreen change
  document.addEventListener('fullscreenchange', () => {
    // Small delay to let the browser settle the new dimensions
    setTimeout(updateSlideScale, 100);
  });

  // ── ENTRANCE ANIMATIONS ───────────────────────────────────
  function triggerAnimations(slide) {
    const items = slide.querySelectorAll('.animate-in');
    items.forEach(el => el.classList.remove('visible'));
    items.forEach(el => {
      const delay = parseInt(el.dataset.delay || 0, 10);
      setTimeout(() => el.classList.add('visible'), delay);
    });
  }

  // ── GO TO SLIDE ────────────────────────────────────────────
  function goTo(index) {
    if (index === current || index < 0 || index >= total || transitioning) return;
    transitioning = true;
    const direction = index > current ? 1 : -1;
    const prevSlide = slides[current];
    const nextSlide = slides[index];

    // Remove visible from old slide elements
    prevSlide.querySelectorAll('.animate-in').forEach(el => el.classList.remove('visible'));

    // Exit old slide
    prevSlide.classList.remove('active');
    if (direction > 0) prevSlide.classList.add('exit-up');

    // Enter new slide
    nextSlide.classList.remove('exit-up');
    nextSlide.classList.add('active');

    current = index;
    updateCounter();
    updateProgress();
    updateDots();

    // Use rAF to ensure the active class has painted before triggering animations
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        triggerAnimations(nextSlide);
      });
    });

    // Cleanup exit class
    setTimeout(() => {
      prevSlide.classList.remove('exit-up');
      transitioning = false;
    }, 850);
  }

  function next() { goTo(current + 1); }
  function prev() { goTo(current - 1); }

  // ── KEYBOARD ───────────────────────────────────────────────
  document.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown' || e.key === ' ' || e.key === 'PageDown') {
      e.preventDefault(); next();
    }
    if (e.key === 'ArrowLeft'  || e.key === 'ArrowUp' || e.key === 'PageUp') {
      e.preventDefault(); prev();
    }
    if (e.key === 'Home') { e.preventDefault(); goTo(0); }
    if (e.key === 'End')  { e.preventDefault(); goTo(total - 1); }
    if (e.key === 'f' || e.key === 'F') {
      if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen().catch(() => {});
      } else {
        document.exitFullscreen();
      }
    }
    // Escape already exits fullscreen natively
  });

  // ── TOUCH / SWIPE ──────────────────────────────────────────
  let touchStartX = 0;
  let touchStartY = 0;
  document.addEventListener('touchstart', e => {
    touchStartX = e.touches[0].clientX;
    touchStartY = e.touches[0].clientY;
  }, { passive: true });
  document.addEventListener('touchend', e => {
    const dx = touchStartX - e.changedTouches[0].clientX;
    const dy = touchStartY - e.changedTouches[0].clientY;
    // Prefer horizontal swipe, fallback to vertical
    if (Math.abs(dx) > Math.abs(dy) && Math.abs(dx) > 50) {
      dx > 0 ? next() : prev();
    } else if (Math.abs(dy) > 50) {
      dy > 0 ? next() : prev();
    }
  });

  // ── MOUSE WHEEL ────────────────────────────────────────────
  let wheelTimeout = false;
  document.addEventListener('wheel', e => {
    if (wheelTimeout) return;
    e.preventDefault();
    if (e.deltaY > 30) {
      wheelTimeout = true; next();
      setTimeout(() => { wheelTimeout = false; }, 1000);
    } else if (e.deltaY < -30) {
      wheelTimeout = true; prev();
      setTimeout(() => { wheelTimeout = false; }, 1000);
    }
  }, { passive: false });

  // ── CLICK TO ADVANCE ───────────────────────────────────────
  // Click on empty areas of the slide to go forward
  slides.forEach(slide => {
    slide.addEventListener('click', e => {
      // Don't trigger on interactive elements
      if (e.target.closest('a, button, .nav-dot, .problem-card, .feature-card')) return;
      next();
    });
  });

  // ── NAV DOTS CLICK ─────────────────────────────────────────
  dots.forEach(dot => {
    dot.addEventListener('click', e => {
      e.stopPropagation();
      goTo(parseInt(dot.dataset.slide, 10));
    });
  });

  // ── PARTICLES ──────────────────────────────────────────────
  function initParticles() {
    const canvas = $('#particles-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let W, H;
    const particles = [];
    const COUNT = 60;

    function resize() {
      W = canvas.width  = window.innerWidth;
      H = canvas.height = window.innerHeight;
    }
    resize();
    window.addEventListener('resize', resize);

    for (let i = 0; i < COUNT; i++) {
      particles.push({
        x: Math.random() * W,
        y: Math.random() * H,
        r: Math.random() * 2 + 0.5,
        dx: (Math.random() - 0.5) * 0.4,
        dy: (Math.random() - 0.5) * 0.4,
        opacity: Math.random() * 0.5 + 0.1,
      });
    }

    function draw() {
      ctx.clearRect(0, 0, W, H);
      for (const p of particles) {
        p.x += p.dx; p.y += p.dy;
        if (p.x < 0) p.x = W; if (p.x > W) p.x = 0;
        if (p.y < 0) p.y = H; if (p.y > H) p.y = 0;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(108,99,255,${p.opacity})`;
        ctx.fill();
      }
      // Draw lines between close particles
      for (let i = 0; i < particles.length; i++) {
        for (let j = i + 1; j < particles.length; j++) {
          const ddx = particles[i].x - particles[j].x;
          const ddy = particles[i].y - particles[j].y;
          const dist = Math.sqrt(ddx*ddx + ddy*ddy);
          if (dist < 120) {
            ctx.beginPath();
            ctx.moveTo(particles[i].x, particles[i].y);
            ctx.lineTo(particles[j].x, particles[j].y);
            ctx.strokeStyle = `rgba(108,99,255,${0.08 * (1 - dist/120)})`;
            ctx.lineWidth = 0.5;
            ctx.stroke();
          }
        }
      }
      requestAnimationFrame(draw);
    }
    draw();
  }

  // ── INIT ───────────────────────────────────────────────────
  updateCounter();
  updateProgress();
  triggerAnimations(slides[0]);
  initParticles();

  // Hide keyboard hint after 5s
  setTimeout(() => {
    const hint = $('#keyboard-hint');
    if (hint) hint.style.opacity = '0';
  }, 6000);

})();
