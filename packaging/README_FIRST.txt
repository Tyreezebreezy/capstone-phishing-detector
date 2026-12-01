PHISHING DETECTOR - Windows download
====================================

A local, rule-based screener for suspicious URLs and email text. Class project.
It is not antivirus software and does not give a verdict you can rely on alone.

RUN IT
  1. Extract the whole ZIP first (right-click > Extract All).
  2. Double-click PhishingDetector.exe.
  3. A black console window opens, then your web browser opens the app at
     http://127.0.0.1:8765. This address is your own computer, not a website.
     If the browser does not open, type that address in yourself.
  4. To stop: close the console window, or click it and press Ctrl+C.

The samples folder has two made-up emails to try on the Email Scanner tab.

You do not need to install Python. You do need a web browser. The first start
can take a few seconds because the program unpacks itself to a temporary folder.

Tested on: 64-bit Windows 11. Other Windows versions have not been tested.

WHAT IT DOES AND DOES NOT DO
  - Analysis happens on your computer. Nothing you paste is sent anywhere.
  - Links are never opened or looked up. Attachments are not analyzed.
  - The score is not a probability. "NO INDICATORS FOUND" does not mean safe.
  - Do not click links or open attachments from a message you are unsure about.
    Do not use other people's private email without permission.

WINDOWS WARNING ON FIRST RUN
  The program is not code-signed, so Windows SmartScreen or Smart App Control may
  warn about it or block it. Only run a copy you got from the team's repository,
  and check its hash first. Do not turn off your antivirus or Windows security
  settings to run it. If it is blocked, run the Python source instead (see the
  repository README) or tell the team.

CHECK THE FILE
  In PowerShell, inside the extracted folder:
      Get-FileHash .\PhishingDetector.exe -Algorithm SHA256
  The result must match the line in SHA256SUMS.txt (letter case does not matter).
  Compare it with the hash in the release notes as well.

PROBLEMS
  "Cannot start local server": another copy is probably already open. Use that
  one, or close its window and start again. If you cannot find the window, end
  PhishingDetector.exe in Task Manager. If a different program is using the
  port, run this in PowerShell inside the extracted folder:
      .\PhishingDetector.exe --port 8766
  To report an error, give your Windows version, the text in the console window,
  and a made-up example that reproduces it. Never send a real private email.

LICENSE.txt (MIT) covers this project.
PYTHON_LICENSE.txt covers the bundled Python runtime. The program was packaged
with PyInstaller (https://pyinstaller.org/en/stable/license.html).
