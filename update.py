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
WEB_APP_URL = "https://script.google.com/macros/s/AKfycbyaT1HcszfFzXjSMAsrvtgzkojydWVlt-s6l965M4sHcR3c_igPZLA8Tr_OGCbXPWN5/exec"
CONTACT_PHONE_DISPLAY = "+91 99108 88417"
CONTACT_PHONE_WA = "919910888417"
INSTAGRAM_URL = "https://www.instagram.com/triptikeshubhdin?dmpr=d29lbzRwNjBmejd2"
TARGET_HASHTAG = "#triptikeshubhdin"
TARGET_VENUE = "The Aurum, Raj Nagar Extension"
PHOTO_CAPTION = "Shubh &amp; Tripti • Forever Begins"

DEFAULT_BLESSINGS_JS = """const DEFAULT_BLESSINGS = [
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
    ];"""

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

WEDDING_BOX_HTML = """<div class="wedding-sub-timings">
  <div><strong>SEHRABANDI:</strong> 2:00 PM</div>
  <div><strong>GHUDCHADHI:</strong> 3:00 PM</div>
  <div><strong>ASSEMBLY AT VENUE:</strong> 4:00 PM</div>
  <div><strong>PHERE:</strong> 5:00 PM</div>
  <div><strong>DRINKS &amp; DINNER:</strong> 8:00 PM ONWARDS</div>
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


def build_event_image_map() -> dict[str, str]:
    mehendi_img = detect_image_file("Mehendi", ".jpeg")
    return {
        "2027-02-02": detect_image_file("Sunderkand", ".jpeg"),
        "2027-02-05": detect_image_file("Sagan ceremony", ".jpeg"),
        "2027-02-07": mehendi_img,
        "2027-02-08": mehendi_img,
        "2027-02-09": detect_image_file("Wedding", ".jpeg"),
    }


def read_and_optional_backup(path: Path, make_backup: bool) -> str:
    if not path.exists():
        return ""
    content = path.read_text(encoding="utf-8", errors="ignore")
    if make_backup:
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
        r"https?://(?:wa\.me|api\.whatsapp\.com/send\?phone=)(?:\d+(?=\$\{)|(?:\d+/?)+)",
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
    return html


def fix_broken_bhaat_div(html: str) -> str:
    html = re.sub(
        r'(<div class="event-card[^"]*"[^>]*data-event-date="2027-02-08"[^>]*>\s*<div class="timeline-node">❖)(\s*<h3 class="event-script">)',
        r"\1</div>\2",
        html,
        count=1,
        flags=re.IGNORECASE | re.DOTALL,
    )
    return html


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
        body = remove_divs_by_class_within(body, "wedding-sub-timings")
        if date_attr != "2027-02-09":
            body = re.sub(r'<p class="event-time">.*?</p>\s*', "", body, flags=re.DOTALL | re.IGNORECASE)
        indented = "\n\n          " + box_html.replace("\n", "\n          ") + "\n\n          "
        if date_attr == "2027-02-09":
            day_pat = re.compile(r'(<p class="event-time">.*?</p>)', re.DOTALL | re.IGNORECASE)
            if day_pat.search(body):
                body = day_pat.sub(rf"\1{indented}", body, count=1)
                return f"{open_tag}{body}{venue_tag}"
        date_pat = re.compile(r'(<p class="event-date">.*?</p>)', re.DOTALL | re.IGNORECASE)
        if date_pat.search(body):
            body = date_pat.sub(rf"\1{indented}", body, count=1)
        else:
            body = indented + body
        return f"{open_tag}{body}{venue_tag}"

    return card_pat.sub(_patch_card, html, count=1)


def apply_card_timing_tweaks(html: str) -> str:
    html = _replace_card_timing_with_box(html, "2027-02-02", SUNDERKAND_BOX_HTML)
    html = _replace_card_timing_with_box(html, "2027-02-05", SAGAN_BOX_HTML)
    html = _replace_card_timing_with_box(html, "2027-02-09", WEDDING_BOX_HTML)
    return html


def patch_event_images(html: str, event_image_map: dict[str, str]) -> str:
    for date_attr, img_name in event_image_map.items():
        card_pat = re.compile(
            rf'(<div class="event-card[^"]*"[^>]*data-event-date="{re.escape(date_attr)}"[^>]*>.*?<img\s+src=")[^"]+(")',
            re.DOTALL | re.IGNORECASE,
        )
        html = card_pat.sub(rf"\g<1>{img_name}\2", html, count=1)
    return html


def strip_wall_eyebrow_and_empty_prompt(html: str) -> str:
    html = re.sub(
        r'\s*<span[^>]*class=["\'][^"\']*\bwall-eyebrow\b[^"\']*["\'][^>]*>.*?</span>',
        "",
        html,
        flags=re.DOTALL | re.IGNORECASE,
    )
    html = re.sub(
        r'\s*<p[^>]*class=["\'][^"\']*\bashirwad-empty\b[^"\']*["\'][^>]*>.*?</p>',
        "",
        html,
        flags=re.DOTALL | re.IGNORECASE,
    )
    return html


def ensure_ashirwad_wall_preserved(html: str) -> str:
    wall_html = """
        <!-- ROYAL ASHIRWAD WALL (GROOM SIDE) -->
        <div class="ashirwad-wall-card luxury-border sheen-card" id="ashirwadWallCard">
          <span class="wall-corner tl" aria-hidden="true"></span>
          <span class="wall-corner tr" aria-hidden="true"></span>
          <span class="wall-corner bl" aria-hidden="true"></span>
          <span class="wall-corner br" aria-hidden="true"></span>

          <h3 class="event-script wall-heading">Royal Ashirwad Wall</h3>
          <p class="invite-subtext wall-subtext">Leave your blessings &amp; wishes for Shubh &amp; Tripti</p>
          <div class="wall-divider" aria-hidden="true">✦ ❖ ✦</div>

          <form id="ashirwadForm" class="ashirwad-form">
            <div class="wall-input-row">
              <input type="text" id="wishName" name="name" placeholder="Your Name *" required maxlength="80" />
              <input type="text" id="wishRelation" name="relation" placeholder="Relation / City (e.g. Uncle, Delhi)" maxlength="60" />
            </div>
            <textarea id="wishMessage" name="message" placeholder="Write your blessings..." required rows="3" maxlength="400"></textarea>
            <button type="submit" class="royal-action-btn wall-submit-btn" id="wishSubmitBtn">✨ Send Blessings</button>
          </form>

          <div id="ashirwadStatus" class="ashirwad-status" role="status" aria-live="polite"></div>

          <div class="wall-feed-header">
            <span class="wall-feed-title">BLESSINGS FEED</span>
            <span id="ashirwadCountBadge" class="wall-count-badge">0 Blessings</span>
          </div>

          <div id="ashirwadList" class="ashirwad-list"></div>
        </div>
