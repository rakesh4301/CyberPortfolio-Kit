# CyberPortfolio Kit
Local-first Flask app for creating project case studies and exporting a professional README plus standalone static HTML page.

## Run (Python 3.10+)
```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Workflow
Create a project or load the fictional example, review privacy findings, clean flagged content, export, then inspect the generated files manually. Exports are stored in `exports/`; nothing is uploaded or published.

## Privacy limitations
The scanner is heuristic, not a DLP system. It may miss encoded secrets, usernames, hostnames, MAC addresses, cloud identifiers, faces, QR codes, EXIF metadata, screenshot content and context-specific personal data. It may also flag harmless examples. Manually review every output. Rotate any credential that may have been exposed.

## Honest claims and reproducible demos
Distinguish implemented, partial, planned and unverified features. Avoid unsupported claims such as “100% secure”, “detects all attacks” or “production-ready”. Record OS, runtime/dependency versions, exact setup/run/test commands, sample input and expected output. Report failed tests and limitations. Use screenshots captured from your own working build.
