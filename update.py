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
        r"https?://(?:wa\.me|api\.whatsapp\.com/send\?phone=)\d*",
        f"https://wa.me/{CONTACT_PHONE_WA}",
        text,
    )
    text = re.sub(r"tel:\+?[\d\s\-]{7,16}", f"tel:{CONTACT_PHONE_WA}", text)
    return text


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
    # Remove Our Story section & its preceding lotus divider
    html = re.sub(
        r'(?:\s*<div class="lotus-divider"[^>]*>.*?</div>)?\s*<!--[^>]*OUR STORY[^>]*-->\s*<section[^>]*class=["\'][^"\']*story-section[^"\']*["\'][^>]*>.*?</section>',
        "",
        html,
        flags=re.DOTALL | re.IGNORECASE,
    )
    # Remove Royal Shagun Envelope / Lifafa block
    html = re.sub(
        r'\s*<div class="shagun-lifafa-section"[^>]*>.*?</div>\s*(?=<div class="aashirwad-wall-box")',
        "\n\n        ",
        html,
        flags=re.DOTALL | re.IGNORECASE,
    )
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
  <meta name="description" content="Together with Grover Family, celebrate Shubh &amp; Tripti on 9 February 2027 at The Aurum, Ghaziabad. {TARGET_HASHTAG}" />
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
        html.replace("Sachdeva &amp; Grover Family", "Grover Family")
        .replace("Sachdeva & Grover Family", "Grover Family")
        .replace("Grover Family &bull; Sachdeva Family", "Grover Family")
    )

    # Requested updates:
    # 1. Warmest Invitation By & Lifafa blessing text: Grover Family -> Sachdeva Family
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

    # 2. Paath date -> 2 FEBRUARY 2027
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

    # 3. Sagan Ceremony time & venue
    html = re.sub(
        r'(<div class="event-card[^"]*"[^>]*data-event-date="2027-02-05"[^>]*>.*?<p class="event-time">).*?(</p>)',
        r"\g<1>5:30 PM ONWARDS &bull; DINNER 8:00 PM ONWARDS\2",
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

    # 4. Bhaat & Mehendi date -> 7 FEBRUARY 2027
    html = re.sub(
        r'(<div class="event-card[^"]*"[^>]*data-event-date="2027-02-07"[^>]*>.*?<p class="event-date">).*?(</p>)',
        r"\g<1>7 FEBRUARY 2027\2",
        html,
        count=1,
        flags=re.DOTALL,
    )

    # 5. Haldi, Ghadoli & Dholki date -> 8 FEBRUARY 2027
    html = re.sub(
        r'(<div class="event-card[^"]*"[^>]*data-event-date="2027-02-08"[^>]*>.*?<p class="event-date">).*?(</p>)',
        r"\g<1>8 FEBRUARY 2027\2",
        html,
        count=1,
        flags=re.DOTALL,
    )

    # 6. Wedding timings -> Sehrabandi 2:00 PM, Ghudchadhi 3:00 PM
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

    # 7. Caricature image (keep same name/path, auto-detect actual extension if present)
    caricature_file = detect_image_file("Caricature", ".png")
    html = re.sub(
        r'(<div class="caricature-frame">\s*<img\s+src=")[^"]+(")',
        rf"\g<1>{caricature_file}\2",
        html,
        count=1,
        flags=re.DOTALL,
    )

    # 8. 4-pic carousel -> 1, 2, 3, 15 (auto-detect actual extension if present)
    carousel_stems = ("1", "2", "3", "15")
    carousel_match = re.search(
        r'(<div class="carousel-track" id="carouselTrack">)(.*?)(</div>\s*</div>\s*<div class="carousel-dots")',
        html,
        flags=re.DOTALL,
    )
    if carousel_match:
        track_inner = carousel_match.group(2)
        slide_matches = list(re.finditer(r'(<div class="photo-slide"[^>]*>.*?<img\s+src=")[^"]+(")', track_inner, flags=re.DOTALL))
        if len(slide_matches) == 4:
            rebuilt = []
            last_end = 0
            for idx, m in enumerate(slide_matches):
                stem = carousel_stems[idx]
                actual_file = detect_image_file(stem, ".jpg")
                rebuilt.append(track_inner[last_end:m.start(1)])
                rebuilt.append(f"{m.group(1)}{actual_file}{m.group(2)}")
                last_end = m.end(0)
            rebuilt.append(track_inner[last_end:])
            html = (
                html[:carousel_match.start(2)]
                + "".join(rebuilt)
                + html[carousel_match.end(2):]
            )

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
    check_media_assets(banner_file)
    print("Safely updated index.html, style.css, and script.js")


if __name__ == "__main__":
    main()