""".strip()
    if 'id="ashirwadWallCard"' in html:
        return strip_wall_eyebrow_and_empty_prompt(html)
    target = "</div>\n\n      </div>\n    </section>"
    if target in html:
        return html.replace(target, f"</div>\n\n        {wall_html}\n\n      </div>\n    </section>", 1)
    return html


def ensure_event_filter_banner(html: str) -> str:
    if 'id="eventFilterBanner"' in html:
        return re.sub(
            r'\s*<button[^>]*id=["\']showAllEventsBtn["\'][^>]*>.*?</button>',
            "",
            html,
            flags=re.DOTALL | re.IGNORECASE,
        )
    banner_html = """
      <div id="eventFilterBanner" style="display:none; text-align:center; margin:0 auto 18px; max-width:420px; padding:12px 14px; border-radius:12px; border:1px solid rgba(217,119,6,0.5); background:rgba(255,253,245,0.92);">
        <p id="eventFilterLabel" style="margin:0; font-family:'Montserrat',sans-serif; font-size:11px; font-weight:700; letter-spacing:1px; color:#6e1423;"></p>
      </div>
""".strip()
    target = '<div class="events-timeline-wrap">'
    if target in html:
        return html.replace(target, banner_html + "\n\n      " + target, 1)
    return html


def patch_index_html(banner_file: str, base_url: str, make_backup: bool) -> None:
    path = BASE / "index.html"
    html = read_and_optional_backup(path, make_backup)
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
  <meta name="description" content="Together with Sachdeva Family, celebrate Shubh &amp; Tripti on 9 February 2027 at {TARGET_VENUE}, Ghaziabad. {TARGET_HASHTAG}" />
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
    html = fix_onwards_in_timing(html)
    html = fix_broken_bhaat_div(html)
    html = polish_photo_caption(html)
    html = apply_card_timing_tweaks(html)
    html = patch_event_images(html, build_event_image_map())
    html = ensure_event_filter_banner(html)
    html = ensure_ashirwad_wall_preserved(html)
    html = strip_and_replace_phones(html)
    path.write_text(html, encoding="utf-8")


def patch_style_css(make_backup: bool) -> None:
    path = BASE / "style.css"
    css = read_and_optional_backup(path, make_backup)
    if not css:
        return

    box_marker = "/* AURUM_EVENT_BOX_CONSISTENCY */"
    box_fix = f"""{box_marker}
