# Teammate Setup

## Easiest option: Windows download

No Python needed. Download the ZIP from the [latest release](https://github.com/Tyreezebreezy/capstone-phishing-detector/releases/latest), extract it, and double-click `PhishingDetector.exe`. `README_FIRST.txt` inside the ZIP explains stopping, the unsigned-app warning, and the checksum. The rest of this page is for running or changing the source.

## Requirements and local operation

This repository contains everything needed to run the **same local phishing detector** on Windows, macOS, or Linux. It uses only Python's standard library and the bundled HTML/CSS/JavaScript interface, so you do **not** need `pip install`, an API key, a database, or an internet connection after you have downloaded the repository and installed Python.

**Prerequisite on each computer: Python 3.10 or newer.** Python may not already be installed. Different operating systems need their own Python installation. A web browser is also required.

The interface is **not** a standalone `index.html` file you open with `file://`. It talks to a Python backend. `launch.py` runs that backend on `127.0.0.1` on **your own machine**, and opens your browser automatically at `http://127.0.0.1:8765`. This does **not** require teammates to be on the same network, share a server, or be together in person. Each teammate runs their own local copy.

## Get the project

The repository is **public**, so cloning needs no sign-in. To push changes, group members must accept the owner's collaborator invitation and authenticate to GitHub. With GitHub CLI installed, run `gh auth login` and `gh auth setup-git` before pushing. Alternatively use Git Credential Manager or your configured SSH credentials. Never put tokens in clone URLs or project files.

```bash
git clone https://github.com/Tyreezebreezy/capstone-phishing-detector.git
cd capstone-phishing-detector
```
After cloning, run the test command for your platform below, then start its launcher. To contribute, create a branch, make a small change, rerun tests, push the branch, and open a pull request; see [CONTRIBUTING.md](CONTRIBUTING.md).

## Windows

1. Download the ZIP from the GitHub repository (**Code > Download ZIP**) or clone the repository.
2. Extract the ZIP (if downloaded).
3. Install Python 3.10+ if necessary. Verify with `py -3 --version` or `python --version` in PowerShell.
4. Double-click `START_WINDOWS.cmd` in the extracted project folder. A terminal window stays open while the app is running.
5. If your browser does not open automatically, visit `http://127.0.0.1:8765` manually.
6. Stop the server by pressing `Ctrl+C` in the terminal window.

Run tests by double-clicking `TEST_WINDOWS.cmd` or entering `py -3 -m unittest discover -v`.

## macOS or Linux

1. Download or clone the repository.
2. Install Python 3.10+ if necessary. Verify using `python3 --version`.
3. In a terminal opened in the project folder, run `sh START_MAC_LINUX.sh` (or `python3 launch.py`).
4. If needed, visit `http://127.0.0.1:8765` manually.
5. Stop with `Ctrl+C`.

Run tests with `sh TEST_MAC_LINUX.sh` or `python3 -m unittest discover -v`.

## Offline use and privacy
- After cloning/downloading and installing Python, the tool runs without internet.
- Submitted emails and URLs are analyzed locally; the tool does not fetch sites or email services.
- A browser is used only as the interface; it communicates with the Python server on the same computer.
- Do not scan real private messages without permission; the capstone demo should use synthetic examples.

## Troubleshooting
- `Python not found`: install Python 3.10+ and reopen your terminal.
- `Address already in use`: close an earlier app/server instance or use `python launch.py --port 8766` and open the printed address.
- Browser does not open: copy the printed local address into any modern browser.
- `file://` or double-clicking `web/index.html` does not work as a complete app: launch the backend with the scripts above.
- Running the application directly from inside a ZIP may fail: **extract it first**.
