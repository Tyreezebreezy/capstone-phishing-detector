# Testing and Validation

## Run the complete suite

From the repository root on Windows:

```powershell
py -3 -m unittest discover -v
```

On macOS/Linux:

```bash
python3 -m unittest discover -v
```

`python -m unittest discover -v` also works when `python` selects Python 3.10+. The `TEST_WINDOWS.cmd` and `TEST_MAC_LINUX.sh` wrappers run the same test modules.

The suite contains **31 tests**: 20 in `test_detector.py` and 11 in `test_ui_server.py`. The engine tests construct their fixtures in memory. The integration tests start a temporary server on `127.0.0.1` with an operating-system-assigned port, make real loopback requests, and load `samples/suspicious_email.eml` for the upload case. Restricted environments must permit loopback sockets. No external analysis service or installed Python package is required.

## Existing automated coverage

| Area | Cases exercised |
|---|---|
| URL validation | Unsupported scheme, embedded whitespace, malformed port |
| URL rules | HTTP, numeric IP, user information, punycode, login path term |
| Classification | Score boundaries 0, 1–2, and 3+ |
| Email wording | Benign text, urgency, credential request, combined suspicious text |
| Email links | Extraction, deduplication, matching and misleading HTML anchor hosts |
| `.eml` parsing | Subject/sender, HTML body, 2 MB parser limit |
| HTTP integration | Interface route, URL/text/file analysis, invalid URL, empty email, unknown path |
| Port conflict | A second server cannot bind a port already in use |
| Local access checks | Rejection of foreign Host and supplied Origin headers |
| Frontend source guard | Presence of `textContent` and absence of `innerHTML` |

The frontend source guard is not a browser execution test. Automated coverage is selective: it does not exhaust every MIME structure, request-size boundary, UI interaction, or malformed input.

## Manual UI checklist

Start the platform launcher described in [teammate setup](../TEAMMATE_SETUP.md). Use synthetic inputs only.

1. Scan `https://example.org`: score 0, `NO INDICATORS FOUND`.
2. Scan `http://example.org`: score 1, `REVIEW RECOMMENDED`.
3. Scan `http://192.0.2.10/login`: score 4, `HIGH RISK`, three URL findings.
4. Paste `The meeting is tomorrow at noon.`: score 0.
5. Paste `Urgent: enter your password at http://192.0.2.10/login`: score 7 with one inspected URL.
6. Upload each fixture: `normal_email.eml` scores 0; `suspicious_email.eml` scores 10 and reports the HTML-link hostname mismatch. Check subject, sender, and URL details.
7. Scan `javascript:alert(1)`: `INVALID INPUT`. Submit blank forms and check validation messages.
8. Select a file and enter pasted text: confirm the file takes precedence. Reset and confirm both inputs, file selection, errors, and results clear.
9. Paste literal `<script>alert('demo')</script>` text and use it in a synthetic `.eml` subject: confirm no script executes and displayed metadata remains text.
10. Check wrong file extensions, files over 2,000,000 bytes, and desktop/narrow layouts for errors or overflow.

Record the browser, platform, cases run, and outcome in the pull request. The images in [`screenshots/`](../screenshots/) illustrate the interface; they are not a live test dashboard.

## Windows executable

`packaging/build_windows.ps1` runs the suite, builds the executable, runs `packaging/smoke_test.py` against it, then runs the same check again on the executable extracted from the ZIP into a folder with spaces in its path. The smoke test starts the `.exe` from an empty folder with no Python on `PATH` and checks the bundled UI files byte for byte, security headers, sample scores, finding reasons, error responses, Host and Origin rejection, loopback-only listening, the port-conflict message, and that the port is free after shutdown. See [Windows release](WINDOWS_RELEASE.md) for the manual release checks.

### Browser test

`packaging/browser_test.py` starts the extracted executable on the default port and drives it in the Microsoft Edge that ships with Windows, at 1280x800 and 390x844. It checks every case in the manual list above except the platform launchers, plus the loading state, covered buttons, sideways scrolling, console errors, and that the page requests nothing outside `127.0.0.1:8765`. It saves screenshots, and with `--record` a walkthrough video. After a build:

```powershell
.venv-build\Scripts\python.exe -m pip install -r packaging\requirements-test.txt
.venv-build\Scripts\python.exe -m playwright install ffmpeg
.venv-build\Scripts\python.exe packaging\browser_test.py "build\extracted zip test\PhishingDetector-Windows\PhishingDetector.exe" --out evidence --record
```

Close any running copy first. Playwright is a test-only dependency; the app still needs none.

## Continuous integration and platform scope

The [workflow](../.github/workflows/tests.yml) runs on every push and pull request, with read-only repository permission:

1. `python -m unittest discover -v` on Ubuntu with Python 3.10, 3.11, 3.12, and 3.13.
2. If those pass, a Windows job builds the executable with Python 3.14, runs both smoke tests and the browser test, and then runs the extracted app inside a clean Windows Server Core container that has no Python (`packaging/clean_windows_test.ps1`: interface files and sample scores over HTTP). It uploads two artifacts: the ZIP (`windows-zip-<commit>`) and the logs, screenshots and recording (`test-evidence-<commit>`). The run summary lists the commit and SHA-256 checksums. It does not create a release.

Check the [Actions results](https://github.com/Tyreezebreezy/capstone-phishing-detector/actions/workflows/tests.yml) for the exact commit under review. Artifacts expire (90 days by default) and downloading them needs a GitHub sign-in. The container has no desktop or browser, so it does not replace trying the download on a classmate's PC. Opening the browser automatically, Ctrl+C, closing the window, and the macOS and Linux launchers are not covered by CI.

## Verification record: 2026-12-01

Windows 11 x64, app code as of commit `3df245b`. Update this table when the executable is rebuilt for a release.

| Check | Result |
|---|---|
| Automated suite and Windows job on GitHub Actions | Passed |
| Browser test in Microsoft Edge 158 and Google Chrome 158 | Passed, desktop and phone widths |
| Closing the window, in Windows Terminal and in the classic console | App stopped, port freed, temporary folder removed |
| Second copy on the same port | Stayed open waiting for Enter; `--port 8766` served the app |
| Source fallback (`launch.py`) on Python 3.14 and 3.10 | Page and URL scan worked |
| Clean Windows Server 2025 container with no Python (GitHub Actions) | Passed |
| **Windows desktop PC without Python** | **Not yet tested** |
| **Downloaded copy: SmartScreen or Smart App Control behavior** | **Not yet tested** |
| Firefox, screen reader, Windows versions other than 11, macOS or Linux launchers | Not tested |

The published [v1.0.0 release](https://github.com/Tyreezebreezy/capstone-phishing-detector/releases/tag/v1.0.0) (built from `269d3c4`) was downloaded back, matched its SHA-256 (`012edc0d…6302`), and passed the smoke test and the Edge browser test.

## What tests do not prove

Unit and integration tests check selected expected behavior. They do not establish real-world phishing accuracy, precision, recall, false-positive or false-negative rates, adversarial robustness, production-scale performance, or fitness as a security control. Such claims require a labeled dataset and a separate evaluation protocol.