.event-details-box,
.event-meta-box {{
  margin: 10px 0 18px;
  padding: 12px 14px;
  background: rgba(217, 119, 6, 0.11);
  border: 1px solid rgba(217, 119, 6, 0.45);
  border-radius: 12px;
  font-family: 'Montserrat', sans-serif;
  font-size: 11px;
  line-height: 1.9;
  letter-spacing: 1px;
  color: var(--text-dark);
  text-align: center;
}}

.event-details-box p,
.event-meta-box p {{
  margin: 0;
}}

.event-details-box strong,
.event-meta-box strong {{
  color: var(--maroon);
  font-weight: 700;
}}

.city-journey,
.city-journey .city-badge,
.city-journey.luxury-border {{
  background: transparent !important;
  background-color: transparent !important;
  border: none !important;
  box-shadow: none !important;
}}

.city-journey::before,
.city-journey::after,
.city-journey .city-badge::before,
.city-journey .city-badge::after {{
  content: none !important;
  display: none !important;
}}
"""
    old_box_pat = re.compile(r"/\* AURUM_EVENT_BOX_CONSISTENCY \*/.*?(?=\n/\*|\Z)", re.DOTALL)
    if old_box_pat.search(css):
        css = old_box_pat.sub(box_fix.strip(), css, count=1)
    else:
        css = css.rstrip() + "\n\n" + box_fix

    wall_marker = "/* AURUM_ASHIRWAD_WALL_CSS */"
    wall_css = f"""{wall_marker}
