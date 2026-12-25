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

DEFAULT_LIVE_URL = "https://shubh-weds-tripti-ecru.vercel.app"
CONTACT_PHONE_DISPLAY = "+91 99108 88417"
CONTACT_PHONE_WA = "919910888417"
INSTAGRAM_URL = "https://www.instagram.com/triptikeshubhdin?dmpr=d29lbzRwNjBmejd2"
TARGET_HASHTAG = "#triptikeshubhdin"
TARGET_VENUE = "Crystal Hall by Red Carpets Continental"
PHOTO_CAPTION = "Shubh &amp; Tripti • Forever Begins"

SUNDERKAND_BOX_HTML = """<div class="event-details-box">
  <p><strong>SUNDERKAND PAATH:</strong> 3:30 PM</p>
  <p><strong>AARTI AND PRASAD:</strong> 7:00 PM ONWARDS</p>
  <p><strong>HOSTED BY:</strong> SMT. SATYA RANI SACHDEVA</p>
</div>"""

SAGAN_BOX_HTML = """<div class="event-details-box">
  <p><strong>SAGAN CEREMONY:</strong> 5:30 PM</p>
  <p><strong>DINNER:</strong> 8:00 PM ONWARDS</p>
  <p><strong>HOSTED BY:</strong> MRS. KAVITA &amp; MR. AJAY SACHDEVA</p>
  <p><strong>EVENING:</strong> DRINKS, DANCE &amp; DINE</p>
</div>"""

HALDI_BOX_HTML = """<div class="wedding-sub-timings">
  <div><strong>HALDI &amp; GHADOLI:</strong> 12:00 NOON (FOLLOWED BY LUNCH)</div>
  <div><strong>DHOLKI NIGHT:</strong> 7:00 PM ONWARDS (FOLLOWED BY DINNER)</div>
  <div><strong>VIBE:</strong> BANNE, TAPPE TE BOLIYAN &amp; DHOLKI</div>
</div>"""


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


def detect_image_file(stem: str, default_ext: str) -> str:
    for ext in (default_ext, ".jpg", ".jpeg", ".png", ".webp"):
        candidate = f"{stem}{ext}"
        if (BASE / candidate).exists():
            return candidate
    return f"{stem}{default_ext}"


def backup_file(path: Path) -> str:
    if not path.exists():
        return ""
    content = path.read_text(encoding="utf-8", errors="ignore")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    bak = path.with_name(f"{path.name}.bak_{stamp}")
    bak.write_text(content, encoding="utf-8")
    return content


def build_share_urls(banner_file: str, base_url: str) -> tuple[str, str]:
    clean_base = (base_url or DEFAULT_LIVE_URL).strip().rstrip("/")
    if not clean_base.startswith(("http://", "https://")):
        clean_base = DEFAULT_LIVE_URL
    return f"{clean_base}/", f"{clean_base}/{banner_file}"


def strip_and_replace_phones(text: str) -> str:
    text = re.sub(
        r"https?://(?:wa\.me|api\.whatsapp\.com/send\?phone=)(?:\d*/?)+",
        f"https://wa.me/{CONTACT_PHONE_WA}",
        text,
    )
    text = re.sub(r"tel:\+?[\d\s\-]{7,16}", f"tel:{CONTACT_PHONE_WA}", text)
    return text


def remove_div_by_class(html: str, class_name: str) -> str:
    pattern = re.compile(
        rf'<div[^>]*class=["\'][^"\']*\b{re.escape(class_name)}\b[^"\']*["\'][^>]*>',
        re.IGNORECASE,
    )
    while True:
        m = pattern.search(html)
        if not m:
            break
        depth = 1
        pos = m.end()
        tag_re = re.compile(r"</?div\b[^>]*>", re.IGNORECASE)
        for tm in tag_re.finditer(html, pos):
            if tm.group(0).startswith("</"):
                depth -= 1
                if depth == 0:
                    end_pos = tm.end()
                    start_pos = m.start()
                    while start_pos > 0 and html[start_pos - 1] in " \t":
                        start_pos -= 1
                    html = html[:start_pos] + html[end_pos:]
                    break
            else:
                depth += 1
        else:
            break
    return html


