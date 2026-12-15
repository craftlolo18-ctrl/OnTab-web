/* ==========================================================================
   One Tab Community — Client Interactions
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  setupNavbar();
  setupScrollReveal();
  setupCardMouseGlow();
  setupLiveStatusPoll();
  setupLiveStreamersPoll();
});

/* 1. Navbar & Mobile Drawer */
function setupNavbar() {
  const navbarWrapper = document.querySelector('.navbar-wrapper');
  const hamburgerBtn = document.getElementById('hamburger-btn');
  const closeDrawerBtn = document.getElementById('close-drawer-btn');
  const mobileDrawer = document.getElementById('mobile-drawer');
  const mobileNavLinks = document.querySelectorAll('.mobile-nav-link');

  window.addEventListener('scroll', () => {
    if (window.scrollY > 40) {
      navbarWrapper?.classList.add('scrolled');
    } else {
      navbarWrapper?.classList.remove('scrolled');
    }
  });

  function toggleMenu(open) {
    if (open) {
      mobileDrawer?.classList.add('open');
      hamburgerBtn?.setAttribute('aria-expanded', 'true');
      document.body.style.overflow = 'hidden';
    } else {
      mobileDrawer?.classList.remove('open');
      hamburgerBtn?.setAttribute('aria-expanded', 'false');
      document.body.style.overflow = '';
    }
  }

  hamburgerBtn?.addEventListener('click', () => toggleMenu(true));
  closeDrawerBtn?.addEventListener('click', () => toggleMenu(false));

  mobileNavLinks.forEach(link => {
    link.addEventListener('click', () => toggleMenu(false));
  });
}

/* 2. Scroll Reveal Observer */
function setupScrollReveal() {
  const reveals = document.querySelectorAll('.reveal');

  // Immediately reveal elements that are already in viewport
  reveals.forEach(el => {
    const rect = el.getBoundingClientRect();
    if (rect.top < window.innerHeight) {
      el.classList.add('active');
    }
  });

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('active');
      }
    });
  }, { threshold: 0.1 });

  reveals.forEach(el => observer.observe(el));
}

/* 3. Mouse Glow on Cards */
function setupCardMouseGlow() {
  document.addEventListener('mousemove', (e) => {
    document.querySelectorAll('.hover-glow').forEach(card => {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      card.style.setProperty('--mouse-x', `${x}px`);
      card.style.setProperty('--mouse-y', `${y}px`);
    });
  });
}

/* 4. Live Server Status Polling */
function setupLiveStatusPoll() {
  const playerCounter = document.getElementById('live-player-counter');
  if (!playerCounter) return;

  setInterval(async () => {
    try {
      const res = await fetch('/api/status/');
      if (res.ok) {
        const data = await res.json();
        playerCounter.textContent = `${data.players} / ${data.max}`;
      }
    } catch (e) {
      // silent fallback
    }
  }, 8000);
}

/* 5. Live Streamers Auto-Sync (Real-time Viewers & Status) */
function setupLiveStreamersPoll() {
  const streamsGrid = document.querySelector('.streams-grid');
  if (!streamsGrid) return;

  setInterval(async () => {
    try {
      const res = await fetch('/api/streamers/live-data/');
      if (res.ok) {
        const data = await res.json();
        // Dynamically update viewers badge and live tags
        data.streamers.forEach(s => {
          const card = document.querySelector(`[data-streamer-id="${s.id}"]`);
          if (card) {
            const viewersEl = card.querySelector('.viewers-badge');
            if (viewersEl) viewersEl.innerHTML = `👁 ${s.viewers} بیننده`;
            const liveBadge = card.querySelector('.live-badge');
            if (liveBadge) {
              liveBadge.textContent = s.is_live ? 'LIVE' : 'OFFLINE';
              liveBadge.style.background = s.is_live ? '#ffffff' : 'rgba(255,255,255,0.08)';
              liveBadge.style.color = s.is_live ? '#000000' : '#888888';
            }
          }
        });
      }
    } catch (e) {}
  }, 20000);
}
