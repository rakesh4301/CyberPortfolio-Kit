import ipaddress
from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from pathlib import Path
import json, re, html
app = Flask(__name__)
app.secret_key = "local-only"
BASE = Path(__file__).parent
DATA, EXPORTS = BASE/"data", BASE/"exports"
FIELDS = ["title","tagline","problem","architecture","tools","screenshots","sample_data","decisions","tests","limitations","lessons","demo_steps","claims"]
PATTERNS = {
    "Possible email": (
        re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
        "MEDIUM"
    ),
    "Possible IPv4": (
        re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
        "MEDIUM"
    ),
    "Possible Indian mobile number": (
        re.compile(r"(?<!\d)(?:\+91[- ]?|0)?[6-9]\d{9}(?!\d)"),
        "MEDIUM"
    ),
    "Possible MAC address": (
        re.compile(r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b"),
        "MEDIUM"
    ),
    "Possible AWS access key": (
        re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
        "HIGH"
    ),
    "Possible private key": (
        re.compile(
            r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
            re.I
        ),
        "HIGH"
    ),
    "Possible secret/token": (
        re.compile(
            r"(?:api[_-]?key|secret|token|password)"
            r"\s*[:=]\s*['\"]?[A-Za-z0-9_./+=-]{8,}",
            re.I
        ),
        "HIGH"
    ),
    "Possible numeric personal identifier": (
        re.compile(r"\b\d{12}\b"),
        "MEDIUM"
    ),
    "Possible personal file path": (
        re.compile(
            r"(?:[A-Z]:\\Users\\[^\\\s]+|/(?:home|Users)/[^/\s]+)",
            re.I
        ),
        "REVIEW"
    )
}
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-") or "project"
def projects():
 out=[]
 for p in DATA.glob("*.json"):
  try: out.append(json.loads(p.read_text(encoding="utf-8")))
  except (OSError,json.JSONDecodeError): pass
 return out
def scan(project):
    text = "\n".join(
        str(project.get(k, ""))
        for k in FIELDS
    )

    findings = []

    for label, (pattern, severity) in PATTERNS.items():
        for match in pattern.finditer(text):

            value = match.group(0)

            if label == "Possible IPv4":
                try:
                    ip = ipaddress.ip_address(value)

                    if ip.is_loopback:
                        continue

                except ValueError:
                    continue

            findings.append({
                "type": label,
                "value": value,
                "severity": severity
            })

    return findings

QUALITY_SECTIONS = {
    "problem": ("Problem statement", 10),
    "architecture": ("Architecture", 10),
    "tools": ("Tools used", 5),
    "decisions": ("Implementation decisions", 5),
    "tests": ("Testing and validation", 10),
    "limitations": ("Limitations", 5),
    "lessons": ("Lessons learned", 5),
    "demo_steps": ("Reproducible demo", 10),
    "screenshots": ("Screenshots or visual evidence", 15),
    "sample_data": ("Sample data", 5),
    "claims": ("Claims and supporting evidence", 10),
    "tagline": ("Project summary", 10),
}


def assess_quality(project):
    completed = []
    missing = []
    score = 0

    for key, (label, points) in QUALITY_SECTIONS.items():
        value = str(project.get(key, "")).strip()

        if value and not value.lower().startswith("add a screenshot"):
            completed.append({
                "field": key,
                "label": label,
                "points": points
            })
            score += points
        else:
            missing.append({
                "field": key,
                "label": label,
                "points": points
            })

    warnings = []
    claims = str(project.get("claims", "")).lower()

    risky_phrases = [
        "100% secure",
        "unhackable",
        "completely secure",
        "guaranteed protection",
        "zero vulnerabilities"
    ]

    for phrase in risky_phrases:
        if phrase in claims:
            warnings.append(
                f"Review unsupported security claim: {phrase}"
            )

    if not project.get("limitations", "").strip():
        warnings.append("Document project limitations.")

    if not project.get("tests", "").strip():
        warnings.append("Add testing evidence.")

    if score >= 85:
        rating = "Strong documentation"
    elif score >= 65:
        rating = "Good documentation"
    elif score >= 40:
        rating = "Needs improvement"
    else:
        rating = "Incomplete documentation"

    return {
        "score": score,
        "rating": rating,
        "completed": completed,
        "missing": missing,
        "warnings": warnings
    }

def bullets(s): return "\n".join("- "+x.strip() for x in s.splitlines() if x.strip()) or "- [Add details]"
def make_readme(p):
 return f"""# {p.get('title') or '[Project title]'}
> {p.get('tagline','')}
## Problem
{p.get('problem','[Describe the problem.]')}
## Architecture
{p.get('architecture','[Describe components and data flow.]')}
## Tools
{bullets(p.get('tools',''))}
## Screenshots
{bullets(p.get('screenshots',''))}
## Sanitized sample data
```text
{p.get('sample_data','[Use synthetic or sanitized data.]')}
```
## Implementation decisions
{p.get('decisions','')}
## Tests and validation
{p.get('tests','')}
## Reproducible demo
{p.get('demo_steps','')}
## Limitations
{p.get('limitations','')}
## Lessons learned
{p.get('lessons','')}
## Claims and evidence
{p.get('claims','')}
---
Generated locally with CyberPortfolio Kit. Review before publishing.
"""
def make_html(p):
 sections=["problem","architecture","tools","decisions","tests","demo_steps","limitations","lessons"]
 body=""
 for key in sections:
  value=html.escape(p.get(key,"")).replace("\n","<br>")
  if value: body += "<section><h2>"+html.escape(key.replace("_"," ").title())+"</h2><p>"+value+"</p></section>"
 title=html.escape(p.get("title","Untitled"))
 tagline=html.escape(p.get("tagline",""))
 return "<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>"+title+"</title><style>body{font:16px/1.6 system-ui;background:#0b1220;color:#e8eef8;max-width:850px;margin:40px auto;padding:0 20px}header,section{background:#121d30;border:1px solid #263750;border-radius:14px;padding:22px;margin:18px 0}h2{color:#65d6ad}p{white-space:normal;color:#c5d1e0}</style><header><h1>"+title+"</h1><p>"+tagline+"</p></header>"+body+"<footer>Prepared with CyberPortfolio Kit · Review before publishing</footer></html>"
@app.route("/")
def home(): return render_template("index.html", projects=projects())
@app.route("/new", methods=["GET","POST"])
def new():
 if request.method=="POST":
  p={k:request.form.get(k,"").strip() for k in FIELDS}
  if not p["title"]: flash("Project title is required."); return redirect(url_for("new"))
  (DATA/(slug(p["title"])+".json")).write_text(json.dumps(p,indent=2),encoding="utf-8")
  flash("Saved locally. Review privacy findings before export.")
  return redirect(url_for("review", name=slug(p["title"])))
 return render_template("form.html", fields=FIELDS, p={})
@app.route("/review/<name>")
def review(name):
 path=DATA/(slug(name)+".json")
 if not path.exists(): return "Project not found",404
 p=json.loads(path.read_text(encoding="utf-8"))
 return render_template(
    "review.html",
    p=p,
    name=name,
    findings=scan(p),
    quality=assess_quality(p)
 )
@app.route("/export/<name>",methods=["POST"])
def export(name):
 path=DATA/(slug(name)+".json")
 if not path.exists(): return "Project not found",404
 p=json.loads(path.read_text(encoding="utf-8"))
 findings=scan(p)
 if findings:
  flash("Export blocked: potential sensitive data found. Clean the source fields and scan again.")
  return redirect(url_for("review",name=name))
 out=EXPORTS/slug(name); out.mkdir(exist_ok=True)
 (out/"README.md").write_text(make_readme(p),encoding="utf-8")
 (out/"index.html").write_text(make_html(p),encoding="utf-8")
 flash("Local export created. Nothing was uploaded or published.")
 return send_file(out/"README.md",as_attachment=True,download_name="README.md")
@app.route("/example")
def example():
 p={"title":"Packet Path Explorer — Fictional Example","tagline":"A tiny dashboard that summarizes a synthetic CSV trace.","problem":"Beginners can find packet captures hard to interpret. This fictional demo summarizes a small synthetic CSV fixture.","architecture":"A local Python parser reads a bundled CSV fixture and renders protocol counts. It performs no packet capture or network activity.","tools":"Python 3.11\nFlask\nHTML/CSS\nunittest","screenshots":"Add a screenshot captured from your own running local demo.","sample_data":"timestamp,src,dst,protocol\n2026-01-01T10:00:00Z,client-a,server-a,TCP\n2026-01-01T10:00:01Z,client-a,server-b,DNS","decisions":"Uses synthetic rows and documentation-only IP ranges to keep the demonstration safe and repeatable.","tests":"Run python -m unittest discover -s tests -v. The included tests validate the privacy scanner and export formatting; they do not test packet analysis.","limitations":"Does not capture live traffic, detect attacks, or demonstrate production-scale performance.","lessons":"Synthetic fixtures make demos repeatable. A future iteration could add schema validation and more fixture cases.","demo_steps":"1. Create a virtual environment.\n2. Install requirements.txt.\n3. Run python app.py.\n4. Open http://127.0.0.1:5000.","claims":"Implemented: local case-study authoring and static export. Evidence: included unit tests. Do not claim threat detection or production readiness."}
 (DATA/"fictional-packet-path-explorer.json").write_text(json.dumps(p,indent=2),encoding="utf-8")
 flash("Fictional example added.")
 return redirect(url_for("review",name="fictional-packet-path-explorer"))
if __name__=="__main__": app.run(host="127.0.0.1",port=5000,debug=False)
