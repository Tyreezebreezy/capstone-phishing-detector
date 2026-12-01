# Demo Guide

## In one paragraph

The Phishing Detector is a Python screening tool for emails and links. You paste a message or URL, or upload an `.eml` file, and it checks for warning signs such as password requests, misleading links and unusual URL formats. Each rule has a point value, the total sets the risk label, and the app lists which rules fired. Everything runs on your own computer.

## Three-minute demo

1. Start `PhishingDetector.exe` (or `python launch.py`).
2. URL tab: `https://example.org` scores 0. Explain that this is not proof it is legitimate.
3. URL tab: `http://192.0.2.10/login` scores 4: HTTP +1, IP address +2, `login` in the path +1.
4. Email tab: upload `samples/suspicious_email.eml` (score 10). Walk through each finding.
5. State the limits: no website visits, no SPF/DKIM/DMARC checks, no attachment scanning, no measured accuracy.
6. Close the console window.

The sample `.eml` files are in the repository, not in the Windows ZIP.

## Likely questions

| Question | Answer |
|---|---|
| Is this machine learning? | No. Fixed Python rules and fixed points. |
| Where did the weights come from? | We chose them. NIST and MITRE do not define them, and they have not been calibrated. |
| Does HTTPS mean safe? | No. Phishing sites can use HTTPS. |
| How do you know it works? | Tests and samples check the programmed behavior. That is not a measurement of real-world accuracy. |
| Is it a Gmail extension? | No. Input is entered by hand. |
| Does it use the internet? | Not for scanning. Submitted links are never opened or looked up. |
| Did you use AI? | Yes. See [development provenance](DEVELOPMENT_PROVENANCE.md). |
| What does it get wrong? | See the [known rule quirks](LIMITATIONS.md#known-rule-quirks). |

Rule-by-rule rationale and sources: [standards and methodology](PHISHING_STANDARDS_AND_METHODS.md).
