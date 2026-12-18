from __future__ import annotations

from datetime import datetime
from pathlib import Path
import argparse
import re
import shutil
import subprocess

BASE = Path(__file__).resolve().parent

HEAD_START = "<!-- AURUM_OG_HEAD_START -->"
HEAD_END = "<!-- AURUM_OG_HEAD_END -->"
BODY_START = "<!-- AURUM_SUITE_BODY_START -->"
BODY_END = "<!-- AURUM_SUITE_BODY_END -->"

CSS_START = "/* AURUM_SUITE_CSS_START */"
CSS_END = "/* AURUM_SUITE_CSS_END */"
JS_START = "/* AURUM_SUITE_JS_START */"
JS_END = "/* AURUM_SUITE_JS_END */"

CONTACT_PHONE_DISPLAY = "+91 99108 88417"
CONTACT_PHONE_WA = "919910888417"


def detect_banner_file() -> str:
    for candidate in (
        "Banner.jpeg",
        "Banner.jpg",
        "Banner.png",
        "Banner.webp",
        "banner.jpg",
        "banner.png",
        "Shaadi.jpeg",
    ):
        if (BASE / candidate).exists():
            return candidate
    return "Banner.jpeg"


def backup_file(path: Path) -> str:
    if not path.exists():
        return ""
    content = path.read_text(encoding="utf-8", errors="ignore")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    bak = path.with_name(f"{path.name}.bak_{stamp}")
    bak.write_text(content, encoding="utf-8")
    return content


def upsert_block(text: str, start: str, end: str, block: str) -> str:
    pattern = re.compile(rf"{re.escape(start)}.*?{re.escape(end)}", re.DOTALL)
    wrapped = f"{start}\n{block.strip()}\n{end}"
    if pattern.search(text):
        return pattern.sub(lambda _: wrapped, text, count=1)
    if text.strip():
        return text.rstrip() + "\n\n" + wrapped + "\n"
    return wrapped + "\n"


def build_share_urls(banner_file: str, base_url: str) -> tuple[str, str]:
    clean_base = (base_url or "").strip().rstrip("/")
    if clean_base.startswith("http://") or clean_base.startswith("https://"):
        return f"{clean_base}/", f"{clean_base}/{banner_file}"
    return "", banner_file


def ensure_four_carousel_slides(html: str) -> str:
    track_pat = re.compile(
        r'(<div class="carousel-track" id="carouselTrack">)(.*?)(</div>\s*</div>\s*<div class="carousel-dots" id="carouselDots">)(.*?)(</div>)',
        re.DOTALL,
    )
    if not track_pat.search(html):
        return html

    slides_html = """
            <div class="photo-slide" data-index="0">
              <img src="1.jpeg" data-fallbacks="1.jpg,images/1.jpg,1.png" alt="Shubh & Tripti — Moment I" class="lightbox-trigger" decoding="async" />
              <span class="zoom-hint-badge">🔍</span>
            </div>
            <div class="photo-slide" data-index="1">
              <img src="6.jpeg" data-fallbacks="6.jpg,images/6.jpg,6.png" alt="Shubh & Tripti — Haldi & Mehendi" class="lightbox-trigger" decoding="async" />
              <span class="zoom-hint-badge">🔍</span>
            </div>
            <div class="photo-slide active" data-index="2">
              <img src="12.jpeg" data-fallbacks="12.jpg,images/12.jpg,12.png" alt="Shubh & Tripti — Forever" class="lightbox-trigger" decoding="async" />
              <span class="zoom-hint-badge">🔍</span>
            </div>
            <div class="photo-slide" data-index="3">
              <img src="15.jpeg" data-fallbacks="15.jpg,images/15.jpg,15.png" alt="Shubh & Tripti — Together" class="lightbox-trigger" decoding="async" />
              <span class="zoom-hint-badge">🔍</span>
            </div>
          """
    dots_html = """
          <button type="button" class="dot" data-slide="0" aria-label="Slide 1"></button>
          <button type="button" class="dot" data-slide="1" aria-label="Slide 2"></button>
          <button type="button" class="dot active" data-slide="2" aria-label="Slide 3"></button>
          <button type="button" class="dot" data-slide="3" aria-label="Slide 4"></button>
        """
    return track_pat.sub(
        lambda m: f"{m.group(1)}{slides_html}{m.group(3)}{dots_html}{m.group(5)}",
        html,
        count=1,
    )