def remove_divs_by_class_within(fragment: str, class_name: str) -> str:
    pattern = re.compile(
        rf'<div[^>]*class=["\'][^"\']*\b{re.escape(class_name)}\b[^"\']*["\'][^>]*>',
        re.IGNORECASE,
    )
    while True:
        m = pattern.search(fragment)
        if not m:
            break
        depth = 1
        pos = m.end()
        tag_re = re.compile(r"</?div\b[^>]*>", re.IGNORECASE)
        for tm in tag_re.finditer(fragment, pos):
            if tm.group(0).startswith("</"):
                depth -= 1
                if depth == 0:
                    end_pos = tm.end()
                    start_pos = m.start()
                    while start_pos > 0 and fragment[start_pos - 1] in " \t":
                        start_pos -= 1
                    fragment = fragment[:start_pos] + fragment[end_pos:]
                    break
            else:
                depth += 1
        else:
            break
    return fragment


def remove_unwanted_sections(html: str) -> str:
    body_pat = re.compile(rf"\s*{re.escape(BODY_START)}.*?{re.escape(BODY_END)}\s*", re.DOTALL)
    html = body_pat.sub("\n", html)
    html = re.sub(r'<section[^>]*id=["\']aurum-luxury-suite["\'][^>]*>.*?</section>', "", html, flags=re.DOTALL)
    html = re.sub(
        r'\s*(?:<!--[^>]*BOARDING PASS RSVP[^>]*-->\s*)?<section[^>]*class=["\'][^"\']*rsvp-section[^"\']*["\'][^>]*>.*?</section>',
        "",
        html,
        flags=re.DOTALL | re.IGNORECASE,
    )
    html = re.sub(
        r'\s*(?:<!--[^>]*POSTCARD FOOTER[^>]*-->\s*)?<footer[^>]*class=["\'][^"\']*postcard-footer[^"\']*["\'][^>]*>.*?</footer>',
        "",
        html,
        flags=re.DOTALL | re.IGNORECASE,
    )
    html = re.sub(
        r'(?:<!--[^>]*OUR STORY[^>]*-->\s*)?<section[^>]*class=["\'][^"\']*story-section[^"\']*["\'][^>]*>.*?</section>\s*(?:<div class="lotus-divider"[^>]*>.*?</div>\s*)?',
        "",
        html,
        flags=re.DOTALL | re.IGNORECASE,
    )
    html = remove_div_by_class(html, "shagun-lifafa-section")
    html = remove_div_by_class(html, "aashirwad-wall-box")
    html = remove_div_by_class(html, "guest-personal-pill")
    return html


def shift_wo_below(html: str) -> str:
    html = re.sub(
        r"(<strong>Smt\.\s*Satya\s*Rani\s*Sachdeva</strong>)<br\s*/?>\s*\(W/o\s+Late\s+Sh\.\s*Kasturi\s*Lal\s*Sachdeva\),?",
        r'\1<br/>\n          <span class="wo-line">W/o Late Sh. Kasturi Lal Sachdeva</span>,',
        html,
    )
    html = re.sub(
        r'(<p class="b-names">Smt\.\s*Satya\s*Rani\s*Sachdeva)\s*\(W/o\s+Late\s+Sh\.\s*Kasturi\s*Lal\s*Sachdeva\)(</p>)',
        r'\1<br/><span class="wo-line">W/o Late Sh. Kasturi Lal Sachdeva</span>\2',
        html,
    )
    return html


def ensure_standalone_instagram_button(html: str) -> str:
    insta_block = (
        '\n        <div class="instagram-standalone-wrap">\n'
        f'          <a href="{INSTAGRAM_URL}" target="_blank" rel="noopener noreferrer" class="instagram-standalone-btn">\n'
        '            📸 Follow @triptikeshubhdin on Instagram\n'
        '          </a>\n'
        '        </div>'
    )
    html = re.sub(
        r'<a[^>]*class=["\'][^"\']*instagram-btn[^"\']*["\'][^>]*>.*?</a>',
        "",
        html,
        flags=re.DOTALL | re.IGNORECASE,
    )
    if 'class="instagram-standalone-btn"' not in html:
        target = '<div class="heart-sync-box">'
        if target in html:
            html = html.replace(target, target + insta_block, 1)
    return html


