"""Real-browser check of the built executable, using the Microsoft Edge already on Windows.

    python packaging/browser_test.py <PhishingDetector.exe from the extracted ZIP> --out evidence

Saves screenshots to --out. With --record it also saves a paced walkthrough video
(needs `python -m playwright install ffmpeg`). Synthetic input only.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile
import time
from urllib.request import ProxyHandler, build_opener

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:8765"  # The default port, as a double-click would use.
PHISHY = "Urgent: enter your password at http://192.0.2.10/login"
DESKTOP = {"width": 1280, "height": 800}
MOBILE = {"width": 390, "height": 844}


def wait_for_app(server):
    opener = build_opener(ProxyHandler({}))
    for _ in range(100):
        assert server.poll() is None, "executable exited during startup (is port 8765 in use?)"
        try:
            opener.open(BASE, timeout=2).close()
            return
        except OSError:
            time.sleep(0.2)
    raise AssertionError("app did not answer on " + BASE)


def verdict(page, classification, score=None):
    expect(page.locator(".classification")).to_have_text(classification)
    if score is None:
        expect(page.locator(".score-block")).to_have_count(0)
    else:
        expect(page.locator(".score-block strong")).to_have_text(str(score))


def fits(page, label):
    wide = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert wide <= 0, f"{label}: page scrolls sideways by {wide}px"
    for button in page.locator("button:visible").all():
        button.scroll_into_view_if_needed()
        # The element at the button's centre must be the button itself, not something over it.
        assert button.evaluate("""b => { const r = b.getBoundingClientRect();
            return b.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2)); }"""), \
            f"{label}: '{button.inner_text()}' is covered"


def scan_url(page, value):
    page.click("#url-tab")
    page.fill("#url-input", value)
    page.click("#url-form button[type=submit]")


def check(page, samples, out, label, scratch):
    def shot(name):
        fits(page, f"{label} {name}")
        page.evaluate("window.scrollTo(0, 0)")
        page.screenshot(path=out / f"{label}-{name}.png", full_page=True, animations="disabled")

    errors, requests, executed = [], [], []
    page.on("console", lambda m: m.type == "error" and errors.append(m.text))
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: requests.append(r.url))
    page.on("dialog", lambda d: (executed.append(d.message), d.dismiss()))
    page.goto(BASE)
    expect(page).to_have_title("Phishing Detector")
    # CSS actually applied (without the stylesheet the header has no background).
    background = page.evaluate("getComputedStyle(document.querySelector('.page-header')).backgroundColor")
    assert background != "rgba(0, 0, 0, 0)", "stylesheet not applied"
    shot("01-url-scanner")

    scan_url(page, "https://example.org")
    verdict(page, "NO INDICATORS FOUND", 0)
    shot("02-url-no-indicators")
    scan_url(page, "http://example.org")
    verdict(page, "REVIEW RECOMMENDED", 1)
    scan_url(page, "http://192.0.2.10/login")
    verdict(page, "HIGH RISK", 4)
    expect(page.locator(".finding-list li")).to_have_count(3)
    shot("03-url-high-risk")
    scan_url(page, "javascript:alert(1)")
    verdict(page, "INVALID INPUT")
    shot("04-url-invalid")
    scan_url(page, "")
    expect(page.locator("#url-error")).to_have_text("Enter a URL to analyze.")

    page.click("#url-form .reset")
    expect(page.locator("#url-input")).to_have_value("")
    expect(page.locator("#url-error")).to_have_text("")
    expect(page.locator("#results")).to_be_hidden()

    # Loading state: hold the response long enough to look at it.
    held = []
    page.route("**/api/analyze-url", lambda route: held.append(route))
    scan_url(page, "https://example.org")
    expect(page.locator("#working-status")).to_have_text("Analyzing URL locally…")
    expect(page.locator("#url-form button[type=submit]")).to_be_disabled()
    held[0].continue_()
    verdict(page, "NO INDICATORS FOUND", 0)
    expect(page.locator("#url-form button[type=submit]")).to_be_enabled()
    page.unroute("**/api/analyze-url")

    page.click("#email-tab")
    shot("05-email-scanner")
    submit = "#email-form button[type=submit]"
    page.click(submit)
    expect(page.locator("#email-error")).to_have_text("Paste an email message or choose an .eml file.")
    page.fill("#email-input", "The meeting is tomorrow at noon.")
    page.click(submit)
    verdict(page, "NO INDICATORS FOUND", 0)
    page.fill("#email-input", PHISHY)
    page.click(submit)
    verdict(page, "HIGH RISK", 7)
    shot("06-email-pasted-high-risk")

    page.set_input_files("#email-file", samples / "normal_email.eml")
    page.click(submit)
    verdict(page, "NO INDICATORS FOUND", 0)  # The file wins over the pasted text.
    page.set_input_files("#email-file", samples / "suspicious_email.eml")
    page.click(submit)
    verdict(page, "HIGH RISK", 10)
    expect(page.locator(".result-meta")).to_contain_text("Urgent account verification required")
    expect(page.locator(".results > .result-section").first.locator("li")).to_have_count(4)
    shot("07-email-file-high-risk")

    page.click("#email-form .reset")
    expect(page.locator("#email-input")).to_have_value("")
    expect(page.locator("#email-file")).to_have_value("")
    expect(page.locator("#file-status")).to_have_text("No file selected")
    expect(page.locator("#results")).to_be_hidden()

    for name, content, message in (
            ("notes.txt", b"hello", "Choose a file with the .eml extension."),
            ("big.eml", b"a" * 2_000_001, "Email exceeds the 2 MB prototype limit.")):
        (scratch / name).write_bytes(content)
        page.set_input_files("#email-file", scratch / name)
        page.click(submit)
        expect(page.locator("#email-error")).to_have_text(message)
    page.click("#email-form .reset")

    markup = "<img src=x onerror=alert(1)><script>alert(2)</script>"
    (scratch / "markup.eml").write_text(f"Subject: {markup}\nFrom: a@example.org\n\nhello\n", encoding="utf-8")
    page.set_input_files("#email-file", scratch / "markup.eml")
    page.click(submit)
    expect(page.locator(".result-meta")).to_contain_text(markup)
    shot("08-html-shown-as-text")
    scan_url(page, "http://example.org/<script>alert(3)</script>")
    expect(page.locator(".checked-input")).to_contain_text("<script>")
    assert page.locator("#results script, #results img, #results a").count() == 0
    assert not executed, executed

    assert not errors, errors
    outside = [u for u in requests if not u.startswith(BASE + "/")]
    assert not outside, outside
    print(f"{label}: all browser checks passed ({len(requests)} requests, all to {BASE})")


def record(browser, samples, out):
    """The demo-guide walkthrough, paced for a viewer."""
    size = {"width": 1280, "height": 720}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as videos:
        context = browser.new_context(viewport=size, record_video_dir=videos, record_video_size=size)
        page = context.new_page()
        pause = page.wait_for_timeout
        page.goto(BASE)
        pause(5000)
        for value, hold in (("https://example.org", 9000), ("http://192.0.2.10/login", 14000),
                            ("javascript:alert(1)", 8000)):
            page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")
            pause(800)
            page.fill("#url-input", "")
            page.locator("#url-input").press_sequentially(value, delay=60)
            page.click("#url-form button[type=submit]")
            pause(hold)
        page.evaluate("window.scrollTo(0, 0)")
        page.click("#email-tab")
        pause(2000)
        page.set_input_files("#email-file", samples / "suspicious_email.eml")
        pause(2000)
        page.click("#email-form button[type=submit]")
        pause(10000)
        for _ in range(4):
            page.mouse.wheel(0, 220)
            pause(2000)
        page.locator("#email-form .reset").click()
        pause(3000)
        video = page.video
        context.close()
        video.save_as(out / "walkthrough.webm")
    print("Recorded", out / "walkthrough.webm")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("exe", type=Path)
    parser.add_argument("--out", type=Path, default=Path("evidence"))
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    exe = args.exe.resolve()
    samples = exe.parent / "samples"  # Proves the demo files ship with the download.
    assert (samples / "suspicious_email.eml").is_file(), f"no samples folder next to {exe}"
    args.out.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as scratch:
        server = subprocess.Popen([str(exe), "--no-browser"], cwd=scratch, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            wait_for_app(server)
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(channel="msedge")
                print("Browser: Microsoft Edge", browser.version)
                for label, viewport in (("desktop", DESKTOP), ("mobile", MOBILE)):
                    context = browser.new_context(viewport=viewport)
                    check(context.new_page(), samples, args.out, label, Path(scratch))
                    context.close()
                if args.record:
                    record(browser, samples, args.out)
                browser.close()
        finally:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(server.pid)], capture_output=True)
            server.wait(timeout=10)


if __name__ == "__main__":
    main()