def strip_and_replace_phones(text: str) -> str:
    text = re.sub(
        r"https?://(?:wa\.me|api\.whatsapp\.com/send\?phone=)\d*",
        f"https://wa.me/{CONTACT_PHONE_WA}",
        text,
    )
    text = re.sub(r"tel:\+?[\d\s\-]{7,16}", f"tel:{CONTACT_PHONE_WA}", text)
    text = re.sub(
        r"(?:\+?91[\s\-]?)?\b[6-9]\d{4}[\s\-]?\d{5}\b",
        CONTACT_PHONE_DISPLAY,
        text,
    )
    return text


def patch_index_html(banner_file: str, base_url: str) -> None:
    path = BASE / "index.html"
    html = backup_file(path)
    if not html:
        return

    og_url, og_image = build_share_urls(banner_file, base_url)
    og_url_tag = f'\n  <meta property="og:url" content="{og_url}" />' if og_url else ""

    head_meta = f"""
  <meta name="description" content="Together with Sachdeva &amp; Grover families, celebrate Shubh &amp; Tripti on 9 February 2027 at The Aurum, Ghaziabad. #ShubhKiTripti" />
  <meta property="og:type" content="website" />{og_url_tag}
  <meta property="og:site_name" content="Royal Wedding Invitation" />
  <meta property="og:title" content="Shubh Weds Tripti | Royal Wedding Invitation" />
  <meta property="og:description" content="9 February 2027 • The Aurum, Ghaziabad. Break the wax seal, explore 4 story chapters, concierge &amp; RSVP." />
  <meta property="og:image" content="{og_image}" />
  <meta property="og:image:alt" content="Shubh and Tripti Royal Wedding Banner" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="Shubh Weds Tripti | Royal Wedding Invitation" />
  <meta name="twitter:description" content="9 February 2027 • The Aurum, Ghaziabad. #ShubhKiTripti" />
  <meta name="twitter:image" content="{og_image}" />
""".strip()

    wrapped_head = f"{HEAD_START}\n{head_meta}\n{HEAD_END}"
    head_pat = re.compile(rf"{re.escape(HEAD_START)}.*?{re.escape(HEAD_END)}", re.DOTALL)
    if head_pat.search(html):
        html = head_pat.sub(lambda _: wrapped_head, html, count=1)
    elif re.search(r"</head>", html, flags=re.IGNORECASE):
        html = re.sub(r"</head>", wrapped_head + "\n</head>", html, count=1, flags=re.IGNORECASE)

    html = ensure_four_carousel_slides(html)
    html = strip_and_replace_phones(html)

    has_aurum_audio = bool(re.search(r'id=["\']aurum-audio["\']', html, flags=re.IGNORECASE))
    audio_tag = (
        ""
        if has_aurum_audio
        else '\n      <audio id="aurum-audio" src="song.mp3" preload="auto" loop></audio>'
    )

    body_suite = f"""
    <section id="aurum-luxury-suite" class="aurum-suite aurum-grain" aria-label="7-Star Royal Wedding Suite">
      <div class="aurum-topbar">
        <span id="aurum-guest-greeting" class="aurum-greeting">✦ Royal Welcome, Honoured Guest</span>
        <div class="aurum-actions">
          <button type="button" id="aurum-audio-btn" class="aurum-btn">Song: Off</button>
          <button type="button" id="aurum-print-btn" class="aurum-btn">Keepsake Mode</button>
        </div>
      </div>

      <div class="aurum-crest-card">
        <div id="aurum-wax-seal" class="aurum-wax-seal" role="button" tabindex="0" aria-label="Break Wax Seal">
          <span>S&amp;T</span>
          <small>BREAK SEAL</small>
        </div>
        <p id="aurum-teaser" class="aurum-teaser">Champagne-ivory arches, brass diyas &amp; velvet nights at The Aurum.</p>
        <div id="aurum-countdown" class="aurum-countdown">Loading countdown...</div>
        <p id="aurum-story-cue" class="aurum-story-cue">Story Cue: Aashirwad at Kavi Nagar → Royal Pheras at The Aurum.</p>
        <div class="aurum-hashtag-row">
          <button type="button" id="aurum-hashtag-btn" class="aurum-btn aurum-gold">Copy #ShubhKiTripti</button>
          <button type="button" id="aurum-story-btn" class="aurum-btn">9:16 Story Card</button>
          <button type="button" id="aurum-keepsake-btn" class="aurum-btn">Save Postcard</button>
        </div>
      </div>

      <div class="aurum-filters" role="tablist" aria-label="Event Filter">
        <button type="button" class="aurum-filter active" data-filter="all">All Chapters</button>
        <button type="button" class="aurum-filter" data-filter="family">Family</button>
        <button type="button" class="aurum-filter" data-filter="rituals">Haldi &amp; Mehendi</button>
        <button type="button" class="aurum-filter" data-filter="shaadi">Shaadi</button>
      </div>

      <div class="aurum-chapters" id="aurum-chapters"></div>

      <div class="aurum-polaroid-strip" id="aurum-polaroids">
        <div class="aurum-polaroid">“First glance &amp; family blessings.”<span>— Kavi Nagar</span></div>
        <div class="aurum-polaroid">“Golden pheras &amp; velvet toasts.”<span>— The Aurum</span></div>
      </div>

      <div class="aurum-grid-2">
        <div class="aurum-panel">
          <h3>Concierge &amp; Hosts Directory</h3>
          <p><strong>Venue:</strong> The Aurum, Raj Nagar Ext., Ghaziabad</p>
          <p><strong>Valet &amp; Landmark:</strong> Near NH-58 Gate • <button type="button" id="aurum-landmark-btn" class="aurum-mini-btn">Copy Pin</button></p>
          <p><strong>Hosts:</strong> Sachdeva &amp; Grover Family</p>
          <div class="aurum-swatches" aria-label="Dress Code Swatches">
            <span class="aurum-swatch" style="background:#fff6e5" title="Ivory"></span>
            <span class="aurum-swatch" style="background:#e6c172" title="Champagne Gold"></span>
            <span class="aurum-swatch" style="background:#6e1423" title="Royal Maroon"></span>
            <span class="aurum-swatch" style="background:#1f4d3a" title="Emerald"></span>
          </div>
          <button type="button" id="aurum-ics-btn" class="aurum-btn">Add Wedding (.ics)</button>
        </div>

        <div class="aurum-panel">
          <h3>Live Reaction Chips &amp; RSVP Note</h3>
          <div class="aurum-reactions">
            <button type="button" class="aurum-chip" data-react="Coming with Family">Coming with Family</button>
            <button type="button" class="aurum-chip" data-react="Can't Wait for Shaadi">Can't Wait for Shaadi</button>
            <button type="button" class="aurum-chip" data-react="Blessings from Afar">Blessings from Afar</button>
          </div>
          <input id="aurum-rsvp-note" class="aurum-input" type="text" placeholder="Dietary (Jain/Veg), plus-one, or arrival slot..." />
          <button type="button" id="aurum-rsvp-copy-btn" class="aurum-btn aurum-gold">Copy RSVP Note</button>
        </div>
      </div>{audio_tag}
    </section>
""".strip()

    wrapped_body = f"{BODY_START}\n{body_suite}\n{BODY_END}"
    body_pat = re.compile(rf"{re.escape(BODY_START)}.*?{re.escape(BODY_END)}", re.DOTALL)
    html = body_pat.sub("", html)

    footer_close_pat = re.compile(r"(</footer>\s*</div>)", re.IGNORECASE)
    if footer_close_pat.search(html):
        html = footer_close_pat.sub(lambda m: f"</footer>\n\n    {wrapped_body}\n  </div>", html, count=1)
    elif re.search(r"</body>", html, flags=re.IGNORECASE):
        html = re.sub(r"</body>", wrapped_body + "\n</body>", html, count=1, flags=re.IGNORECASE)

    if 'id="aurum-audio"' not in html and "id='aurum-audio'" not in html:
        fallback_audio = '\n<audio id="aurum-audio" src="song.mp3" preload="auto" loop></audio>\n'
        if re.search(r"</body>", html, flags=re.IGNORECASE):
            html = re.sub(r"</body>", fallback_audio + "</body>", html, count=1, flags=re.IGNORECASE)
        else:
            html += fallback_audio

    path.write_text(html, encoding="utf-8")