def fix_onwards_in_timing(html: str) -> str:
    def _clean(m: re.Match) -> str:
        inner = m.group(1)
        inner = re.sub(
            r"3:30\s*PM\s*\(FOLLOWED\s*BY\s*PRASAD\)\s*ONWARDS",
            "3:30 PM ONWARDS (FOLLOWED BY PRASAD)",
            inner,
            flags=re.IGNORECASE,
        )
        inner = re.sub(
            r"\bONWARDS\b\s*(?=(?:&bull;|•)\s*DINNER)",
            "",
            inner,
            flags=re.IGNORECASE,
        )
        cleaned = re.sub(r"(?:&bull;|•)\s*(?:&bull;|•)", " &bull; ", inner, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s{2,}", " ", cleaned).strip(" &bull;•·-–—")
        return f'<p class="event-time">{cleaned}</p>'

    html = re.sub(r'<p class="event-time">(.*?)</p>', _clean, html, flags=re.DOTALL | re.IGNORECASE)

    def _clean_lines(m: re.Match) -> str:
        block = m.group(0)
        matches = list(re.finditer(r"\bONWARDS\b", block, flags=re.IGNORECASE))
        if len(matches) <= 1:
            return block
        for prev in matches[:-1]:
            block = block[: prev.start()] + block[prev.end() :]
        block = re.sub(r"[ \t]{2,}", " ", block)
        return block

    html = re.sub(
        r'<div[^>]*class=["\'][^"\']*(?:event-details|event-meta|event-card)[^"\']*["\'][^>]*>.*?(?=<img\b|</div>\s*</div>)',
        _clean_lines,
        html,
        flags=re.DOTALL | re.IGNORECASE,
    )
    html = re.sub(
        r"(BHAAT CEREMONY:\s*[^<\n]*?)\bONWARDS\b([^<\n]*?<br\s*/?>\s*MEHENDI CEREMONY:[^<\n]*?\bONWARDS\b)",
        r"\1\2",
        html,
        flags=re.IGNORECASE,
    )
    return html


def fix_broken_bhaat_div(html: str) -> str:
    html = re.sub(
        r'(<div class="event-card[^"]*"[^>]*data-event-date="2027-02-08"[^>]*>\s*<div class="timeline-node">❖)(\s*<h3 class="event-script">)',
        r'\1</div>\2',
        html,
        count=1,
        flags=re.IGNORECASE | re.DOTALL,
    )

    html = re.sub(
        r'(<p class="event-date">7 FEBRUARY 2027</p>\s*)(?:<p class="event-time">.*?</p>\s*)?(?:7:00 PM ONWARDS</div>\s*)?(?:<div><strong>HOSTED BY:</strong>.*?</div>\s*)?(?:<div><strong>EVENING:</strong>.*?</div>\s*)?</div>\s*',
        r'\1\n          <div class="wedding-sub-timings">\n            <div><strong>BHAAT CEREMONY:</strong> 5:00 PM</div>\n            <div><strong>MEHENDI CEREMONY:</strong> 7:00 PM ONWARDS</div>\n            <div><strong>HOSTED BY:</strong> AARCHIK SACHDEVA</div>\n            <div><strong>EVENING:</strong> DRINKS, DANCE &amp; DINE</div>\n          </div>\n\n          ',
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )

    def _clean_haldi_card(m: re.Match) -> str:
        open_tag, body, end_marker = m.group(1), m.group(2), m.group(3)
        body = remove_divs_by_class_within(body, "wedding-sub-timings")
        body = re.sub(
            r'<(?:div|p)[^>]*>\s*(?:<strong>)?(?:HALDI\s*&amp;\s*GHADOLI|DHOLKI NIGHT|VIBE):.*?</(?:div|p)>\s*',
            "",
            body,
            flags=re.IGNORECASE | re.DOTALL,
        )
        body = re.sub(r"(?:\s*</div>)+", "", body)
        date_pat = re.compile(r'(<p class="event-date">.*?</p>)', re.DOTALL | re.IGNORECASE)
        indented = "\n          " + HALDI_BOX_HTML.replace("\n", "\n          ") + "\n\n          "
        if date_pat.search(body):
            body = date_pat.sub(rf"\1{indented}", body, count=1)
        else:
            body = indented + body
        return f"{open_tag}{body}{end_marker}"

    html = re.sub(
        r'(<div class="event-card[^"]*"[^>]*data-event-date="2027-02-08"[^>]*>)(.*?)(<div class="event-art-frame\b|<img\b|<div class="venue-block\b)',
        _clean_haldi_card,
        html,
        count=1,
        flags=re.DOTALL | re.IGNORECASE,
    )

    return re.sub(
        r'(<div class="wedding-sub-timings">\s*)'
        r'<div><strong>BHAAT CEREMONY:</strong>\s*([^<]+?)\s*<div><strong>MEHENDI CEREMONY:</strong>\s*([^<]+?)</div>',
        r'\1<div><strong>BHAAT CEREMONY:</strong> \2</div>\n        <div><strong>MEHENDI CEREMONY:</strong> \3</div>',
        html,
        flags=re.IGNORECASE,
    )


def polish_photo_caption(html: str) -> str:
    html = re.sub(
        r"Shubh\s*(?:&amp;|&)\s*Tripti\s*[—–-]\s*Moment\s*I+\b",
        PHOTO_CAPTION,
        html,
        flags=re.IGNORECASE,
    )
    return html


def _replace_card_timing_with_box(html: str, date_attr: str, box_html: str) -> str:
    card_pat = re.compile(
        rf'(<div class="event-card[^"]*"[^>]*data-event-date="{re.escape(date_attr)}"[^>]*>)(.*?)(<div class="venue-block\b)',
        re.DOTALL | re.IGNORECASE,
    )

    def _patch_card(m: re.Match) -> str:
        open_tag, body, venue_tag = m.group(1), m.group(2), m.group(3)
        body = remove_divs_by_class_within(body, "event-details-box")
        body = re.sub(r'<p class="event-time">.*?</p>\s*', "", body, flags=re.DOTALL | re.IGNORECASE)
        date_pat = re.compile(r'(<p class="event-date">.*?</p>)', re.DOTALL | re.IGNORECASE)
        indented = "\n\n          " + box_html.replace("\n", "\n          ") + "\n\n          "
        if date_pat.search(body):
            body = date_pat.sub(rf"\1{indented}", body, count=1)
        else:
            body = indented + body
        return f"{open_tag}{body}{venue_tag}"

    return card_pat.sub(_patch_card, html, count=1)


def apply_card_timing_tweaks(html: str) -> str:
    html = re.sub(
        r'(7\s+FEBRUARY\s+2027\s*</p>\s*)<p[^>]*class="[^"]*(?:sub|subtitle|timing)[^"]*"[^>]*>.*?</p>',
        r"\1",
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )
    html = re.sub(
        r'(8\s+FEBRUARY\s+2027\s*</p>\s*)<p[^>]*class="[^"]*(?:sub|subtitle|timing)[^"]*"[^>]*>.*?</p>',
        r"\1",
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )
    html = re.sub(
        r"5:30\s*PM\s*(?:&bull;|•|·)\s*DINNER\s*8:00\s*PM\s*ONWARDS",
        "5:30 PM &bull; 8:00 PM DINNER ONWARDS",
        html,
        flags=re.IGNORECASE,
    )
    html = _replace_card_timing_with_box(html, "2027-02-02", SUNDERKAND_BOX_HTML)
    html = _replace_card_timing_with_box(html, "2027-02-05", SAGAN_BOX_HTML)
    return html


def patch_index_html(banner_file: str, base_url: str) -> None:
    path = BASE / "index.html"
    html = backup_file(path)
    if not html:
        return

    og_url, og_image = build_share_urls(banner_file, base_url)
    og_url_tag = f'\n  <meta property="og:url" content="{og_url}" />' if og_url else ""
    og_secure_tag = (
        f'\n  <meta property="og:image:secure_url" content="{og_image}" />'
        if og_image.startswith("https://")
        else ""
    )

    head_meta = f"""
  <meta name="description" content="Together with Sachdeva Family, celebrate Shubh &amp; Tripti on 9 February 2027 at The Aurum, Ghaziabad. {TARGET_HASHTAG}" />
  <link rel="canonical" href="{og_url}" />
  <meta property="og:type" content="website" />{og_url_tag}
  <meta property="og:site_name" content="Royal Wedding Invitation" />
  <meta property="og:title" content="Shubh Weds Tripti | Royal Wedding Invitation" />
  <meta property="og:description" content="9 February 2027 • {TARGET_VENUE}, Ghaziabad. Explore story chapters &amp; blessings." />
  <meta property="og:image" content="{og_image}" />{og_secure_tag}
  <meta property="og:image:alt" content="Shubh and Tripti Royal Wedding Banner" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="Shubh Weds Tripti | Royal Wedding Invitation" />
  <meta name="twitter:description" content="9 February 2027 • {TARGET_VENUE}, Ghaziabad. {TARGET_HASHTAG}" />
  <meta name="twitter:image" content="{og_image}" />
""".strip()

    wrapped_head = f"{HEAD_START}\n{head_meta}\n{HEAD_END}"
    head_pat = re.compile(rf"{re.escape(HEAD_START)}.*?{re.escape(HEAD_END)}", re.DOTALL)
    if head_pat.search(html):
        html = head_pat.sub(lambda _: wrapped_head, html, count=1)

    html = remove_unwanted_sections(html)
    html = shift_wo_below(html)
    html = html.replace("#ShubhKiTripti", TARGET_HASHTAG).replace("#shubhkitripti", TARGET_HASHTAG)
    html = ensure_standalone_instagram_button(html)
    html = (
        html.replace("Sachdeva &amp; Grover Family", "Sachdeva Family")
        .replace("Sachdeva & Grover Family", "Sachdeva Family")
        .replace("Grover Family &bull; Sachdeva Family", "Sachdeva Family")
    )

    html = re.sub(
        r'(<span class="b-role">WARMEST INVITATION BY</span>\s*<p class="b-names">)Grover Family(</p>)',
        r"\1Sachdeva Family\2",
        html,
        flags=re.IGNORECASE,
    )
    html = re.sub(
        r'(<p id="lifafaBlessingText">.*?—\s*)Grover Family(</p>)',
        r"\1Sachdeva Family\2",
        html,
        flags=re.DOTALL | re.IGNORECASE,
    )

    html = re.sub(
        r'(<div class="event-card[^"]*"[^>]*data-event-date=")2027-01-26("[^>]*>.*?<p class="event-date">).*?(</p>)',
        lambda m: f"{m.group(1)}2027-02-02{m.group(2)}2 FEBRUARY 2027{m.group(3)}",
        html,
        count=1,
        flags=re.DOTALL,
    )
    html = re.sub(
        r'(<div class="event-status-badge"[^>]*data-date=")2027-01-26("[^>]*data-label=")26 JAN("[^>]*>).*?(</div>)',
        lambda m: f"{m.group(1)}2027-02-02{m.group(2)}02 FEB{m.group(3)}UPCOMING &bull; 02 FEB{m.group(4)}",
        html,
        count=1,
        flags=re.DOTALL,
    )

    html = re.sub(
        r'(<div class="event-card[^"]*"[^>]*data-event-date="2027-02-05"[^>]*>.*?<h4 class="venue-name">).*?(</h4>)',
        rf"\g<1>{TARGET_VENUE.upper()}\2",
        html,
        count=1,
        flags=re.DOTALL,
    )

    html = re.sub(
        r'(<div class="event-card[^"]*"[^>]*data-event-date="2027-02-07"[^>]*>.*?<p class="event-date">).*?(</p>)',
        r"\g<1>7 FEBRUARY 2027\2",
        html,
        count=1,
        flags=re.DOTALL,
    )

    html = re.sub(
        r'(<div class="event-card[^"]*"[^>]*data-event-date="2027-02-08"[^>]*>.*?<p class="event-date">).*?(</p>)',
        r"\g<1>8 FEBRUARY 2027\2",
        html,
        count=1,
        flags=re.DOTALL,
    )

    html = re.sub(
        r'(<div class="event-card[^"]*"[^>]*data-event-date="2027-02-09"[^>]*>.*?<strong>SEHRABANDI:</strong>\s*)[^<]+(</div>)',
        r"\g<1>2:00 PM\2",
        html,
        count=1,
        flags=re.DOTALL | re.IGNORECASE,
    )
    html = re.sub(
        r'(<div class="event-card[^"]*"[^>]*data-event-date="2027-02-09"[^>]*>.*?<strong>GHUDCHADHI:</strong>\s*)[^<]+(</div>)',
        r"\g<1>3:00 PM\2",
        html,
        count=1,
        flags=re.DOTALL | re.IGNORECASE,
    )

    caricature_file = detect_image_file("Caricature", ".jpeg")
    html = re.sub(
        r'(<div class="caricature-frame">\s*<img\s+src=")[^"]+(")',
        rf"\g<1>{caricature_file}\2",
        html,
        count=1,
        flags=re.DOTALL,
    )

    first_photo = detect_image_file("1", ".jpeg")
    track_match = re.search(
        r'(<div class="carousel-track" id="carouselTrack">)(.*?)(</div>\s*</div>)',
        html,
        flags=re.DOTALL,
    )
    if track_match:
        single_slide = (
            '\n            <div class="photo-slide active" data-index="0">\n'
            f'              <img src="{first_photo}" alt="{PHOTO_CAPTION}" class="lightbox-trigger" decoding="async" />\n'
            '              <span class="zoom-hint-badge">🔍</span>\n'
            '            </div>\n          '
        )
        html = (
            html[: track_match.start(2)]
            + single_slide
            + html[track_match.end(2) :]
        )
    html = remove_div_by_class(html, "carousel-dots")
    html = re.sub(
        r'(<div class="carousel-wrapper" id="carouselWrapper">.*?</div>\s*</div>)\s*</div>',
        r"\1",
        html,
        count=1,
        flags=re.DOTALL,
    )

    html = re.sub(r'\s*<div class="event-status-badge"[^>]*>.*?</div>', "", html, flags=re.DOTALL)
    html = fix_onwards_in_timing(html)
    html = fix_broken_bhaat_div(html)
    html = polish_photo_caption(html)
    html = apply_card_timing_tweaks(html)

    html = strip_and_replace_phones(html)
    path.write_text(html, encoding="utf-8")


def patch_style_css() -> None:
    path = BASE / "style.css"
    css = backup_file(path)
    if not css:
        return

    marker = "/* AURUM_INSTA_STANDALONE_AND_WO */"
    addition = f"""{marker}
#waxSealBtn,
.wax-seal {{
  display: none !important;
}}

#gateOverlay.gate-hidden,
.gate-overlay.gate-hidden {{
  opacity: 0 !important;
  visibility: hidden !important;
  pointer-events: none !important;
}}

.wo-line {{
  display: inline-block;
  margin-top: 3px;
  font-size: 0.92em;
  font-style: italic;
}}

.instagram-standalone-wrap {{
  margin: 14px auto 6px;
  width: 100%;
  max-width: 340px;
}}

.instagram-standalone-btn {{
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
  padding: 15px 22px;
  border-radius: 30px;
  border: 2px solid var(--gold-light);
  background: linear-gradient(135deg, #f58529, #dd2a7b 55%, #8134af);
  color: #fff;
  text-decoration: none;
  font-family: 'Montserrat', sans-serif;
  font-size: 12.5px;
  font-weight: 700;
  letter-spacing: 0.9px;
  box-shadow: 0 10px 24px rgba(129, 52, 175, 0.32);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}}

.instagram-standalone-btn:active {{
  transform: scale(0.98);
}}
"""
    if marker not in css:
        css = css.rstrip() + "\n\n" + addition

    box_marker = "/* AURUM_EVENT_BOX_CONSISTENCY */"
    box_fix = f"""{box_marker}
.event-details-box,
.event-meta-box {{
  background: #fdf1e7;
  border: 1px solid rgba(198, 156, 109, 0.45);
  border-radius: 14px;
  padding: 14px 16px;
  margin: 12px auto 14px;
  text-align: center;
  max-width: 92%;
}}

.event-details-box p,
.event-meta-box p {{
  margin: 5px 0;
  font-family: 'Montserrat', sans-serif;
  font-size: 12px;
  letter-spacing: 0.7px;
  line-height: 1.45;
  color: #5b232d;
}}
"""
    if box_marker not in css:
        css = css.rstrip() + "\n\n" + box_fix

    scroll_marker = "/* AURUM_HERO_SCROLL_CUE_FIX */"
    scroll_fix = f"""{scroll_marker}
.hero-section {{
  height: 100vh;
  height: 100dvh;
  min-height: 540px;
  overflow: clip;
  margin-bottom: 14px;
}}

.scroll-cue {{
  position: absolute;
  bottom: 22px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 25;
}}
"""
    if scroll_marker not in css:
        css = css.rstrip() + "\n\n" + scroll_fix

    overflow_marker = "/* AURUM_GATE_AND_OVERFLOW_FIX */"
    overflow_fix = f"""{overflow_marker}
html, body {{
  max-width: 100%;
  overflow-x: clip;
}}

.app-shell,
.section-blush,
.events-section,
.events-timeline-wrap,
.event-card,
.carousel-wrapper {{
  max-width: 100%;
  box-sizing: border-box;
}}

#gateOverlay.is-open,
#gateOverlay.gate-hidden,
.gate-overlay.open {{
  opacity: 0 !important;
  visibility: hidden !important;
  pointer-events: none !important;
}}
"""
    if overflow_marker not in css:
        css = css.rstrip() + "\n\n" + overflow_fix

    card_fit_marker = "/* AURUM_DESKTOP_CARD_FIT_FIX */"
    card_fit_fix = f"""{card_fit_marker}
.gate-overlay {{
  left: 50% !important;
  transform: translateX(-50%) !important;
  width: 100% !important;
  max-width: 480px !important;
  height: 100dvh !important;
  background: #0d0507 !important;
  perspective: 1400px !important;
  overflow: hidden !important;
  transition: opacity 0.35s ease, visibility 0.35s ease !important;
}}

.gate-overlay::before {{
  content: "" !important;
  position: fixed !important;
  inset: 0 !important;
  background: #0d0507 !important;
  z-index: -1 !important;
}}

.gate-overlay.opening {{
  background: transparent !important;
  pointer-events: none !important;
}}

.gate-overlay.opening::before {{
  opacity: 0 !important;
}}

.gate-overlay.opened,
.gate-overlay.gate-hidden,
#gateOverlay.is-open,
#gateOverlay.gate-hidden {{
  display: none !important;
  opacity: 0 !important;
  visibility: hidden !important;
  pointer-events: none !important;
}}

.gate-door {{
  width: 50.2% !important;
  background-size: 200% 100% !important;
  background-repeat: no-repeat !important;
  transition: transform 1.05s cubic-bezier(0.65, 0, 0.35, 1) !important;
  backface-visibility: hidden;
}}

.gate-left {{
  background-position: left center !important;
}}

.gate-right {{
  background-position: right center !important;
}}

.hero-section {{
  height: 100dvh !important;
  min-height: 540px !important;
  overflow: clip !important;
}}

.hero-palace-img,
.event-card img,
.carousel-track img {{
  width: 100% !important;
  height: auto !important;
  max-width: 100% !important;
  object-fit: cover !important;
  object-position: center center !important;
}}
"""
    old_fit_pat = re.compile(r"/\* AURUM_DESKTOP_CARD_FIT_FIX \*/.*?(?=\n/\*|\Z)", re.DOTALL)
    if old_fit_pat.search(css):
        css = old_fit_pat.sub(card_fit_fix.strip(), css, count=1)
    else:
        css = css.rstrip() + "\n\n" + card_fit_fix

    blessings_marker = "/* AURUM_BLESSINGS_CARD_FIT */"
    blessings_fix = f"""{blessings_marker}
.app-shell > section,
.blessings-section,
.blessings-card,
.blessing-card,
.blessings-wrap {{
  width: 100% !important;
  max-width: 100% !important;
  margin-left: 0 !important;
  margin-right: 0 !important;
  box-sizing: border-box !important;
}}
"""
    if blessings_marker not in css:
        css = css.rstrip() + "\n\n" + blessings_fix

    card_shell_marker = "/* AURUM_INVITE_CARD_SHELL */"
    card_shell_fix = f"""{card_shell_marker}
@media (min-width: 640px) {{
  body {{
    background: #14080b !important;
    margin: 0 !important;
    padding: 0 !important;
    display: flex !important;
    justify-content: center !important;
  }}

  .app-shell {{
    width: 100% !important;
    max-width: 480px !important;
    margin: 0 auto !important;
    overflow-x: clip !important;
    box-shadow: 0 0 60px rgba(0, 0, 0, 0.5) !important;
  }}
}}
"""
    old_shell_pat = re.compile(r"/\* AURUM_INVITE_CARD_SHELL \*/.*?(?=\n/\*|\Z)", re.DOTALL)
    if old_shell_pat.search(css):
        css = old_shell_pat.sub(card_shell_fix.strip(), css, count=1)
    else:
        css = css.rstrip() + "\n\n" + card_shell_fix

    glow_fix_marker = "/* AURUM_WEDDING_CARD_CLEAN_BG */"
    glow_fix = f"""{glow_fix_marker}
.event-card.diya-glow-card,
.event-card[data-event-date="2027-02-09"] {{
  background: var(--card-white) !important;
  background-image: none !important;
  animation: none !important;
  box-shadow:
    0 14px 36px rgba(122, 12, 36, 0.14),
    inset 0 0 0 4px var(--card-white),
    inset 0 0 0 5.5px rgba(216, 27, 96, 0.35) !important;
}}
"""
    old_glow_pat = re.compile(r"/\* AURUM_WEDDING_CARD_CLEAN_BG \*/.*?(?=\n/\*|\Z)", re.DOTALL)
    if old_glow_pat.search(css):
        css = old_glow_pat.sub(glow_fix.strip(), css, count=1)
    else:
        css = css.rstrip() + "\n\n" + glow_fix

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
    if not js:
        return
    js = re.sub(
        r"const\s+RSVP_WHATSAPP_NUMBER\s*=\s*['\"][^'\"]*['\"]",
        f'const RSVP_WHATSAPP_NUMBER = "{CONTACT_PHONE_WA}"',
        js,
    )
    js = js.replace("#ShubhKiTripti", TARGET_HASHTAG).replace("#shubhkitripti", TARGET_HASHTAG)
    js = strip_and_replace_phones(js)
    js = re.sub(
        r"requestAnimationFrame\(\s*\(\)\s*=>\s*\{\s*gateOverlay\.classList\.add\('opened'\);\s*\}\s*\);",
        "setTimeout(() => {\n      gateOverlay.classList.add('opened');\n    }, 980);",
        js,
        flags=re.DOTALL,
    )
    path.write_text(js, encoding="utf-8")
    verify_script_syntax(path)


def fix_duplicate_wa_number_in_js() -> None:
    path = BASE / "script.js"
    js = backup_file(path)
    if not js:
        return
    js = re.sub(
        r"https://wa\.me/\d+\$\{RSVP_WHATSAPP_NUMBER\}",
        r"https://wa.me/${RSVP_WHATSAPP_NUMBER}",
        js,
    )
    js = strip_and_replace_phones(js)
    path.write_text(js, encoding="utf-8")
    verify_script_syntax(path)


def check_media_assets(banner_file: str) -> None:
    for name in (
        "song.mp3",
        banner_file,
        "Caricature.png",
        "Caricature.jpeg",
        "1.jpg",
        "1.jpeg",
        "2.jpg",
        "2.jpeg",
        "3.jpg",
        "3.jpeg",
        "15.jpg",
        "15.jpeg",
    ):
        p = BASE / name
        print(f"[check] {name}: {'FOUND' if p.exists() else 'MISSING'}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Safely patch wedding invite files.")
    parser.add_argument(
        "--base-url",
        default=DEFAULT_LIVE_URL,
        help=f"Live HTTPS base URL (default: {DEFAULT_LIVE_URL})",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    banner_file = detect_banner_file()
    patch_index_html(banner_file, args.base_url)
    patch_style_css()
    patch_script_js()
    fix_duplicate_wa_number_in_js()
    check_media_assets(banner_file)
    print("Safely updated index.html, style.css, and script.js")


if __name__ == "__main__":
    main()