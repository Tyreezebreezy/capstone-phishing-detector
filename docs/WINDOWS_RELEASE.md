# Windows Release

`PhishingDetector.exe` is the same Python application packaged with PyInstaller as a single file. It starts the local server on `127.0.0.1:8765` and opens the default browser. It is not a native desktop window or a hosted service.

## Build

On 64-bit Windows with Python 3.10 or newer and the `py` launcher:

```powershell
powershell -ExecutionPolicy Bypass -File packaging\build_windows.ps1 -Version 1.0.0
```

The script creates `.venv-build`, installs the version pinned in `packaging/requirements-build.txt`, runs the tests, builds `dist\PhishingDetector.exe`, runs `packaging/smoke_test.py` against it, writes `release\PhishingDetector-Windows-v<version>.zip`, and smoke tests the executable again from the extracted ZIP. It replaces an earlier staging folder and ZIP of the same version. `build/`, `dist/`, `release/` and `.venv-build/` are ignored by Git.

| ZIP content | Purpose |
|---|---|
| `PhishingDetector.exe` | The application, including `web/` and the Python runtime |
| `README_FIRST.txt` | Instructions for classmates |
| `samples/` | Two made-up emails for the demo |
| `SHA256SUMS.txt` | Hash of the executable |
| `PYTHON_LICENSE.txt` | License of the bundled runtime |
| `LICENSE.txt` | MIT license of this project |

Builds are not byte-for-byte reproducible: rebuilding produces a different hash. Publish the hash of the exact ZIP you upload.

## Check before publishing

1. Extract the ZIP outside the repository, into a path containing spaces.
2. Double-click the executable and confirm the browser opens the app.
3. Run the [manual UI checklist](TESTING.md#manual-ui-checklist).
4. Close the console window, and separately press Ctrl+C. No `PhishingDetector.exe` process should remain.
5. Scan the folder with Windows Defender.
6. Try it on a Windows PC that has no Python installed: extract all, double-click, scan `http://192.0.2.10/login` (High Risk, 4), upload `samples\suspicious_email.eml` (High Risk, 10), close the window. Record the Windows version and any warning in the [verification record](TESTING.md#verification-record-2026-12-01).
7. Download the published ZIP again and compare its SHA-256.

## Publish

Only after the pull request is reviewed and merged. The repository is public, so a published release can be downloaded by anyone. Build from the merged commit, then:

```powershell
gh release create v1.0.0 release\PhishingDetector-Windows-v1.0.0.zip --draft --title "Phishing Detector v1.0.0" --notes-file packaging\RELEASE_NOTES.md
```

Add the ZIP's SHA-256 to the draft notes, then publish it from GitHub. No GitHub account is needed to download it.

## Limitations

- **Unsigned.** Microsoft SmartScreen or Smart App Control may warn about or block a new unsigned program ([Microsoft's explanation](https://learn.microsoft.com/windows/apps/package-and-deploy/smartscreen-reputation)). Do not ask anyone to disable protection; offer the source instead.
- **One-file startup.** Each start unpacks to a temporary folder, removed on a normal exit. Ending the process forcibly can leave it behind.
- **Console window.** It is intentional: it shows errors and is how the server is stopped.
- Only 64-bit Windows 11 has been tested. There are no macOS or Linux executables.
