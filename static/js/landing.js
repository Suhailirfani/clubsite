/* ==========================================================================
   UNITED THAZHAPRA — LANDING INTERACTIONS
   ========================================================================== */
document.addEventListener('DOMContentLoaded', () => {
  // 1. Floating Navbar Scroll Polish
  const navWrap = document.getElementById('navWrap');
  const onScroll = () => {
    if (!navWrap) return;
    navWrap.classList.toggle('scrolled', window.scrollY > 28);
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // 2. Mobile Navigation Drawer with Explicit Close Button
  const menuBtn = document.getElementById('mobileMenuBtn');
  const drawer = document.getElementById('mobileDrawer');
  const closeBtn = document.getElementById('mobileDrawerClose');
  const toggleDrawer = (forceState) => {
    if (!menuBtn || !drawer) return;
    const isOpen = typeof forceState === 'boolean'
      ? forceState
      : !drawer.classList.contains('active');
    drawer.classList.toggle('active', isOpen);
    drawer.setAttribute('aria-hidden', String(!isOpen));
    menuBtn.setAttribute('aria-expanded', String(isOpen));
    menuBtn.innerHTML = isOpen
      ? '<i class="fa-solid fa-xmark"></i>'
      : '<i class="fa-solid fa-bars"></i>';
    document.body.style.overflow = isOpen ? 'hidden' : '';
  };

  if (menuBtn && drawer) {
    menuBtn.addEventListener('click', () => toggleDrawer());
    if (closeBtn) {
      closeBtn.addEventListener('click', () => toggleDrawer(false));
    }
    drawer.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => toggleDrawer(false));
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && drawer.classList.contains('active')) {
        toggleDrawer(false);
      }
    });
  }

  // 3. Interactive 3D Tilt + Holographic Glare on Digital Squad Pass
  const squadPass = document.getElementById('squadPass');
  if (squadPass && window.matchMedia('(pointer: fine)').matches) {
    squadPass.addEventListener('mousemove', (e) => {
      const rect = squadPass.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      const px = (x / rect.width) * 100;
      const py = (y / rect.height) * 100;
      const rotateY = ((x / rect.width) - 0.5) * 14;
      const rotateX = ((y / rect.height) - 0.5) * -14;

      squadPass.style.setProperty('--mx', `${px.toFixed(1)}%`);
      squadPass.style.setProperty('--my', `${py.toFixed(1)}%`);
      squadPass.style.transform = `rotateX(${rotateX.toFixed(2)}deg) rotateY(${rotateY.toFixed(2)}deg)`;
    });

    squadPass.addEventListener('mouseleave', () => {
      squadPass.style.setProperty('--mx', '50%');
      squadPass.style.setProperty('--my', '35%');
      squadPass.style.transform = 'rotateX(0deg) rotateY(0deg)';
    });
  }

  // 4. Interactive Matchday Kit Studio Switcher
  const kitThemes = {
    home: {
      name: "HOME STRIPES '26",
      tag: 'OFFICIAL MATCHDAY EDITION',
      base: '#0e0e13',
      stripe: '#f3f3ee',
      sleeve: '#111118',
      trim: '#FFE600',
      collar: '#E61E32',
      textFill: '#FFE600',
      stripeOpacity: '0.92',
    },
    volt: {
      name: "AWAY VOLT '26",
      tag: 'FLOODLIGHT NIGHT DROP',
      base: '#FFE600',
      stripe: '#09090d',
      sleeve: '#f2da00',
      trim: '#09090d',
      collar: '#09090d',
      textFill: '#09090d',
      stripeOpacity: '0.16',
    },
    crimson: {
      name: "CRIMSON THIRD '26",
      tag: 'LIMITED COLLECTOR EDITION',
      base: '#16080b',
      stripe: '#E61E32',
      sleeve: '#1e090e',
      trim: '#FFE600',
      collar: '#FFE600',
      textFill: '#FFFFFF',
      stripeOpacity: '0.32',
    },
  };

  const kitBtns = document.querySelectorAll('.kit-btn[data-kit]');
  const kitTitleEl = document.getElementById('kitTitle');
  const kitTagEl = document.getElementById('kitTag');
  const jBase = document.getElementById('jerseyBase');
  const jSleeves = document.querySelectorAll('.jersey-sleeve');
  const jStripes = document.getElementById('jerseyStripes');
  const jTrims = document.querySelectorAll('.jersey-trim');
  const jCollar = document.getElementById('jerseyCollar');
  const jText = document.getElementById('jerseyFrontText');

  kitBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.kit;
      const theme = kitThemes[key];
      if (!theme) return;

      kitBtns.forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');

      if (kitTitleEl) kitTitleEl.textContent = theme.name;
      if (kitTagEl) kitTagEl.textContent = theme.tag;
      if (jBase) jBase.setAttribute('fill', theme.base);
      jSleeves.forEach((s) => s.setAttribute('fill', theme.sleeve));
      if (jStripes) {
        jStripes.setAttribute('fill', theme.stripe);
        jStripes.setAttribute('opacity', theme.stripeOpacity);
      }
      jTrims.forEach((t) => t.setAttribute('fill', theme.trim));
      if (jCollar) jCollar.setAttribute('stroke', theme.collar);
      if (jText) jText.setAttribute('fill', theme.textFill);
    });
  });

  // 5. Weekly Club Pulse Tabs
  const pulseTabs = document.querySelectorAll('.pulse-tab[data-pulse]');
  const pulsePanels = document.querySelectorAll('.pulse-panel[data-pulse-panel]');

  pulseTabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      const target = tab.dataset.pulse;
      pulseTabs.forEach((t) => {
        t.classList.toggle('active', t === tab);
        t.setAttribute('aria-selected', String(t === tab));
      });
      pulsePanels.forEach((panel) => {
        panel.classList.toggle('active', panel.dataset.pulsePanel === target);
      });
    });
  });

  // 6. Scroll Reveal Observer
  const revealEls = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('in-view');
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }
    );
    revealEls.forEach((el) => observer.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add('in-view'));
  }
});
