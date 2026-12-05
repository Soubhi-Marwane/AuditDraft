# AuditDraft

**Interactive penetration test report generator — Python CLI → A4 PDF.**

![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Engine](https://img.shields.io/badge/PDF%20engine-fpdf2-b30b1e)
![Platform](https://img.shields.io/badge/platform-windows%20%7C%20linux%20%7C%20macOS-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

An interactive command-line penetration test report generator built in Python. **AuditDraft** guides security testers and learners through collecting engagement details and vulnerability findings step by step, then compiles a formatted, multi-page PDF security assessment report using pure-Python `fpdf2` — no external GTK, C, or browser dependencies required.

---

## How it works

Five stages, one terminal session, one output file.

```text
   1 · engagement
   │     project name · client/organization · tester/team
   │     assessment type · start date · end date
   │
   2 · narrative
   │     in-scope assets · executive summary · methodology
   │     limitations/assumptions        (blank line ends each section)
   │
   3 · findings
   │     number of findings, then for each one:
   │     title · severity 1-5 · affected asset/endpoint · description
   │     impact · recommendation · evidence* · references*
   │
   4 · triage
   │     sort Critical → Informational · tally per level · draw the scale
   │
   5 · render
   │     A4 PDF via fpdf2 · metadata table · index table · page numbers
   │
   ▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔
   * optional
```

---

## What the PDF contains

A single report, assembled in this order:

```text
report.pdf
│
├── cover
│   ├── header banner
│   ├── engagement metadata table
│   └── confidentiality notice
│
├── executive summary
├── scope
├── methodology
├── limitations
│
├── risk overview            (summary table, counts per severity level)
│
├── detailed findings        (one breakdown per finding)
│   ├── title + severity
│   ├── affected asset / endpoint
│   ├── description
│   ├── impact               (business / technical)
│   ├── recommendation       (remediation)
│   ├── evidence             (optional)
│   └── references           (optional)
│
├── findings register        (index table)
└── page numbers             (automatic, on every page)
```

Output is A4. No external template files, no office suite, no browser engine — the document is drawn by `fpdf2` directly.

---

## Risk triage

Findings are entered with a severity from `1` to `5` at the prompt. Every finding is then sorted from highest to lowest and counted per level, and the counts are rendered as a visual severity scale inside the report.

```text
   Critical           ████████████████████████
   High               ██████████████████
   Medium             █████████████
   Low                ████████
   Informational      ████

   ── sorted highest → lowest ── then tallied into the risk overview table
```

The same order carries through to the findings register and the detailed findings section, so the report opens on the worst problem rather than on whichever finding was typed first.

---

## Features

- **Interactive CLI workflow** — guided terminal prompts for project metadata, scope, methodology, limitations, and multi-line finding details.
- **Automatic risk triage & sorting** — sorts findings from highest to lowest severity (`Critical`, `High`, `Medium`, `Low`, `Informational`), tallies counts per severity level, and renders a visual severity scale.
- **Structured PDF deliverable** — generates a clean A4 PDF report featuring:
  - Header banner and engagement metadata table
  - Confidentiality notice
  - Executive Summary, Scope, Methodology, and Limitations sections
  - Risk Overview summary table
  - Detailed Findings breakdown (severity, affected asset, description, impact, recommendation, evidence, and references)
  - Findings Register index table and automatic page numbering
- **Cross-platform pure Python** — uses `fpdf2`, so it works out of the box on Windows, Linux, and macOS without native system library setup.

---

## Requirements

|                |                                            |
| :------------- | :----------------------------------------- |
| **Python**     | 3.10 or higher                             |
| **Dependency** | [`fpdf2`](https://py-pdf.github.io/fpdf2/) |

That is the entire dependency list. No GTK, no C toolchain, no headless browser.

---

## Installation

**1. Clone or download the repository**

```bash
git clone https://github.com/Soubhi-Marwane/AuditDraft.git
cd AuditDraft
```

**2. Create and activate a virtual environment** (recommended)

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**3. Install dependencies**

```bash
pip install fpdf2
```

---

## Usage

### Basic interactive run

```bash
python auditdraft.py
```

or, on Windows:

```bash
py auditdraft.py
```

By default the PDF is written to the current working directory as:

```text
<project_name>_pentest_report.pdf
```

### Command-line options

| Flag                 | Description                                            | Default                             |
| :------------------- | :----------------------------------------------------- | :---------------------------------- |
| `-o`, `--output-dir` | Directory where the generated PDF report will be saved | Current directory (`.`)             |
| `--filename`         | Custom filename for the output PDF                     | `<project-name>_pentest_report.pdf` |
| `--version`          | Show the tool version and exit                         | —                                   |
| `-h`, `--help`       | Display help message and available options             | —                                   |

### Examples

Save the report into a dedicated `reports/` folder:

```bash
python auditdraft.py -o ./reports
```

Specify both a custom output directory and filename:

```bash
python auditdraft.py -o ./reports --filename acme_web_audit.pdf
```

---

## Interactive prompt flow

When launched, **AuditDraft** walks through three stages.

### 1 · Engagement details

Project name, client/organization, tester/team name, assessment type, start date, and end date.

### 2 · Narrative sections

In-scope assets, executive summary, methodology, and limitations/assumptions. Each is a multi-line input — press `Enter` on an empty line to finish the section.

### 3 · Findings entry

Specify the number of findings, then enter each one:

```text
   for each finding
     ├── title
     ├── severity (1-5)
     ├── affected asset / endpoint
     ├── description
     ├── impact (business / technical)
     ├── recommendation
     ├── evidence (optional)
     └── references (optional)
```

---

## Project structure

```text
AuditDraft/
├── auditdraft.py   # Main CLI application and fpdf2 PDF builder
└── README.md       # Project documentation
```

Two files. The whole generator is one script you can read end to end.

---

## Disclaimer

**AuditDraft** is intended strictly for authorized security assessments, educational lab documentation, and lawful reporting. Always ensure you have explicit written permission before testing any system.

---

## License

MIT License — free to use, modify, and distribute for educational or professional reporting workflows.
