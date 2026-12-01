## Phishing Detector v1.0.0 (Windows)

Download the ZIP, extract it, and double-click `PhishingDetector.exe`. No Python installation is needed. Your browser opens the app on your own computer; close the console window to stop it.

- Windows executable of the existing local detector
- Includes two made-up emails in the `samples` folder for demonstrations
- Refreshed interface; "no indicators" and invalid input are now shown as neutral, not green or red
- Fixed: on Windows a second copy could silently share the same port
- Detection rules, weights and labels are unchanged

**Limitations:** rule-based class prototype, not a security verdict. The executable is unsigned and Windows may warn about it. Tested on 64-bit Windows 11 only, in Microsoft Edge and Google Chrome.

**SHA-256 of the ZIP:** _add the hash of the uploaded file before publishing_
