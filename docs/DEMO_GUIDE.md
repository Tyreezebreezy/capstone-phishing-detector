# Demo Guide

Everything here uses made-up input. The expected results are what the fixed rules produce; they are not accuracy claims.

## One-minute explanation

Our project is a Python phishing screener. You paste a URL or an email, or upload an `.eml` file, in a browser page that runs on your own computer. It checks for specific warning signs, adds a preset number of points for each one, and shows a risk label with the reasons. It does not visit submitted links, and it cannot prove that something is or is not phishing.

**Technology:** the detection rules are plain Python (standard library only). A small local web server on `127.0.0.1` gives them an HTML, CSS and JavaScript interface. PyInstaller packages Python, the server and the interface into one Windows executable. No AI model runs when you use it.

## Before the presentation

1. Get the Windows ZIP (until a release exists: the `windows-zip-…` artifact of the latest [Actions run](https://github.com/Tyreezebreezy/capstone-phishing-detector/actions/workflows/tests.yml), which needs a GitHub sign-in).
2. **Extract the whole ZIP** (right-click → Extract All). The `samples` folder is inside it.
3. Run it once on the presentation computer. The EXE is unsigned, so Windows may warn or block it; find that out before the day, and do not turn off security tools.
4. Copy this repository's [`demo/`](demo/) folder somewhere that works without internet.

## Walkthrough (2–3 minutes)

| Step | Do this | Expected | Say |
|---|---|---|---|
| 1. Launch | Double-click `PhishingDetector.exe` | A console window, then the browser at `http://127.0.0.1:8765` | "This address is my own computer, not a website." |
| 2. Normal URL | URL tab: `https://example.org` | **NO INDICATORS FOUND**, score **0** | "No rule matched. That does not mean it is safe." |
| 3. Suspicious URL | `http://192.0.2.10/login` | **HIGH RISK**, score **4** | "HTTP +1, numeric IP address +2, `login` in the path +1." |
| 4. Bad input | `javascript:alert(1)` | **INVALID INPUT**, no score | "It is rejected as text. Nothing runs and nothing is opened." |
| 5. Email | Email tab: choose `samples\suspicious_email.eml`, then **Analyze Email** | **HIGH RISK**, score **10** | "Urgency +1, asks for a password +2, link text and destination differ +3, riskiest embedded URL +4." |
| 6. Reset | **Reset** | Inputs, file and results clear | |
| 7. Close | Say the limits, then close the console window | The app stops | "No sender authentication, no attachment scanning, no measured accuracy." |

If asked for more: `http://example.org` scores 1 (**REVIEW RECOMMENDED**), and `samples\normal_email.eml` scores 0.

## If something goes wrong

| Problem | Do this |
|---|---|
| "Cannot start local server" | A copy is already running: use it or close its window. If you cannot find it, end `PhishingDetector.exe` in Task Manager. If another program uses the port, run `.\PhishingDetector.exe --port 8766`. |
| Browser does not open | Type `http://127.0.0.1:8765` into it. |
| Windows blocks the EXE | Run the source: `py -3 launch.py` from the repository (needs Python 3.10+). |
| No browser | Command line, from the repository: `py -3 phishing_detector.py --url "http://192.0.2.10/login"` and `py -3 phishing_detector.py --email samples\suspicious_email.eml` |
| Nothing runs | Show the recording and screenshots below. **Say that they are recorded, not live.** |

## Recording and screenshots (fallback)

Captured automatically by `packaging/browser_test.py` from an executable built from commit `5d64f72` (the app code is unchanged since), in Microsoft Edge. They show the page only, without the browser's address bar, and the recording has no sound.

[**Walkthrough recording**](demo/walkthrough.mp4) (69 seconds): 0:00 open · 0:07 normal URL · 0:18 suspicious URL · 0:35 invalid input · 0:45 suspicious email · 1:05 reset.

**1. URL scanner**

![URL scanner](demo/1-url-scanner.png)

**2. `https://example.org`: score 0**

![Normal URL, no indicators found](demo/2-normal-url-score-0.png)

**3. `http://192.0.2.10/login`: score 4**

![Suspicious URL, high risk](demo/3-suspicious-url-score-4.png)

**4. `javascript:alert(1)`: invalid input**

![Invalid input](demo/4-invalid-input.png)

**5. Email scanner**

![Email scanner](demo/5-email-scanner.png)

**6. `samples\suspicious_email.eml`: score 10**

![Suspicious email, high risk](demo/6-suspicious-email-score-10.png)

## Where the scoring comes from

**The point values are our own.** Stronger clues get more points (a link that hides its destination: 3) and weak ones get fewer (plain HTTP: 1). A total of 1–2 means review, 3 or more means high risk. They have not been calibrated against data.

- NIST and FTC phishing guidance and MITRE ATT&CK T1566 describe the warning signs. They do not define our weights.
- The email and URL RFCs define the formats we parse. OWASP guidance informed showing input as plain text.
- SpamAssassin is a comparison for rule-based scoring; its weights are machine-optimized, ours are hand-picked.
- We claim no NIST certification and no proven accuracy.

Details and links: [standards and methodology](PHISHING_STANDARDS_AND_METHODS.md). One-page diagrams: [system architecture](SYSTEM_ARCHITECTURE.md).

## Five questions to expect

**How does it work?** The browser page sends your input to a Python program on the same computer. It parses the URL or email, applies each rule, adds the points and returns the label with reasons.

**What are the rules?** URL: HTTP +1, user information before `@` +2, numeric IP address +2, punycode name +1, login or verification word in the path +1. Email: urgency wording +1, request for sensitive information +2, link text naming a different host than the link +3, plus the highest score among the links in the message.

**Where do the point values come from?** We chose them, as described above.

**How did you test it?** 31 unit and integration tests run on Python 3.10–3.13 on every push and pull request. A Windows job then builds the executable, checks its answers over HTTP, drives the interface in Microsoft Edge, and saves the logs and screenshots. See [testing](TESTING.md). This shows the program does what we wrote, not how often it is right about real phishing.

**What are the limitations?** No website visits or reputation lookups, no SPF/DKIM/DMARC checks, no attachment scanning, fixed English phrases, unsigned executable, no measured false-positive or false-negative rate. See [limitations](LIMITATIONS.md), including [known rule quirks](LIMITATIONS.md#known-rule-quirks). We would next test against labeled examples and tune the weights.

Also likely: **Did you use AI?** Yes, to help develop it; see [development provenance](DEVELOPMENT_PROVENANCE.md). The detector itself uses fixed rules.
