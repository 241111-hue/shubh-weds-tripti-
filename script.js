document.addEventListener('DOMContentLoaded', () => {
  /* ================= RSVP WHATSAPP CONFIG ================= */
  const RSVP_WHATSAPP_NUMBER = "919910888417"; // Apna WhatsApp number digits mein daalein (e.g. 9198XXXXXXXX)

  /* ================= HELPER: ROYAL TOAST ================= */
  const royalToast = document.getElementById('royalToast');
  let toastTimer;
  function showRoyalToast(msg) {
    if (!royalToast) return;
    royalToast.textContent = msg;
    royalToast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => royalToast.classList.remove('show'), 2600);
  }

  /* ================= 0. GATE & PALACE IMAGE AUTO-DETECTOR ================= */
  const gateCandidates = ['Gate.jpeg', 'images/gate.jpg', 'gate.jpg', 'images/gate.png'];
  (function resolveGateImage(index) {
    if (index >= gateCandidates.length) return;
    const probe = new Image();
    probe.decoding = 'async';
    probe.onload = () => {
      document.querySelectorAll('.gate-door').forEach((door) => {
        door.style.backgroundImage = `url('${gateCandidates[index]}')`;
        door.style.backgroundSize = '200% 100%';
        door.style.backgroundRepeat = 'no-repeat';
        door.style.backgroundPosition = door.classList.contains('gate-left') ? 'left center' : 'right center';
      });
    };
    probe.onerror = () => resolveGateImage(index + 1);
    probe.src = gateCandidates[index];
  })(0);

  const heroPalaceImg = document.getElementById('heroPalaceImg');
  const palaceBackdrop = document.getElementById('palaceBackdrop');
  const palaceCandidates = ['Open.jpeg', 'images/palace.jpg', 'palace.jpg'];
  (function resolvePalaceImage(index) {
    if (index >= palaceCandidates.length) return;
    const probe = new Image();
    probe.decoding = 'async';
    probe.onload = () => {
      if (heroPalaceImg) {
        heroPalaceImg.src = palaceCandidates[index];
        heroPalaceImg.style.opacity = '1';
      }
      if (palaceBackdrop) {
        palaceBackdrop.style.backgroundImage = `url('${palaceCandidates[index]}')`;
        palaceBackdrop.style.backgroundSize = 'cover';
        palaceBackdrop.style.backgroundPosition = 'center center';
      }
    };
    probe.onerror = () => resolvePalaceImage(index + 1);
    probe.src = palaceCandidates[index];
  })(0);

  document.querySelectorAll('img:not(#heroPalaceImg)').forEach((img) => {
    const fallbacks = (img.dataset.fallbacks || '')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    let fbIdx = 0;

    img.addEventListener('error', function handleImgFallback() {
      if (fbIdx < fallbacks.length) {
        this.setAttribute('src', fallbacks[fbIdx++]);
        return;
      }
      const src = this.getAttribute('src') || '';
      if (src.startsWith('images/')) {
        this.setAttribute('src', src.replace('images/', ''));
      } else {
        this.style.opacity = '0';
      }
    });
  });

  /* ================= 0A. PRELOADER ================= */
  const preloader = document.getElementById('royalPreloader');
  window.addEventListener('load', () => {
    setTimeout(() => preloader && preloader.classList.add('hidden'), 350);
  });
  setTimeout(() => preloader && preloader.classList.add('hidden'), 1100);

  /* ================= 0B. PERSONALIZED ?guest= LINK GREETING ================= */
  const rawGuest = new URLSearchParams(window.location.search).get('guest');
  if (rawGuest && rawGuest.trim()) {
    const cleanGuest = rawGuest.trim().replace(/\+/g, ' ').slice(0, 80);
    const guestDisplay = document.getElementById('guestDisplayName');
    const postcardLine = document.getElementById('postcardGuestLine');
    const guestInput = document.getElementById('guestName');
    if (guestDisplay) guestDisplay.textContent = cleanGuest;
    if (postcardLine) postcardLine.textContent = cleanGuest;
    if (guestInput) guestInput.value = cleanGuest;
  }

  /* ================= 1. AUDIO CHIME TOGGLE ================= */
  const musicToggle = document.getElementById('musicToggle');
  const vinylDisc = document.getElementById('vinylDisc');
  let isPlaying = false;
  let chimeTimer = null;

  function playRoyalTempleChime() {
    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const now = ctx.currentTime;
      [528, 792, 1056].forEach((freq, idx) => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = 'sine';
        osc.frequency.setValueAtTime(freq, now);
        gain.gain.setValueAtTime(0.001, now);
        gain.gain.exponentialRampToValueAtTime(0.06 / (idx + 1), now + 0.04);
        gain.gain.exponentialRampToValueAtTime(0.0001, now + 1.8);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 1.85);
      });
    } catch (_) {}
  }

  function startWeddingMusic() {
    if (isPlaying) return;
    isPlaying = true;
    vinylDisc?.classList.add('spinning');
    musicToggle?.classList.add('playing-glow');
    playRoyalTempleChime();
    chimeTimer = setInterval(playRoyalTempleChime, 2600);
  }

  function stopWeddingMusic() {
    isPlaying = false;
    clearInterval(chimeTimer);
    vinylDisc?.classList.remove('spinning');
    musicToggle?.classList.remove('playing-glow');
  }

  musicToggle?.addEventListener('click', (e) => {
    e.stopPropagation();
    if (isPlaying) stopWeddingMusic();
    else startWeddingMusic();
  });

  /* ================= 2. PETALS, FIREFLIES & SPARKLE TRAIL ================= */
  const petalLayer = document.getElementById('petalLayer');
  const petalColors = ['#f4acb7', '#ffccd5', '#e5c37b', '#f8ad9d'];

  function spawnFallingPetals(count = 10, fastBurst = false) {
    if (!petalLayer) return;
    for (let i = 0; i < count; i++) {
      const petal = document.createElement('span');
      petal.className = 'petal';
      const size = Math.random() * 7 + 6;
      petal.style.width = `${size}px`;
      petal.style.height = `${size * 0.75}px`;
      petal.style.left = `${Math.random() * 100}%`;
      petal.style.background = petalColors[i % petalColors.length];
      if (fastBurst) {
        petal.style.animationDuration = `${Math.random() * 2.5 + 3}s`;
        petal.style.animationDelay = `${Math.random() * 0.4}s`;
        setTimeout(() => petal.remove(), 5800);
      } else {
        petal.style.animationDuration = `${Math.random() * 8 + 9}s`;
        petal.style.animationDelay = `${Math.random() * 6}s`;
      }
      petalLayer.appendChild(petal);
    }
  }
  spawnFallingPetals(10, false);

  const heroFireflies = document.getElementById('heroFireflies');
  if (heroFireflies) {
    for (let i = 0; i < 10; i++) {
      const ff = document.createElement('span');
      ff.className = 'firefly';
      ff.style.left = `${Math.random() * 94 + 3}%`;
      ff.style.top = `${Math.random() * 88 + 6}%`;
      ff.style.animationDuration = `${Math.random() * 3.5 + 3}s`;
      ff.style.animationDelay = `${Math.random() * 3}s`;
      heroFireflies.appendChild(ff);
    }
  }

  let lastSparkleTime = 0;
  function createSparkleTrail(x, y) {
    const now = Date.now();
    if (now - lastSparkleTime < 90) return;
    lastSparkleTime = now;
    const sp = document.createElement('span');
    sp.className = 'cursor-sparkle';
    sp.style.left = `${x}px`;
    sp.style.top = `${y}px`;
    document.body.appendChild(sp);
    setTimeout(() => sp.remove(), 800);
  }
  window.addEventListener('mousemove', (e) => createSparkleTrail(e.clientX, e.clientY), { passive: true });
  window.addEventListener('touchmove', (e) => {
    if (e.touches[0]) createSparkleTrail(e.touches[0].clientX, e.touches[0].clientY);
  }, { passive: true });

  /* ================= 3. GATE OPENING & SKIP ================= */
  const gateOverlay = document.getElementById('gateOverlay');
  const waxSealBtn = document.getElementById('waxSealBtn');
  const skipBtn = document.getElementById('skipBtn');

  function openRoyalGate() {
    if (!gateOverlay || gateOverlay.classList.contains('opening')) return;
    startWeddingMusic();
    spawnFallingPetals(18, true);
    gateOverlay.classList.add('opening');
    setTimeout(() => gateOverlay.classList.add('opened'), 1550);
  }
  waxSealBtn?.addEventListener('click', openRoyalGate);
  gateOverlay?.addEventListener('click', openRoyalGate);
  skipBtn?.addEventListener('click', () => {
    document.getElementById('formalInvite')?.scrollIntoView({ behavior: 'smooth' });
  });

  /* ================= 3B. HASHTAG COPY & BLESSINGS ================= */
  document.getElementById('hashtagCopyBtn')?.addEventListener('click', () => {
    navigator.clipboard?.writeText('#ShubhKiTripti').catch(() => {});
    showRoyalToast('Hashtag Copied: #ShubhKiTripti ✨');
  });

  let blessingCount = Number(localStorage.getItem('st_blessing_count_v1') || 0);
  const blessingCountLabel = document.getElementById('blessingCountLabel');
  if (blessingCountLabel) blessingCountLabel.textContent = `${blessingCount.toLocaleString('en-IN')} Blessings Showered`;
  document.getElementById('showerBlessingsBtn')?.addEventListener('click', () => {
    blessingCount++;
    localStorage.setItem('st_blessing_count_v1', String(blessingCount));
    if (blessingCountLabel) blessingCountLabel.textContent = `${blessingCount.toLocaleString('en-IN')} Blessings Showered`;
    spawnFallingPetals(20, true);
    showRoyalToast('🌸 Blessings Showered on Shubh & Tripti!');
  });

  /* ================= 4. HEART SCRATCH CARD ================= */
  const scratchBox = document.getElementById('scratchBox');
  const canvas = document.getElementById('scratchCanvas');
  const ctx = canvas?.getContext('2d');
  const scratchPrompt = document.getElementById('scratchPrompt');
  let isDrawing = false;
  let revealed = false;

  function triggerScratchConfetti() {
    if (!scratchBox) return;
    const colors = ['#f4acb7', '#e5c37b', '#ffccd5', '#d4a13b', '#9e1c2b'];
    for (let i = 0; i < 24; i++) {
      const piece = document.createElement('span');
      piece.className = 'confetti-piece';
      const angle = (Math.PI * 2 * i) / 24 + (Math.random() * 0.25);
      const dist = 85 + Math.random() * 90;
      piece.style.setProperty('--tx', `${Math.cos(angle) * dist}px`);
      piece.style.setProperty('--ty', `${Math.sin(angle) * dist - 15}px`);
      piece.style.setProperty('--rot', `${Math.random() * 360 - 180}deg`);
      piece.style.background = colors[i % colors.length];
      scratchBox.appendChild(piece);
      setTimeout(() => piece.remove(), 1550);
    }
  }

  function drawGoldHeartFoil() {
    if (!ctx || !canvas) return;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(130, 222);
    ctx.bezierCurveTo(130, 222, 18, 148, 18, 76);
    ctx.bezierCurveTo(18, 38, 48, 14, 82, 14);
    ctx.bezierCurveTo(106, 14, 122, 28, 130, 42);
    ctx.bezierCurveTo(138, 28, 154, 14, 178, 14);
    ctx.bezierCurveTo(212, 14, 242, 38, 242, 76);
    ctx.bezierCurveTo(242, 148, 130, 222, 130, 222);
    ctx.closePath();

    const grad = ctx.createLinearGradient(20, 15, 240, 220);
    grad.addColorStop(0, '#f3d57a');
    grad.addColorStop(0.45, '#d4a13b');
    grad.addColorStop(1, '#b68122');
    ctx.fillStyle = grad;
    ctx.fill();
    ctx.restore();
  }
  drawGoldHeartFoil();

  function getPointerPos(e) {
    const rect = canvas.getBoundingClientRect();
    const clientX = e.touches ? e.touches[0].clientX : e.clientX;
    const clientY = e.touches ? e.touches[0].clientY : e.clientY;
    return {
      x: (clientX - rect.left) * (canvas.width / rect.width),
      y: (clientY - rect.top) * (canvas.height / rect.height)
    };
  }

  function scratchAt(pos) {
    if (revealed || !ctx || !canvas) return;
    ctx.globalCompositeOperation = 'destination-out';
    ctx.beginPath();
    ctx.arc(pos.x, pos.y, 24, 0, Math.PI * 2);
    ctx.fill();
    const pixels = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
    let transparentCount = 0;
    for (let i = 3; i < pixels.length; i += 32) {
      if (pixels[i] === 0) transparentCount++;
    }
    if (transparentCount / (pixels.length / 32) > 0.62) {
      revealed = true;
      canvas.style.opacity = '0';
      if (scratchPrompt) scratchPrompt.innerHTML = 'SAVE THE DATE &bull; 09 FEB 2027 ✨';
      triggerScratchConfetti();
      setTimeout(() => { canvas.style.pointerEvents = 'none'; }, 600);
    }
  }

  canvas?.addEventListener('mousedown', (e) => { isDrawing = true; scratchAt(getPointerPos(e)); });
  canvas?.addEventListener('mousemove', (e) => { if (isDrawing) scratchAt(getPointerPos(e)); });
  window.addEventListener('mouseup', () => { isDrawing = false; });
  canvas?.addEventListener('touchstart', (e) => { isDrawing = true; scratchAt(getPointerPos(e)); }, { passive: true });
  canvas?.addEventListener('touchmove', (e) => { if (isDrawing) scratchAt(getPointerPos(e)); }, { passive: true });
  window.addEventListener('touchend', () => { isDrawing = false; });

  /* ================= 5. COUNTDOWN (09 FEB 2027) ================= */
  const weddingTarget = new Date('2027-02-09T17:00:00+05:30').getTime();
  function updateCountdown() {
    const diff = Math.max(0, weddingTarget - Date.now());
    const set = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
    set('cdDays', String(Math.floor(diff / 86400000)).padStart(2, '0'));
    set('cdHours', String(Math.floor((diff / 3600000) % 24)).padStart(2, '0'));
    set('cdMins', String(Math.floor((diff / 60000) % 60)).padStart(2, '0'));
    set('cdSecs', String(Math.floor((diff / 1000) % 60)).padStart(2, '0'));
  }
  updateCountdown();
  setInterval(updateCountdown, 1000);

  /* ================= 6. CAROUSEL + LIGHTBOX ================= */
  const carouselWrapper = document.getElementById('carouselWrapper');
  const slides = document.querySelectorAll('#carouselTrack .photo-slide');
  const dots = document.querySelectorAll('#carouselDots .dot');

  function setActiveSlideState(idx) {
    slides.forEach((s, i) => s.classList.toggle('active', i === idx));
    dots.forEach((d, i) => d.classList.toggle('active', i === idx));
  }

  function focusSlide(idx, smooth = true) {
    if (!carouselWrapper || !slides[idx]) return;
    setActiveSlideState(idx);
    const targetSlide = slides[idx];
    const scrollPos = targetSlide.offsetLeft - (carouselWrapper.clientWidth - targetSlide.offsetWidth) / 2;
    carouselWrapper.scrollTo({ left: Math.max(0, scrollPos), behavior: smooth ? 'smooth' : 'auto' });
  }

  window.addEventListener('load', () => focusSlide(2, false));
  dots.forEach((dot) => dot.addEventListener('click', () => focusSlide(Number(dot.dataset.slide), true)));

  let scrollSyncTimer;
  carouselWrapper?.addEventListener('scroll', () => {
    clearTimeout(scrollSyncTimer);
    scrollSyncTimer = setTimeout(() => {
      const center = carouselWrapper.scrollLeft + carouselWrapper.clientWidth / 2;
      let closest = 0;
      let bestDist = Infinity;
      slides.forEach((s, i) => {
        const sCenter = s.offsetLeft + s.offsetWidth / 2;
        const d = Math.abs(center - sCenter);
        if (d < bestDist) { bestDist = d; closest = i; }
      });
      setActiveSlideState(closest);
    }, 80);
  }, { passive: true });

  const photoLightbox = document.getElementById('photoLightbox');
  const lightboxImg = document.getElementById('lightboxImg');
  const lightboxCaption = document.getElementById('lightboxCaption');
  slides.forEach((slide) => {
    slide.addEventListener('click', () => {
      const img = slide.querySelector('img');
      if (!img || !lightboxImg || !lightboxCaption || !photoLightbox) return;
      lightboxImg.src = img.src;
      lightboxCaption.textContent = img.alt;
      photoLightbox.classList.add('open');
    });
  });
  document.getElementById('closeLightboxBtn')?.addEventListener('click', () => photoLightbox?.classList.remove('open'));
  photoLightbox?.addEventListener('click', (e) => { if (e.target === photoLightbox) photoLightbox.classList.remove('open'); });

  /* ================= 6B. HEART-SYNC COUNTER ================= */
  let heartCount = Number(localStorage.getItem('st_heart_count_v1') || 0);
  const heartSyncCount = document.getElementById('heartSyncCount');
  if (heartSyncCount) heartSyncCount.textContent = `${heartCount.toLocaleString('en-IN')} Hearts Sent to Shubh & Tripti`;
  document.getElementById('heartSyncBtn')?.addEventListener('click', () => {
    heartCount++;
    localStorage.setItem('st_heart_count_v1', String(heartCount));
    if (heartSyncCount) heartSyncCount.textContent = `${heartCount.toLocaleString('en-IN')} Hearts Sent to Shubh & Tripti`;
  });

  /* ================= 6C. LIFAFA & WALL ================= */
  const shagunEnvelope = document.getElementById('shagunEnvelope');
  const envelopePrompt = document.getElementById('envelopePrompt');
  shagunEnvelope?.addEventListener('click', () => {
    shagunEnvelope.classList.toggle('open');
    if (envelopePrompt) {
      envelopePrompt.textContent = shagunEnvelope.classList.contains('open')
        ? 'WITH WARMEST BLESSINGS 💛'
        : 'TAP TO OPEN SHAGUN LIFAFA ✨';
    }
  });

  const blessingsWallList = document.getElementById('blessingsWallList');
  document.getElementById('wallWishForm')?.addEventListener('submit', (e) => {
    e.preventDefault();
    const author = document.getElementById('wallAuthor')?.value.trim();
    const message = document.getElementById('wallMessage')?.value.trim();
    if (!author || !message || !blessingsWallList) return;
    const note = document.createElement('div');
    note.className = 'wish-note';
    note.innerHTML = `<p>“${message}”</p><span>— ${author}</span>`;
    blessingsWallList.prepend(note);
    e.target.reset();
    showRoyalToast('Your Blessing is Pinned on the Wall! 💛');
  });

  /* ================= 7. RSVP + VCARD ================= */
  let guestSide = "Groom's Side (Shubh)";
  let attendance = 'Joyfully Yes';
  let guests = 1;

  document.querySelectorAll('.side-opt').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.side-opt').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      guestSide = btn.dataset.side || guestSide;
    });
  });

  document.querySelectorAll('.toggle-opt').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.toggle-opt').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      attendance = btn.dataset.val || attendance;
    });
  });

  document.getElementById('decGuest')?.addEventListener('click', () => {
    if (guests > 1) { guests--; const el = document.getElementById('guestCount'); if (el) el.textContent = String(guests); }
  });
  document.getElementById('incGuest')?.addEventListener('click', () => {
    if (guests < 15) { guests++; const el = document.getElementById('guestCount'); if (el) el.textContent = String(guests); }
  });

  document.getElementById('rsvpForm')?.addEventListener('submit', (e) => {
    e.preventDefault();
    const name = document.getElementById('guestName')?.value.trim();
    const phone = document.getElementById('guestPhone')?.value.trim();
    const msg = document.getElementById('guestMsg')?.value.trim();
    const note = document.getElementById('aurum-rsvp-note')?.value.trim();
    if (!name || !phone) return;

    const badge = document.getElementById('vipConfirmedBadge');
    const title = document.getElementById('vipGuestTitle');
    if (badge && title) {
      title.textContent = `${name} (${guestSide}) • ${guests} Guest(s) • ${attendance}`;
      badge.classList.remove('hidden');
    }

    const lines = [
      '*Royal Wedding RSVP — Shubh & Tripti*',
      '09 Feb 2027 • The Aurum, Ghaziabad',
      `*Name:* ${name}`,
      `*Phone:* ${phone}`,
      `*Side:* ${guestSide}`,
      `*Response:* ${attendance}`,
      `*Guests:* ${guests}`,
      note ? `*Dietary/Slot:* ${note}` : '',
      `*Wishes:* ${msg || 'Heartiest Congratulations!'}`
    ].filter(Boolean);
    const waBase = RSVP_WHATSAPP_NUMBER ? `https://wa.me/919910888417/919910888417/919910888417/919910888417/919910888417/919910888417/919910888417/919910888417/919910888417/919910888417/919910888417/${RSVP_WHATSAPP_NUMBER}` : 'https://wa.me/919910888417/919910888417/919910888417/919910888417/919910888417/919910888417/919910888417/919910888417/919910888417/919910888417/919910888417/';
    window.open(`${waBase}?text=${encodeURIComponent(lines.join('\n'))}`, '_blank', 'noopener,noreferrer');
    showRoyalToast('WhatsApp RSVP Ready ✨');
  });

  document.getElementById('saveVcardBtn')?.addEventListener('click', () => {
    const vcard = [
      'BEGIN:VCARD',
      'VERSION:3.0',
      'FN:Shubh & Tripti Royal Wedding',
      'ORG:Sachdeva Family - Ghaziabad',
      'ADR;TYPE=WORK:;;The Aurum, Raj Nagar Extension;Ghaziabad;Uttar Pradesh;;India',
      'END:VCARD'
    ].join('\r\n');
    const blob = new Blob([vcard], { type: 'text/vcard;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'Shubh-Tripti-Wedding-Ghaziabad.vcf';
    a.click();
    URL.revokeObjectURL(url);
    showRoyalToast('Wedding Contact Saved (.vcf) 📇');
  });

  /* ================= 8. REVEAL OBSERVER ================= */
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) entry.target.classList.add('visible');
    });
  }, { threshold: 0.12 });
  document.querySelectorAll('.reveal-up').forEach((el) => observer.observe(el));
});

