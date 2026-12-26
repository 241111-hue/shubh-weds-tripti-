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

EVENT_IMAGE_MAP = {
    "2027-02-02": "Sunderkand.jpeg",
    "2027-02-05": "Sagan ceremony.jpeg",
    "2027-02-08": "Mehendi.jpeg",
    "2027-02-09": "Wedding.jpeg",
}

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
        r"https?://(?:wa\.me|api\.whatsapp\.com/send\?phone=)(?:\d+(?=\$\{)|(?:\d*/?)+)",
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


def patch_event_images(html: str) -> str:
    for date_attr, img_name in EVENT_IMAGE_MAP.items():
        card_pat = re.compile(
            rf'(<div class="event-card[^"]*"[^>]*data-event-date="{re.escape(date_attr)}"[^>]*>.*?<img\s+src=")[^"]+(")',
            re.DOTALL | re.IGNORECASE,
        )
        html = card_pat.sub(rf"\g<1>{img_name}\2", html, count=1)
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
    html = fix_onwards_in_timing(html)
    html = fix_broken_bhaat_div(html)
    html = polish_photo_caption(html)
    html = apply_card_timing_tweaks(html)
    html = patch_event_images(html)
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