.ashirwad-wall-card {{
  position: relative;
  margin-top: 26px;
  padding: 28px 18px 24px;
  border-radius: 18px;
  background:
    radial-gradient(circle at top, rgba(251, 191, 36, 0.16), transparent 55%),
    linear-gradient(180deg, #fffdfd 0%, #fff5f8 100%);
  text-align: center;
  overflow: hidden;
}}

.ashirwad-wall-card > *:not(.wall-corner) {{
  position: relative;
  z-index: 1;
}}

.wall-corner {{
  position: absolute;
  width: 16px;
  height: 16px;
  border-color: var(--gold);
  border-style: solid;
  pointer-events: none;
  opacity: 0.85;
}}
.wall-corner.tl {{ top: 10px; left: 10px; border-width: 2px 0 0 2px; }}
.wall-corner.tr {{ top: 10px; right: 10px; border-width: 2px 2px 0 0; }}
.wall-corner.bl {{ bottom: 10px; left: 10px; border-width: 0 0 2px 2px; }}
.wall-corner.br {{ bottom: 10px; right: 10px; border-width: 0 2px 2px 0; }}

.wall-eyebrow {{
  display: none !important;
}}

.wall-heading {{
  margin-bottom: 4px;
}}

.wall-subtext {{
  margin-bottom: 10px;
  font-size: 15px;
}}

.wall-divider {{
  color: var(--gold);
  font-size: 12px;
  letter-spacing: 4px;
  margin-bottom: 14px;
}}

.ashirwad-form {{
  display: flex;
  flex-direction: column;
  gap: 10px;
}}

.wall-input-row {{
  display: grid;
  grid-template-columns: 1fr;
  gap: 10px;
}}

.ashirwad-form input,
.ashirwad-form textarea {{
  width: 100%;
  padding: 12px 14px;
  border-radius: 12px;
  border: 1.2px solid rgba(217, 119, 6, 0.45);
  background: rgba(255, 255, 255, 0.94);
  font-family: 'Montserrat', sans-serif;
  font-size: 12px;
  color: var(--text-dark);
  box-sizing: border-box;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}}

.ashirwad-form input:focus,
.ashirwad-form textarea:focus {{
  outline: none;
  border-color: var(--rani-pink);
  box-shadow: 0 0 0 3px rgba(216, 27, 96, 0.12);
}}

.wall-submit-btn {{
  width: 100%;
  border-radius: 12px;
  padding: 13px 18px;
  margin-top: 2px;
}}

.ashirwad-status {{
  margin-top: 10px;
  font-family: 'Montserrat', sans-serif;
  font-size: 11px;
  font-weight: 600;
  color: var(--emerald);
  min-height: 16px;
}}

.ashirwad-status:empty {{
  display: none;
}}

.wall-feed-header {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 14px;
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(217, 119, 6, 0.28);
}}

.wall-feed-title {{
  font-family: 'Montserrat', sans-serif;
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 1.4px;
  color: var(--maroon);
}}

.wall-count-badge {{
  font-family: 'Montserrat', sans-serif;
  font-size: 10px;
  font-weight: 700;
  color: var(--maroon);
  background: rgba(251, 191, 36, 0.24);
  border: 1px solid rgba(217, 119, 6, 0.45);
  padding: 3px 9px;
  border-radius: 999px;
}}

.ashirwad-list {{
  margin-top: 12px;
  display: flex;
  flex-direction: column;
  gap: 11px;
  text-align: left;
  max-height: 360px;
  overflow-y: auto;
  padding-right: 2px;
}}

.ashirwad-item {{
  position: relative;
  padding: 13px 15px 13px 17px;
  border-radius: 13px;
  background: linear-gradient(135deg, #ffffff 0%, #fff7f9 100%);
  border: 1px solid rgba(217, 119, 6, 0.36);
  border-left: 4px solid var(--maroon);
  box-shadow: 0 6px 16px rgba(122, 12, 36, 0.06);
}}

.ashirwad-meta {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  font-family: 'Montserrat', sans-serif;
  font-size: 11.5px;
  color: var(--maroon);
  margin-bottom: 5px;
}}

.ashirwad-relation {{
  font-size: 10px;
  font-weight: 600;
  color: var(--emerald);
  background: rgba(15, 107, 74, 0.09);
  padding: 2px 8px;
  border-radius: 999px;
}}

.ashirwad-msg {{
  margin: 0;
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: 16px;
  font-style: italic;
  line-height: 1.45;
  color: var(--text-dark);
}}