/* AURUM_SUITE_JS_START */
(() => {
  const suite = document.getElementById('aurum-luxury-suite');
  if (!suite || suite.dataset.aurumBound === '1') return;
  suite.dataset.aurumBound = '1';

  const CONTACT_PHONE = '+91 99108 88417';
  const CONTACT_WA = '919910888417';

  const shell = document.querySelector('.app-shell');
  if (shell && suite.parentElement !== shell) {
    shell.appendChild(suite);
  }

  const toast = (msg) => {
    const el = document.getElementById('royalToast');
    if (el) {
      el.textContent = msg;
      el.classList.add('show');
      clearTimeout(window.__aurumToastTimer);
      window.__aurumToastTimer = setTimeout(() => el.classList.remove('show'), 2400);
    }
  };

  const burstConfetti = () => {
    const colors = ['#fae3a8', '#e6c172', '#f4acb7', '#9e1c2b', '#fff6e5'];
    for (let i = 0; i < 24; i++) {
      const piece = document.createElement('span');
      piece.className = 'aurum-confetti';
      piece.style.left = `${Math.random() * 100}%`;
      piece.style.background = colors[i % colors.length];
      piece.style.animationDelay = `${Math.random() * 0.25}s`;
      document.body.appendChild(piece);
      setTimeout(() => piece.remove(), 2100);
    }
  };

  const triggerDownload = (blob, filename) => {
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };

  const params = new URLSearchParams(window.location.search);
  const guest = (params.get('guest') || '').trim().slice(0, 80);
  const greetingEl = document.getElementById('aurum-guest-greeting');
  const storyCueEl = document.getElementById('aurum-story-cue');
  if (guest) {
    if (greetingEl) greetingEl.textContent = `✦ Royal Welcome, ${guest}`;
    if (storyCueEl) storyCueEl.textContent = `Story Cue for ${guest}: Reserved table & blessings at The Aurum.`;
  }

  const target = new Date('2027-02-09T17:00:00+05:30').getTime();
  const cdEl = document.getElementById('aurum-countdown');
  const tick = () => {
    if (!cdEl) return;
    const diff = Math.max(0, target - Date.now());
    const d = Math.floor(diff / 86400000);
    const h = Math.floor((diff % 86400000) / 3600000);
    const m = Math.floor((diff % 3600000) / 60000);
    const s = Math.floor((diff % 60000) / 1000);
    cdEl.textContent = diff === 0 ? 'Keepsake Memory Mode • #ShubhKiTripti' : `${d}d : ${h}h : ${m}m : ${s}s to The Aurum`;
  };
  tick();
  if (!window.__aurumCountdownTimer) {
    window.__aurumCountdownTimer = setInterval(tick, 1000);
  }

  const audio = document.getElementById('aurum-audio') || document.querySelector('audio');
  const audioBtn = document.getElementById('aurum-audio-btn');
  const syncAudioBtn = () => {
    if (!audio || !audioBtn) return;
    audioBtn.textContent = audio.paused ? 'Song: Off' : 'Song: On';
  };
  audio?.addEventListener('play', syncAudioBtn);
  audio?.addEventListener('pause', syncAudioBtn);
  audio?.addEventListener('error', () => {
    toast('song.mp3 load nahi ho rahi — file check karo');
  });
  syncAudioBtn();

  const playSong = async () => {
    if (!audio) return;
    try { await audio.play(); } catch (_) {}
    syncAudioBtn();
  };

  const toggleSong = async () => {
    if (!audio) return;
    if (audio.paused) await playSong();
    else { audio.pause(); syncAudioBtn(); }
  };

  audioBtn?.addEventListener('click', toggleSong);
  const unlockOnce = () => {
    if (audio && audio.paused) playSong();
  };
  document.addEventListener('pointerdown', unlockOnce, { once: true, passive: true });
  document.getElementById('gateOverlay')?.addEventListener('click', unlockOnce, { once: true });
  document.getElementById('waxSealBtn')?.addEventListener('click', playSong, { once: true });
  document.getElementById('musicToggle')?.addEventListener('click', toggleSong);

  const seal = document.getElementById('aurum-wax-seal');
  seal?.addEventListener('click', async () => {
    seal.classList.toggle('broken');
    burstConfetti();
    await toggleSong();
    const state = audio && !audio.paused ? 'Song: On' : 'Song: Off';
    toast(`Wax Seal Toggled • ${state} • #ShubhKiTripti`);
  });

  const chapters = [
    { file: '1.jpeg', tag: '01 • Family Blessing', cat: 'family' },
    { file: '2.jpeg', tag: '02 • Kavi Nagar', cat: 'family' },
    { file: '3.jpeg', tag: '03 • Elders Grace', cat: 'family' },
    { file: '4.jpeg', tag: '04 • Warmth', cat: 'family' },
    { file: '5.jpeg', tag: '05 • Together', cat: 'family' },
    { file: '6.jpeg', tag: '06 • Haldi Glow', cat: 'rituals' },
    { file: '7.jpeg', tag: '07 • Mehendi Hues', cat: 'rituals' },
    { file: '8.jpeg', tag: '08 • Ghadoli', cat: 'rituals' },
    { file: '9.jpeg', tag: '09 • Dholki Night', cat: 'rituals' },
    { file: '10.jpeg', tag: '10 • Marigold Vibe', cat: 'rituals' },
    { file: '11.jpeg', tag: '11 • Baraat Prep', cat: 'shaadi' },
    { file: '12.jpeg', tag: '12 • Royal Vows', cat: 'shaadi' },
    { file: '13.jpeg', tag: '13 • Varmala', cat: 'shaadi' },
    { file: '14.jpeg', tag: '14 • Pheras', cat: 'shaadi' },
    { file: '15.jpeg', tag: '15 • Forever', cat: 'shaadi' },
    { file: '16.jpeg', tag: '16 • The Aurum', cat: 'shaadi' }
  ];
  const chapBox = document.getElementById('aurum-chapters');
  const renderChapters = (filter = 'all') => {
    if (!chapBox) return;
    const list = filter === 'all' ? chapters : chapters.filter((c) => c.cat === filter);
    chapBox.innerHTML = list
      .map(
        (c) =>
          `<figure class="aurum-chapter"><img src="${c.file}" alt="${c.tag}" loading="lazy" decoding="async" /><figcaption>${c.tag}</figcaption></figure>`
      )
      .join('');
  };
  renderChapters();

  document.querySelectorAll('.aurum-filter').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.aurum-filter').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      renderChapters(btn.dataset.filter || 'all');
    });
  });

  document.getElementById('aurum-hashtag-btn')?.addEventListener('click', async (e) => {
    try { await navigator.clipboard.writeText('#ShubhKiTripti'); } catch (_) {}
    burstConfetti();
    e.currentTarget.textContent = 'Copied #ShubhKiTripti ✨';
    toast('Hashtag Copied: #ShubhKiTripti');
  });

  document.getElementById('aurum-landmark-btn')?.addEventListener('click', async () => {
    const pin = `The Aurum, Raj Nagar Extension, Ghaziabad (Near NH-58) • RSVP: ${CONTACT_PHONE}`;
    try { await navigator.clipboard.writeText(pin); } catch (_) {}
    toast('Venue & Landmark Copied 📍');
  });

  document.getElementById('aurum-rsvp-copy-btn')?.addEventListener('click', async () => {
    const note = document.getElementById('aurum-rsvp-note')?.value.trim() || 'Joyfully Attending';
    const summary = `Shubh & Tripti RSVP • ${note} • Desk: ${CONTACT_PHONE} • #ShubhKiTripti`;
    try { await navigator.clipboard.writeText(summary); } catch (_) {}
    toast('RSVP Note Copied ✨');
  });

  document.getElementById('aurum-story-btn')?.addEventListener('click', () => {
    const c = document.createElement('canvas');
    c.width = 1080; c.height = 1920;
    const ctx = c.getContext('2d');
    if (!ctx) return;
    ctx.fillStyle = '#fdf9fa'; ctx.fillRect(0, 0, c.width, c.height);
    ctx.strokeStyle = '#b88936'; ctx.lineWidth = 12; ctx.strokeRect(54, 54, c.width - 108, c.height - 108);
    ctx.fillStyle = '#6e1423'; ctx.textAlign = 'center'; ctx.font = 'bold 78px Georgia';
    ctx.fillText('SHUBH & TRIPTI', 540, 820);
    ctx.font = '40px Georgia'; ctx.fillText('9 FEBRUARY 2027 • THE AURUM', 540, 930);
    ctx.fillText(`RSVP: ${CONTACT_PHONE}`, 540, 1020);
    ctx.fillText('#ShubhKiTripti', 540, 1100);
    c.toBlob((blob) => {
      if (blob) triggerDownload(blob, 'Shubh-Tripti-Story.png');
    }, 'image/png');
    toast('9:16 Story Card Downloaded ✨');
  });

  document.getElementById('aurum-keepsake-btn')?.addEventListener('click', () => {
    const blob = new Blob(
      [`Shubh & Tripti — 9 Feb 2027 • The Aurum, Ghaziabad • RSVP: ${CONTACT_PHONE} • #ShubhKiTripti`],
      { type: 'text/plain;charset=utf-8' }
    );
    triggerDownload(blob, 'Shubh-Tripti-Keepsake.txt');
    toast('Keepsake Saved 💌');
  });

  document.getElementById('aurum-print-btn')?.addEventListener('click', () => {
    document.body.classList.toggle('aurum-clean');
    window.print();
  });

  document.getElementById('aurum-ics-btn')?.addEventListener('click', () => {
    const ics = [
      'BEGIN:VCALENDAR',
      'VERSION:2.0',
      'BEGIN:VEVENT',
      'SUMMARY:Shubh & Tripti Wedding',
      'DTSTART:20270209T113000Z',
      `LOCATION:The Aurum, Ghaziabad (RSVP: ${CONTACT_PHONE})`,
      'END:VEVENT',
      'END:VCALENDAR'
    ].join('\\r\\n');
    triggerDownload(new Blob([ics], { type: 'text/calendar;charset=utf-8' }), 'Shubh-Tripti-Wedding.ics');
    toast('Calendar Invite (.ics) Ready 📅');
  });

  document.getElementById('saveVcardBtn')?.addEventListener('click', () => {
    const vcard = [
      'BEGIN:VCARD',
      'VERSION:3.0',
      'FN:Shubh & Tripti Royal Wedding',
      'ORG:Sachdeva Family - Ghaziabad',
      `TEL;TYPE=CELL:+${CONTACT_WA}`,
      'ADR;TYPE=WORK:;;The Aurum, Raj Nagar Extension;Ghaziabad;Uttar Pradesh;;India',
      'END:VCARD'
    ].join('\\r\\n');
    triggerDownload(new Blob([vcard], { type: 'text/vcard;charset=utf-8' }), 'Shubh-Tripti-Wedding-Ghaziabad.vcf');
    toast('Wedding Contact Saved (.vcf) 📇');
  }, { once: false });

  document.querySelectorAll('.aurum-chip').forEach((chip) => {
    chip.addEventListener('click', () => {
      chip.classList.toggle('active');
      const note = document.getElementById('aurum-rsvp-note');
      if (note) note.value = `${chip.dataset.react || ''} ${note.value}`.trim();
    });
  });
})();
/* AURUM_SUITE_JS_END */