def patch_style_css() -> None:
    path = BASE / "style.css"
    css = backup_file(path)

    luxury_css = r"""
#waxSealBtn,
.wax-seal,
.gate-seal,
.seal-btn,
.wax-seal-btn,
[class*="wax-seal"]:not(.aurum-wax-seal),
[id*="waxSeal"]:not(#aurum-wax-seal),
.satin-band,
.ribbon-bow,
.bow-loop,
.bow-tail {
  display: none !important;
}

.gate-left,
.gate-right {
  border: none !important;
}

.aurum-suite,
.aurum-suite * {
  box-sizing: border-box;
  min-width: 0;
}

.aurum-suite {
  position: relative;
  display: block;
  width: calc(100% - 24px);
  margin: 24px auto 32px;
  padding: 22px 16px;
  color: #3b2629;
  background:
    radial-gradient(circle at 50% 0%, rgba(229, 195, 123, 0.28), transparent 62%),
    linear-gradient(170deg, #fffdf9, #f7ecee 85%);
  border: 1.5px solid rgba(184, 137, 54, 0.65);
  border-radius: 18px;
  box-shadow:
    0 16px 38px rgba(110, 20, 35, 0.12),
    inset 0 0 0 4px #fdf9fa,
    inset 0 0 0 5px rgba(184, 137, 54, 0.35);
  font-family: 'Cormorant Garamond', Georgia, serif;
  overflow: hidden;
}

.aurum-grain::before {
  content: '';
  position: absolute;
  inset: 0;
  background-image: radial-gradient(rgba(184, 137, 54, 0.14) 0.75px, transparent 0.75px);
  background-size: 16px 16px;
  pointer-events: none;
}

.aurum-topbar,
.aurum-hashtag-row,
.aurum-filters,
.aurum-reactions {
  position: relative;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  justify-content: center;
}

.aurum-topbar {
  justify-content: space-between;
  font-size: 13px;
  font-weight: 600;
  color: #6e1423;
  padding-bottom: 10px;
  border-bottom: 1px solid rgba(184, 137, 54, 0.35);
}

.aurum-btn,
.aurum-filter,
.aurum-chip {
  background: #fffaf2;
  color: #6e1423;
  border: 1px solid rgba(184, 137, 54, 0.65);
  border-radius: 20px;
  padding: 6px 12px;
  font-family: 'Montserrat', sans-serif;
  font-size: 9.5px;
  font-weight: 600;
  letter-spacing: 0.8px;
  cursor: pointer;
}

.aurum-btn:hover,
.aurum-filter.active,
.aurum-chip.active,
.aurum-gold {
  background: linear-gradient(135deg, #6e1423, #4f0c18);
  color: #fce9c5;
  border-color: #e5c37b;
}

.aurum-mini-btn {
  background: #fffaf2;
  color: #6e1423;
  border: 1px solid rgba(184, 137, 54, 0.6);
  border-radius: 10px;
  padding: 2px 7px;
  font-size: 9px;
  font-weight: 600;
  cursor: pointer;
}

.aurum-crest-card { position: relative; z-index: 1; text-align: center; padding: 18px 6px 10px; }

.aurum-wax-seal {
  width: 82px;
  height: 82px;
  margin: 0 auto 12px;
  border-radius: 50%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #fff6e5;
  background: radial-gradient(circle at 30% 28%, #a61c33, #4f0c18 78%);
  border: 2px solid #f0cf85;
  box-shadow: 0 10px 24px rgba(110, 20, 35, 0.28), 0 0 18px rgba(230, 193, 114, 0.35);
  cursor: pointer;
}

.aurum-wax-seal span { font-size: 18px; font-weight: 700; letter-spacing: 1.5px; line-height: 1; }
.aurum-wax-seal small { font-family: 'Montserrat', sans-serif; font-size: 7px; letter-spacing: 1.6px; color: #fae3a8; margin-top: 3px; }
.aurum-wax-seal.broken { transform: scale(1.06) rotate(8deg); box-shadow: 0 0 26px rgba(184, 137, 54, 0.65); }

.aurum-teaser,
.aurum-story-cue { font-size: 14px; color: #4f2f34; margin-bottom: 7px; line-height: 1.45; }

.aurum-countdown {
  margin: 8px auto;
  display: inline-block;
  padding: 5px 14px;
  border-radius: 16px;
  background: rgba(184, 137, 54, 0.14);
  border: 1px solid rgba(184, 137, 54, 0.45);
  color: #6e1423;
  font-family: 'Montserrat', sans-serif;
  font-size: 10.5px;
  font-weight: 600;
  letter-spacing: 1px;
}

.aurum-chapters {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  grid-auto-rows: 1fr;
  gap: 10px;
  margin: 14px 0;
  align-items: stretch;
}

.aurum-chapter {
  margin: 0;
  background: #fff;
  padding: 6px 6px 8px;
  border-radius: 12px;
  border: 1px solid rgba(184, 137, 54, 0.42);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 100%;
  box-shadow: 0 6px 14px rgba(110, 20, 35, 0.06);
}

.aurum-chapter img {
  width: 100%;
  aspect-ratio: 4 / 5;
  height: auto;
  object-fit: cover;
  object-position: 50% 20%;
  display: block;
  border-radius: 8px;
  background: #f5ebed;
}

.aurum-chapter figcaption {
  margin-top: 7px;
  font-size: 11.5px;
  font-weight: 600;
  line-height: 1.25;
  color: #6e1423;
  text-align: center;
}

.aurum-polaroid-strip { position: relative; z-index: 1; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin: 10px 0 14px; }
.aurum-polaroid { background: #fff; color: #3b2629; padding: 10px; border-radius: 8px; border: 1px solid rgba(184, 137, 54, 0.35); font-size: 12.5px; font-style: italic; }
.aurum-polaroid span { display: block; margin-top: 4px; font-style: normal; font-family: 'Montserrat', sans-serif; font-size: 8.5px; color: #6e1423; font-weight: 600; }

.aurum-grid-2 { position: relative; z-index: 1; display: grid; grid-template-columns: 1fr; gap: 12px; margin-top: 14px; }
.aurum-panel { padding: 14px; border-radius: 12px; background: #fff; border: 1px solid rgba(184, 137, 54, 0.42); font-size: 13.5px; color: #3b2629; }
.aurum-panel h3 { color: #6e1423; margin-bottom: 6px; font-size: 15.5px; }
.aurum-panel p { margin-bottom: 5px; }

.aurum-swatches { display: flex; gap: 8px; margin: 8px 0 10px; }
.aurum-swatch { width: 22px; height: 22px; border-radius: 50%; border: 1.5px solid #b88936; }

.aurum-input {
  width: 100%;
  margin: 10px 0;
  padding: 9px 10px;
  border-radius: 8px;
  background: #fdf9fa;
  color: #3b2629;
  border: 1px solid rgba(184, 137, 54, 0.5);
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: 14.5px;
}

.aurum-confetti {
  position: fixed;
  top: -12px;
  width: 8px;
  height: 12px;
  border-radius: 2px;
  z-index: 3000;
  pointer-events: none;
  animation: aurumConfettiFall 1.8s ease-out forwards;
}

@keyframes aurumConfettiFall {
  0% { transform: translateY(0) rotate(0deg); opacity: 1; }
  100% { transform: translateY(85vh) rotate(540deg); opacity: 0; }
}

body.aurum-clean .aurum-actions,
body.aurum-clean .aurum-hashtag-row,
body.aurum-clean .aurum-filters { display: none; }

@media print {
  .gate-overlay, .vinyl-btn, .skip-btn, .aurum-actions, .aurum-hashtag-row { display: none !important; }
  body { background: #fff !important; }
}
"""
    css = upsert_block(css, CSS_START, CSS_END, luxury_css)
    path.write_text(css, encoding="utf-8")


