document.addEventListener('DOMContentLoaded', () => {
  /* ================= RSVP WHATSAPP CONFIG ================= */
  const RSVP_WHATSAPP_NUMBER = "919910888417"; // Apna WhatsApp number digits mein daalein (e.g. 9198XXXXXXXX)
  const SHARE_INVITE_URL = window.location.href.startsWith('http')
    ? window.location.href
    : 'https://shubh-weds-tripti-ecru.vercel.app/';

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

  /* ================= 0C. ?event= SINGLE-EVENT LINKS (STRICT LOCK) ================= */
  /* AURUM_EVENT_FILTER_START */
  const EVENT_CONFIGS = {
    sunderkand: { title: 'Sunderkand Paath • 02 Feb 2027', dates: ['2027-02-02'] },
    sagan: { title: 'Sagan Ceremony • 05 Feb 2027', dates: ['2027-02-05'] },
    bhaat: { title: 'Bhaat Ceremony • 07 Feb 2027', dates: ['2027-02-07'], hideLine: 'MEHENDI CEREMONY' },
    mehendi: { title: 'Mehendi Ceremony • 07 Feb 2027', dates: ['2027-02-07'], hideLine: 'BHAAT CEREMONY' },
    haldi: { title: 'Haldi, Ghadoli & Dholki • 08 Feb 2027', dates: ['2027-02-08'] },
    wedding: { title: 'Wedding & Reception • 09 Feb 2027', dates: ['2027-02-09'] },
    'sagan-wedding': { title: 'Sagan & Wedding • 05 & 09 Feb 2027', dates: ['2027-02-05', '2027-02-09'] },
    'mehendi-haldi': { title: 'Mehendi & Haldi • 07 & 08 Feb 2027', dates: ['2027-02-07', '2027-02-08'] },
  };
  const rawEvent = (new URLSearchParams(window.location.search).get('event') || '')
    .trim()
    .toLowerCase()
    .replace(/_/g, '-');
  const activeEventConfig = EVENT_CONFIGS[rawEvent] || null;

  function applyEventFilter(config) {
    const allCards = Array.from(document.querySelectorAll('.event-card[data-event-date]'));
    const cityJourney = document.querySelector('.city-journey');
    const banner = document.getElementById('eventFilterBanner');
    const label = document.getElementById('eventFilterLabel');
    const showAllBtn = document.getElementById('showAllEventsBtn');

    if (showAllBtn) showAllBtn.style.display = 'none';

    allCards.forEach((card) => {
      card.querySelectorAll('.wedding-sub-timings > div, .event-details-box > p').forEach((line) => {
        line.style.display = '';
      });
    });

    if (!config) {
      allCards.forEach((c) => {
        c.style.display = '';
        c.style.border = '';
        c.style.boxShadow = '';
      });
      if (cityJourney) cityJourney.style.display = '';
      if (banner) banner.style.display = 'none';
      return;
    }

    allCards.forEach((card) => {
      const matched = config.dates.includes(card.dataset.eventDate);
      card.style.display = matched ? '' : 'none';
      card.style.border = matched ? '2px solid #d97706' : '';
      card.style.boxShadow = matched ? '0 12px 30px rgba(217, 119, 6, 0.22)' : '';
      if (matched && config.hideLine) {
        card.querySelectorAll('.wedding-sub-timings > div, .event-details-box > p').forEach((line) => {
          if ((line.textContent || '').toUpperCase().includes(config.hideLine)) {
            line.style.display = 'none';
          }
        });
      }
    });

    if (cityJourney) {
      cityJourney.style.display = config.dates.includes('2027-02-09') ? '' : 'none';
    }

    if (banner && label) {
      label.textContent = `INVITED FOR: ${config.title.toUpperCase()}`;
      banner.style.display = 'block';
    }
  }

  if (activeEventConfig) {
    applyEventFilter(activeEventConfig);
  }
  /* AURUM_EVENT_FILTER_END */

  /* ================= 1. AUDIO CHIME + SONG TOGGLE ================= */
  const musicToggle = document.getElementById('musicToggle');
  const vinylDisc = document.getElementById('vinylDisc');
  const aurumAudio = document.getElementById('aurum-audio') || document.querySelector('audio');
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
    isPlaying = true;
    vinylDisc?.classList.add('spinning');
    musicToggle?.classList.add('playing-glow');
    if (aurumAudio) {
      aurumAudio.loop = true;
      aurumAudio.muted = false;
      aurumAudio.volume = 1;
      const p = aurumAudio.play();
      if (p && typeof p.catch === 'function') {
        p.catch(() => {
          playRoyalTempleChime();
          clearInterval(chimeTimer);
          chimeTimer = setInterval(playRoyalTempleChime, 2600);
        });
      }
    } else {
      playRoyalTempleChime();
      clearInterval(chimeTimer);
      chimeTimer = setInterval(playRoyalTempleChime, 2600);
    }
  }

  function stopWeddingMusic() {
    isPlaying = false;
    clearInterval(chimeTimer);
    if (aurumAudio && !aurumAudio.paused) aurumAudio.pause();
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
  const petalColors = ['#d81b60', '#f4acb7', '#fbbf24', '#0f6b4a'];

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

  if (gateOverlay && !gateOverlay.classList.contains('opened') && !gateOverlay.classList.contains('gate-hidden')) {
    document.body.classList.add('gate-locked');
  }

  function openRoyalGate() {
    if (!gateOverlay || gateOverlay.classList.contains('opening')) return;
    startWeddingMusic();
    setTimeout(() => {
      if (aurumAudio && aurumAudio.paused) {
        aurumAudio.loop = true;
        aurumAudio.play().catch(() => {});
      }
    }, 250);
    spawnFallingPetals(18, true);
    gateOverlay.classList.add('opening');

    window.scrollTo({ top: 0, behavior: 'auto' });
    document.body.classList.remove('gate-locked');

    setTimeout(() => {
      gateOverlay.classList.add('opened');
    }, 980);
  }
  waxSealBtn?.addEventListener('click', openRoyalGate);
  gateOverlay?.addEventListener('click', openRoyalGate);
  skipBtn?.addEventListener('click', () => {
    gateOverlay?.classList.add('gate-hidden');
    document.body.classList.remove('gate-locked');
    document.getElementById('formalInvite')?.scrollIntoView({ behavior: 'smooth' });
  });

  /* ================= 3B. HASHTAG COPY & BLESSINGS ================= */
  document.getElementById('hashtagCopyBtn')?.addEventListener('click', () => {
    navigator.clipboard?.writeText('#triptikeshubhdin').catch(() => {});
    showRoyalToast('Hashtag Copied: #triptikeshubhdin ✨');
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
    const colors = ['#d81b60', '#fbbf24', '#0f6b4a', '#7a0c24', '#ffccd5'];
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
    grad.addColorStop(0, '#fbbf24');
    grad.addColorStop(0.5, '#d97706');
    grad.addColorStop(1, '#d81b60');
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

  /* ================= 6. CAROUSEL + LIGHTBOX (INCLUDING CARICATURE) ================= */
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

  window.addEventListener('load', () => {
    const initialIdx = slides.length > 2 ? 2 : 0;
    focusSlide(initialIdx, false);
  });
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

  function openLightbox(src, caption) {
    if (!photoLightbox || !lightboxImg || !lightboxCaption) return;
    lightboxImg.style.opacity = '1';
    lightboxImg.src = src;
    lightboxCaption.textContent = caption || '';
    photoLightbox.classList.add('open');
  }

  slides.forEach((slide) => {
    slide.addEventListener('click', () => {
      const img = slide.querySelector('img');
      if (img) openLightbox(img.src, img.alt);
    });
  });
  document.querySelector('.caricature-frame')?.addEventListener('click', () => {
    const img = document.querySelector('.caricature-frame img');
    if (img) openLightbox(img.src, img.alt);
  });
  document.getElementById('closeLightboxBtn')?.addEventListener('click', () => photoLightbox?.classList.remove('open'));
  photoLightbox?.addEventListener('click', (e) => { if (e.target === photoLightbox) photoLightbox.classList.remove('open'); });

  /* ================= 6B. HEART-SYNC COUNTER & WHATSAPP SHARE ================= */
  let heartCount = Number(localStorage.getItem('st_heart_count_v1') || 0);
  const heartSyncCount = document.getElementById('heartSyncCount');
  function renderHeartCount() {
    if (heartSyncCount) {
      heartSyncCount.textContent = `${heartCount.toLocaleString('en-IN')} Hearts Sent to Shubh & Tripti`;
    }
  }
  renderHeartCount();

  document.getElementById('heartSyncBtn')?.addEventListener('click', () => {
    heartCount++;
    localStorage.setItem('st_heart_count_v1', String(heartCount));
    renderHeartCount();
    spawnFallingPetals(8, true);
    showRoyalToast(`♥ Love Sent (${heartCount})`);
  });

  document.getElementById('whatsappShareBtn')?.addEventListener('click', () => {
    const eventLine = activeEventConfig ? activeEventConfig.title : '09 February 2027 • The Aurum, Ghaziabad';
    const shareText = [
      '✨ *Shubh Weds Tripti* ✨',
      eventLine,
      `♥ Hearts Sent: ${heartCount}`,
      '#triptikeshubhdin',
      SHARE_INVITE_URL
    ].join('\n');
    const cleanNum = RSVP_WHATSAPP_NUMBER.replace(/\D/g, '');
    const waUrl = cleanNum
      ? `https://wa.me/${cleanNum}?text=${encodeURIComponent(shareText)}`
      : `https://wa.me/?text=${encodeURIComponent(shareText)}`;
    window.open(waUrl, '_blank', 'noopener,noreferrer');
    showRoyalToast('Opening WhatsApp Share 💬');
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
    if (!name || !phone) return;

    const badge = document.getElementById('vipConfirmedBadge');
    const title = document.getElementById('vipGuestTitle');
    if (badge && title) {
      title.textContent = `${name} (${guestSide}) • ${guests} Guest(s) • ${attendance}`;
      badge.classList.remove('hidden');
    }

    const lines = [
      '*Royal Wedding RSVP — Shubh & Tripti*',
      activeEventConfig ? activeEventConfig.title : '09 Feb 2027 • The Aurum, Ghaziabad',
      `*Name:* ${name}`,
      `*Phone:* ${phone}`,
      `*Side:* ${guestSide}`,
      `*Response:* ${attendance}`,
      `*Guests:* ${guests}`,
      `*Wishes:* ${msg || 'Heartiest Congratulations!'}`
    ];
    const cleanNum = RSVP_WHATSAPP_NUMBER.replace(/\D/g, '');
    const waBase = cleanNum ? `https://wa.me/${cleanNum}` : 'https://wa.me/';
    window.open(`${waBase}?text=${encodeURIComponent(lines.join('\n'))}`, '_blank', 'noopener,noreferrer');
    showRoyalToast('WhatsApp RSVP Ready ✨');
  });

  document.getElementById('saveVcardBtn')?.addEventListener('click', () => {
    const cleanNum = RSVP_WHATSAPP_NUMBER.replace(/\D/g, '');
    const vcard = [
      'BEGIN:VCARD',
      'VERSION:3.0',
      'FN:Shubh & Tripti Royal Wedding',
      'ORG:Sachdeva Family - Ghaziabad',
      `TEL;TYPE=CELL:+${cleanNum}`,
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

  /* ================= 9. SINGLE-SLIDE CAROUSEL SAFEGUARD ================= */
  const track = document.getElementById('carouselTrack');
  const dotsWrap = document.getElementById('carouselDots');
  if (track) {
    const trackSlides = track.querySelectorAll('.photo-slide');
    if (trackSlides.length <= 1) {
      track.style.transform = 'translateX(0px)';
      if (dotsWrap) dotsWrap.style.display = 'none';
    }
  }

  /* ================= 10. ROYAL ASHIRWAD WALL (LIVE SHEET + LOCAL) ================= */
  (function initRoyalAshirwadWall() {
    const SHEET1_WEB_APP_URL = "https://script.google.com/macros/s/AKfycbyaT1HcszfFzXjSMAsrvtgzkojydWVlt-s6l965M4sHcR3c_igPZLA8Tr_OGCbXPWN5/exec";
    const LOCAL_STORAGE_KEY = "aurum_ashirwad_wishes_v2";
    const DEFAULT_BLESSINGS = [
      {
        name: "Smt. Satya Rani Sachdeva",
        relation: "Grandmother",
        message: "May Lord Ganesha bless Shubh & Tripti with eternal love, harmony, and royal happiness."
      },
      {
        name: "Kavita & Ajay Sachdeva",
        relation: "Groom's Parents",
        message: "Heartiest blessings on your new chapter together—may every day shine as bright as today."
      }
    ];

    const form = document.getElementById("ashirwadForm");
    const listEl = document.getElementById("ashirwadList");
    const statusEl = document.getElementById("ashirwadStatus");
    const countBadge = document.getElementById("ashirwadCountBadge");
    const submitBtn = document.getElementById("wishSubmitBtn");

    if (!form || !listEl) return;

    function escapeHtml(str) {
      return String(str || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function readLocalWishes() {
      try {
        const raw = localStorage.getItem(LOCAL_STORAGE_KEY);
        const parsed = JSON.parse(raw || "[]");
        return Array.isArray(parsed) ? parsed : [];
      } catch (_) {
        return [];
      }
    }

    function saveLocalWish(wish) {
      const current = readLocalWishes();
      current.unshift(wish);
      localStorage.setItem(LOCAL_STORAGE_KEY, JSON.stringify(current.slice(0, 100)));
    }

    function mergeWishes(remoteWishes) {
      const localWishes = readLocalWishes();
      const combined = [...(Array.isArray(remoteWishes) ? remoteWishes : []), ...localWishes, ...DEFAULT_BLESSINGS];
      const seen = new Set();
      return combined.filter((item) => {
        if (!item || !item.name || !item.message) return false;
        const key = `${String(item.name).trim().toLowerCase()}|${String(item.message).trim().toLowerCase()}`;
        if (seen.has(key)) return false;
        seen.add(key);
        return true;
      });
    }

    function setStatus(msg) {
      if (!statusEl) return;
      statusEl.textContent = msg || "";
      statusEl.style.display = msg ? "block" : "none";
    }

    function renderWishes(wishes) {
      const finalList = Array.isArray(wishes) ? wishes : [];
      if (countBadge) {
        countBadge.textContent = `${finalList.length} ${finalList.length === 1 ? "Blessing" : "Blessings"}`;
      }
      if (!finalList.length) {
        listEl.innerHTML = "";
        return;
      }
      listEl.innerHTML = finalList
        .map(
          (w) => `
            <article class="ashirwad-item">
              <div class="ashirwad-meta">
                <strong>❖ ${escapeHtml(w.name)}</strong>
                ${w.relation ? `<span class="ashirwad-relation">${escapeHtml(w.relation)}</span>` : ""}
              </div>
              <p class="ashirwad-msg">“${escapeHtml(w.message)}”</p>
            </article>
          `
        )
        .join("");
    }

    async function loadWishes() {
      setStatus("");
      renderWishes(mergeWishes([]));

      try {
        const res = await fetch(`${SHEET1_WEB_APP_URL}?t=${Date.now()}`, { cache: "no-store" });
        const data = await res.json();
        if (data && data.ok && Array.isArray(data.wishes)) {
          renderWishes(mergeWishes(data.wishes));
        }
      } catch (_) {
        // Offline / Sheet error pe koi fake status message nahi dikhana
      }
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();

      const payload = {
        name: (document.getElementById("wishName")?.value || "").trim(),
        relation: (document.getElementById("wishRelation")?.value || "").trim(),
        message: (document.getElementById("wishMessage")?.value || "").trim(),
      };
      if (!payload.name || !payload.message) return;

      if (submitBtn) submitBtn.disabled = true;
      setStatus("Pinning your blessing...");

      // Instant local pin so user sees it right away + counter increments automatically
      saveLocalWish(payload);
      renderWishes(mergeWishes([]));

      try {
        await fetch(SHEET1_WEB_APP_URL, {
          method: "POST",
          mode: "no-cors",
          headers: { "Content-Type": "text/plain;charset=utf-8" },
          body: JSON.stringify(payload),
        });
        form.reset();
        setStatus("✨ Blessing pinned");
        setTimeout(() => {
          setStatus("");
          loadWishes();
        }, 1600);
      } catch (_) {
        setStatus("✨ Saved on this device");
      } finally {
        if (submitBtn) submitBtn.disabled = false;
      }
    });

    loadWishes();
  })();
});