.ashirwad-empty {{
  font-family: 'Montserrat', sans-serif;
  font-size: 11.5px;
  opacity: 0.8;
  text-align: center;
  padding: 12px;
}}
"""
    old_wall_pat = re.compile(r"/\* AURUM_ASHIRWAD_WALL_CSS \*/.*?(?=\n/\*|\Z)", re.DOTALL)
    if old_wall_pat.search(css):
        css = old_wall_pat.sub(wall_css.strip(), css, count=1)
    else:
        css = css.rstrip() + "\n\n" + wall_css

    path.write_text(css, encoding="utf-8")


def verify_script_syntax(path: Path) -> None:
    node = shutil.which("node")
    if not node:
        return
    res = subprocess.run([node, "--check", str(path)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"script.js syntax check failed:\n{res.stderr.strip()}")


def patch_script_js(make_backup: bool) -> None:
    path = BASE / "script.js"
    js = read_and_optional_backup(path, make_backup)
    if not js:
        return
    js = re.sub(
        r"const\s+RSVP_WHATSAPP_NUMBER\s*=\s*['\"][^'\"]*['\"]",
        f'const RSVP_WHATSAPP_NUMBER = "{CONTACT_PHONE_WA}"',
        js,
    )
    js = re.sub(
        r"(const\s+SHEET1_WEB_APP_URL\s*=\s*)['\"][^'\"]*['\"]",
        rf'\1"{WEB_APP_URL}"',
        js,
    )
    js = re.sub(
        r"\s*document\.getElementById\(['\"]showAllEventsBtn['\"]\)\?\.addEventListener\([\s\S]*?\n\s*\}\);\s*",
        "\n",
        js,
    )
    event_block = """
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
"""
    event_pat = re.compile(
        r"\s*/\* AURUM_EVENT_FILTER_START \*/.*?/\* AURUM_EVENT_FILTER_END \*/",
        re.DOTALL,
    )
    if event_pat.search(js):
        js = event_pat.sub(lambda _: event_block.rstrip(), js, count=1)
    else:
        anchor = "/* ================= 0B. PERSONALIZED ?guest= LINK GREETING ================= */"
        if anchor in js:
            js = js.replace(anchor, anchor + "\n" + event_block, 1)

    if re.search(r"const\s+DEFAULT_BLESSINGS\s*=\s*\[[\s\S]*?\];", js):
        js = re.sub(
            r"const\s+DEFAULT_BLESSINGS\s*=\s*\[[\s\S]*?\];",
            DEFAULT_BLESSINGS_JS,
            js,
            count=1,
        )
    elif "const LOCAL_STORAGE_KEY =" in js:
        js = re.sub(
            r'(const\s+LOCAL_STORAGE_KEY\s*=\s*["\'][^"\']*["\'];)',
            rf"\1\n      {DEFAULT_BLESSINGS_JS}",
            js,
            count=1,
        )

    js = re.sub(
        r"(\[\s*\.\.\.\(Array\.isArray\(remoteWishes\)\s*\?\s*remoteWishes\s*:\s*\[\]\s*\),\s*\.\.\.localWishes)(\s*\])",
        r"\1, ...DEFAULT_BLESSINGS\2",
        js,
        count=1,
    )
    js = re.sub(
        r'listEl\.innerHTML\s*=\s*`[^`]*Be the first to share[^`]*`;',
        'listEl.innerHTML = "";',
        js,
    )
    js = js.replace(
        "Showing featured blessings (Offline / Sheet access check needed)",
        "",
    )
    js = js.replace("#ShubhKiTripti", TARGET_HASHTAG).replace("#shubhkitripti", TARGET_HASHTAG)
    js = strip_and_replace_phones(js)
    path.write_text(js, encoding="utf-8")
    verify_script_syntax(path)


def check_media_assets(banner_file: str) -> None:
    for name in (
        "song.mp3",
        banner_file,
        "Caricature.jpeg",
        "Gate.jpeg",
        "Open.jpeg",
        "1.jpeg",
        "Sunderkand.jpeg",
        "Sagan ceremony.jpeg",
        "Mehendi.jpeg",
        "Wedding.jpeg",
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
    parser.add_argument(
        "--no-backup",
        action="store_true",
        help="Skip creating .bak_* files",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    make_backup = not args.no_backup
    banner_file = detect_banner_file()
    patch_index_html(banner_file, args.base_url, make_backup)
    patch_style_css(make_backup)
    patch_script_js(make_backup)
    check_media_assets(banner_file)
    print("Safely updated index.html, style.css, and script.js")


if __name__ == "__main__":
    main()