def verify_script_syntax(path: Path) -> None:
    node = shutil.which("node")
    if not node:
        return
    res = subprocess.run([node, "--check", str(path)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"script.js syntax check failed:\n{res.stderr.strip()}")


def patch_script_js() -> None:
    path = BASE / "script.js"
    js = backup_file(path)

    js = re.sub(
        r"const\s+RSVP_WHATSAPP_NUMBER\s*=\s*['\"][^'\"]*['\"]",
        f'const RSVP_WHATSAPP_NUMBER = "{CONTACT_PHONE_WA}"',
        js,
    )
    js = strip_and_replace_phones(js)

    luxury_js = rf"""
(() => {{
  const suite = document.getElementById('aurum-luxury-suite');
  if (!suite || suite.dataset.aurumBound === '1') return;
  suite.dataset.aurumBound = '1';

  const CONTACT_PHONE = '{CONTACT_PHONE_DISPLAY}';
  const CONTACT_WA = '{CONTACT_PHONE_WA}';

  const shell = document.querySelector('.app-shell');
  if (shell && suite.parentElement !== shell) {{
    shell.appendChild(suite);
  }}

  const toast = (msg) => {{
    const el = document.getElementById('royalToast');
    if (el) {{
      el.textContent = msg;
      el.classList.add('show');
      clearTimeout(window.__aurumToastTimer);
      window.__aurumToastTimer = setTimeout(() => el.classList.remove('show'), 2400);
    }}
  }};

  const burstConfetti = () => {{
    const colors = ['#fae3a8', '#e6c172', '#f4acb7', '#9e1c2b', '#fff6e5'];
    for (let i = 0; i < 24; i++) {{
      const piece = document.createElement('span');
      piece.className = 'aurum-confetti';
      piece.style.left = `${{Math.random() * 100}}%`;
      piece.style.background = colors[i % colors.length];
      piece.style.animationDelay = `${{Math.random() * 0.25}}s`;
      document.body.appendChild(piece);
      setTimeout(() => piece.remove(), 2100);
    }}
  }};

  const triggerDownload = (blob, filename) => {{
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }};

  const params = new URLSearchParams(window.location.search);
  const guest = (params.get('guest') || '').trim().slice(0, 80);
  const greetingEl = document.getElementById('aurum-guest-greeting');
  const storyCueEl = document.getElementById('aurum-story-cue');
  if (guest) {{
    if (greetingEl) greetingEl.textContent = `✦ Royal Welcome, ${{guest}}`;
    if (storyCueEl) storyCueEl.textContent = `Story Cue for ${{guest}}: Reserved table & blessings at The Aurum.`;
  }}

  const target = new Date('2027-02-09T17:00:00+05:30').getTime();
  const cdEl = document.getElementById('aurum-countdown');
  const tick = () => {{
    if (!cdEl) return;
    const diff = Math.max(0, target - Date.now());
    const d = Math.floor(diff / 86400000);
    const h = Math.floor((diff % 86400000) / 3600000);
    const m = Math.floor((diff % 3600000) / 60000);
    const s = Math.floor((diff % 60000) / 1000);
    cdEl.textContent = diff === 0 ? 'Keepsake Memory Mode • #ShubhKiTripti' : `${{d}}d : ${{h}}h : ${{m}}m : ${{s}}s to The Aurum`;
  }};
  tick();
  if (!window.__aurumCountdownTimer) {{
    window.__aurumCountdownTimer = setInterval(tick, 1000);
  }}

  const audio = document.getElementById('aurum-audio') || document.querySelector('audio');
  const audioBtn = document.getElementById('aurum-audio-btn');
  const syncAudioBtn = () => {{
    if (!audio || !audioBtn) return;
    audioBtn.textContent = audio.paused ? 'Song: Off' : 'Song: On';
  }};
  audio?.addEventListener('play', syncAudioBtn);
  audio?.addEventListener('pause', syncAudioBtn);
  audio?.addEventListener('error', () => {{
    toast('song.mp3 load nahi ho rahi — file check karo');
  }});
  syncAudioBtn();

  const playSong = async () => {{
    if (!audio) return;
    try {{ await audio.play(); }} catch (_) {{}}
    syncAudioBtn();
  }};

  const toggleSong = async () => {{
    if (!audio) return;
    if (audio.paused) await playSong();
    else {{ audio.pause(); syncAudioBtn(); }}
  }};

  audioBtn?.addEventListener('click', toggleSong);
  const unlockOnce = () => {{
    if (audio && audio.paused) playSong();
  }};
  document.addEventListener('pointerdown', unlockOnce, {{ once: true, passive: true }});
  document.getElementById('gateOverlay')?.addEventListener('click', unlockOnce, {{ once: true }});
  document.getElementById('waxSealBtn')?.addEventListener('click', playSong, {{ once: true }});
  document.getElementById('musicToggle')?.addEventListener('click', toggleSong);

  const seal = document.getElementById('aurum-wax-seal');
  seal?.addEventListener('click', async () => {{
    seal.classList.toggle('broken');
    burstConfetti();
    await toggleSong();
    const state = audio && !audio.paused ? 'Song: On' : 'Song: Off';
    toast(`Wax Seal Toggled • ${{state}} • #ShubhKiTripti`);
  }});

  const chapters = [
    {{ file: '1.jpeg', tag: '01 • Family Blessing', cat: 'family' }},
    {{ file: '2.jpeg', tag: '02 • Kavi Nagar', cat: 'family' }},
    {{ file: '3.jpeg', tag: '03 • Elders Grace', cat: 'family' }},
    {{ file: '4.jpeg', tag: '04 • Warmth', cat: 'family' }},
    {{ file: '5.jpeg', tag: '05 • Together', cat: 'family' }},
    {{ file: '6.jpeg', tag: '06 • Haldi Glow', cat: 'rituals' }},
    {{ file: '7.jpeg', tag: '07 • Mehendi Hues', cat: 'rituals' }},
    {{ file: '8.jpeg', tag: '08 • Ghadoli', cat: 'rituals' }},
    {{ file: '9.jpeg', tag: '09 • Dholki Night', cat: 'rituals' }},
    {{ file: '10.jpeg', tag: '10 • Marigold Vibe', cat: 'rituals' }},
    {{ file: '11.jpeg', tag: '11 • Baraat Prep', cat: 'shaadi' }},
    {{ file: '12.jpeg', tag: '12 • Royal Vows', cat: 'shaadi' }},
    {{ file: '13.jpeg', tag: '13 • Varmala', cat: 'shaadi' }},
    {{ file: '14.jpeg', tag: '14 • Pheras', cat: 'shaadi' }},
    {{ file: '15.jpeg', tag: '15 • Forever', cat: 'shaadi' }},
    {{ file: '16.jpeg', tag: '16 • The Aurum', cat: 'shaadi' }}
  ];
  const chapBox = document.getElementById('aurum-chapters');
  const renderChapters = (filter = 'all') => {{
    if (!chapBox) return;
    const list = filter === 'all' ? chapters : chapters.filter((c) => c.cat === filter);
    chapBox.innerHTML = list
      .map(
        (c) =>
          `<figure class="aurum-chapter"><img src="${{c.file}}" alt="${{c.tag}}" loading="lazy" decoding="async" /><figcaption>${{c.tag}}</figcaption></figure>`
      )
      .join('');
  }};
  renderChapters();

  document.querySelectorAll('.aurum-filter').forEach((btn) => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('.aurum-filter').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      renderChapters(btn.dataset.filter || 'all');
    }});
  }});

  document.getElementById('aurum-hashtag-btn')?.addEventListener('click', async (e) => {{
    try {{ await navigator.clipboard.writeText('#ShubhKiTripti'); }} catch (_) {{}}
    burstConfetti();
    e.currentTarget.textContent = 'Copied #ShubhKiTripti ✨';
    toast('Hashtag Copied: #ShubhKiTripti');
  }});

  document.getElementById('aurum-landmark-btn')?.addEventListener('click', async () => {{
    const pin = `The Aurum, Raj Nagar Extension, Ghaziabad (Near NH-58) • RSVP: ${{CONTACT_PHONE}}`;
    try {{ await navigator.clipboard.writeText(pin); }} catch (_) {{}}
    toast('Venue & Landmark Copied 📍');
  }});

  document.getElementById('aurum-rsvp-copy-btn')?.addEventListener('click', async () => {{
    const note = document.getElementById('aurum-rsvp-note')?.value.trim() || 'Joyfully Attending';
    const summary = `Shubh & Tripti RSVP • ${{note}} • Desk: ${{CONTACT_PHONE}} • #ShubhKiTripti`;
    try {{ await navigator.clipboard.writeText(summary); }} catch (_) {{}}
    toast('RSVP Note Copied ✨');
  }});

  document.getElementById('aurum-story-btn')?.addEventListener('click', () => {{
    const c = document.createElement('canvas');
    c.width = 1080; c.height = 1920;
    const ctx = c.getContext('2d');
    if (!ctx) return;
    ctx.fillStyle = '#fdf9fa'; ctx.fillRect(0, 0, c.width, c.height);
    ctx.strokeStyle = '#b88936'; ctx.lineWidth = 12; ctx.strokeRect(54, 54, c.width - 108, c.height - 108);
    ctx.fillStyle = '#6e1423'; ctx.textAlign = 'center'; ctx.font = 'bold 78px Georgia';
    ctx.fillText('SHUBH & TRIPTI', 540, 820);
    ctx.font = '40px Georgia'; ctx.fillText('9 FEBRUARY 2027 • THE AURUM', 540, 930);
    ctx.fillText(`RSVP: ${{CONTACT_PHONE}}`, 540, 1020);
    ctx.fillText('#ShubhKiTripti', 540, 1100);
    c.toBlob((blob) => {{
      if (blob) triggerDownload(blob, 'Shubh-Tripti-Story.png');
    }}, 'image/png');
    toast('9:16 Story Card Downloaded ✨');
  }});

  document.getElementById('aurum-keepsake-btn')?.addEventListener('click', () => {{
    const blob = new Blob(
      [`Shubh & Tripti — 9 Feb 2027 • The Aurum, Ghaziabad • RSVP: ${{CONTACT_PHONE}} • #ShubhKiTripti`],
      {{ type: 'text/plain;charset=utf-8' }}
    );
    triggerDownload(blob, 'Shubh-Tripti-Keepsake.txt');
    toast('Keepsake Saved 💌');
  }});

  document.getElementById('aurum-print-btn')?.addEventListener('click', () => {{
    document.body.classList.toggle('aurum-clean');
    window.print();
  }});

  document.getElementById('aurum-ics-btn')?.addEventListener('click', () => {{
    const ics = [
      'BEGIN:VCALENDAR',
      'VERSION:2.0',
      'BEGIN:VEVENT',
      'SUMMARY:Shubh & Tripti Wedding',
      'DTSTART:20270209T113000Z',
      `LOCATION:The Aurum, Ghaziabad (RSVP: ${{CONTACT_PHONE}})`,
      'END:VEVENT',
      'END:VCALENDAR'
    ].join('\\r\\n');
    triggerDownload(new Blob([ics], {{ type: 'text/calendar;charset=utf-8' }}), 'Shubh-Tripti-Wedding.ics');
    toast('Calendar Invite (.ics) Ready 📅');
  }});

  document.getElementById('saveVcardBtn')?.addEventListener('click', () => {{
    const vcard = [
      'BEGIN:VCARD',
      'VERSION:3.0',
      'FN:Shubh & Tripti Royal Wedding',
      'ORG:Sachdeva Family - Ghaziabad',
      `TEL;TYPE=CELL:+${{CONTACT_WA}}`,
      'ADR;TYPE=WORK:;;The Aurum, Raj Nagar Extension;Ghaziabad;Uttar Pradesh;;India',
      'END:VCARD'
    ].join('\\r\\n');
    triggerDownload(new Blob([vcard], {{ type: 'text/vcard;charset=utf-8' }}), 'Shubh-Tripti-Wedding-Ghaziabad.vcf');
    toast('Wedding Contact Saved (.vcf) 📇');
  }}, {{ once: false }});

  document.querySelectorAll('.aurum-chip').forEach((chip) => {{
    chip.addEventListener('click', () => {{
      chip.classList.toggle('active');
      const note = document.getElementById('aurum-rsvp-note');
      if (note) note.value = `${{chip.dataset.react || ''}} ${{note.value}}`.trim();
    }});
  }});
}})();
"""
    js = upsert_block(js, JS_START, JS_END, luxury_js)
    path.write_text(js, encoding="utf-8")
    verify_script_syntax(path)


def check_media_assets(banner_file: str) -> None:
    song_path = BASE / "song.mp3"
    banner_path = BASE / banner_file
    print(f"[check] song.mp3: {'FOUND' if song_path.exists() else 'MISSING'}")
    print(f"[check] banner ({banner_file}): {'FOUND' if banner_path.exists() else 'MISSING'}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Safely patch wedding invite files.")
    parser.add_argument(
        "--base-url",
        default="",
        help="Live HTTPS base URL, e.g. https://username.github.io/shubh-tripti",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    banner_file = detect_banner_file()
    patch_index_html(banner_file, args.base_url)
    patch_style_css()
    patch_script_js()
    check_media_assets(banner_file)
    mode = (
        "full HTTPS OG URLs"
        if args.base_url.strip().startswith(("http://", "https://"))
        else f"relative banner ({banner_file})"
    )
    print(f"Safely updated index.html, style.css, script.js ({mode})")


if __name__ == "__main__":
    main()