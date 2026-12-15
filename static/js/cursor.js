/* ==========================================================================
   One Tab Community — Robust Mouse Cursor Physics (Zero Drift Architecture)
   ========================================================================== */

export function initCustomCursor() {
  if (window.matchMedia('(hover: none) or (pointer: coarse)').matches) {
    return;
  }

  // Remove existing cursor elements to prevent duplicates
  document.querySelectorAll('.custom-cursor-dot, .custom-cursor-ring').forEach(el => el.remove());

  // 1. Parent Dot Container & Visual Inner
  const dot = document.createElement('div');
  dot.className = 'custom-cursor-dot custom-cursor-hidden';
  const dotInner = document.createElement('div');
  dotInner.className = 'cursor-dot-inner';
  dot.appendChild(dotInner);
  document.body.appendChild(dot);

  // 2. Parent Ring Container & Visual Inner
  const ring = document.createElement('div');
  ring.className = 'custom-cursor-ring custom-cursor-hidden';
  const ringInner = document.createElement('div');
  ringInner.className = 'cursor-ring-inner';

  const scrollIndicator = document.createElement('span');
  scrollIndicator.className = 'cursor-scroll-indicator';
  scrollIndicator.innerHTML = '▲';
  ringInner.appendChild(scrollIndicator);

  ring.appendChild(ringInner);
  document.body.appendChild(ring);

  let mouseX = -100;
  let mouseY = -100;
  let ringX = -100;
  let ringY = -100;
  let isVisible = false;
  let scrollTimeout = null;
  let dragTimeout = null;

  // Track Mouse Movement
  window.addEventListener('mousemove', (e) => {
    mouseX = e.clientX;
    mouseY = e.clientY;

    if (!isVisible) {
      isVisible = true;
      dot.classList.remove('custom-cursor-hidden');
      ring.classList.remove('custom-cursor-hidden');
      ringX = mouseX;
      ringY = mouseY;
    }

    // Direct positioning of the parent dot - NEVER touches scale/animation
    dot.style.transform = `translate3d(${mouseX}px, ${mouseY}px, 0)`;
  });

  // 1. Left Click & Hold
  window.addEventListener('mousedown', (e) => {
    if (e.button === 0) {
      dot.classList.add('cursor-left-click');
      ring.classList.add('cursor-left-click');

      dragTimeout = setTimeout(() => {
        ring.classList.add('cursor-grabbing');
      }, 160);
    } else if (e.button === 2) {
      // 2. Right Click
      ring.classList.add('cursor-right-click');
      setTimeout(() => {
        ring.classList.remove('cursor-right-click');
      }, 480);
    }
  });

  window.addEventListener('mouseup', () => {
    clearTimeout(dragTimeout);
    dot.classList.remove('cursor-left-click');
    ring.classList.remove('cursor-left-click');
    ring.classList.remove('cursor-grabbing');
  });

  // 3. Scroll Wheel Animation (Directional Up/Down)
  window.addEventListener('wheel', (e) => {
    clearTimeout(scrollTimeout);

    if (e.deltaY > 0) {
      scrollIndicator.innerHTML = '▼';
      ring.classList.add('cursor-scrolling-down');
      ring.classList.remove('cursor-scrolling-up');
    } else {
      scrollIndicator.innerHTML = '▲';
      ring.classList.add('cursor-scrolling-up');
      ring.classList.remove('cursor-scrolling-down');
    }

    scrollTimeout = setTimeout(() => {
      ring.classList.remove('cursor-scrolling-down');
      ring.classList.remove('cursor-scrolling-up');
    }, 380);
  }, { passive: true });

  // 4. Window Enter / Leave
  document.addEventListener('mouseleave', () => {
    isVisible = false;
    dot.classList.add('custom-cursor-hidden');
    ring.classList.add('custom-cursor-hidden');
  });

  document.addEventListener('mouseenter', () => {
    isVisible = true;
    dot.classList.remove('custom-cursor-hidden');
    ring.classList.remove('custom-cursor-hidden');
  });

  // 5. Context Aware Hover States (Text vs Clickable)
  function attachElementListeners() {
    const clickables = document.querySelectorAll('a, button, [role="button"], .card, .btn, .hover-glow, .rule-tab-btn, select, .stream-card');
    clickables.forEach(el => {
      el.addEventListener('mouseenter', () => {
        dot.classList.add('cursor-hover');
        ring.classList.add('cursor-hover');
      });
      el.addEventListener('mouseleave', () => {
        dot.classList.remove('cursor-hover');
        ring.classList.remove('cursor-hover');
      });
    });

    const textInputs = document.querySelectorAll('input[type="text"], input[type="password"], input[type="email"], textarea, code, pre');
    textInputs.forEach(el => {
      el.addEventListener('mouseenter', () => {
        dot.classList.add('cursor-text');
        ring.classList.add('cursor-text');
      });
      el.addEventListener('mouseleave', () => {
        dot.classList.remove('cursor-text');
        ring.classList.remove('cursor-text');
      });
    });
  }

  attachElementListeners();

  // Smooth lerp loop for the parent ring
  function animateRing() {
    ringX += (mouseX - ringX) * 0.18;
    ringY += (mouseY - ringY) * 0.18;

    ring.style.transform = `translate3d(${ringX}px, ${ringY}px, 0)`;
    requestAnimationFrame(animateRing);
  }

  requestAnimationFrame(animateRing);

  // Keep hover listeners up to date on dynamic DOM changes
  const observer = new MutationObserver(() => {
    attachElementListeners();
  });
  observer.observe(document.body, { childList: true, subtree: true });
}
