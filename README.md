# AuditDraft

An interactive command-line penetration test report generator built in Python. **AuditDraft** guides security testers and learners through collecting engagement details and vulnerability findings step by step, then compiles a formatted, multi-page PDF security assessment report using pure-Python `fpdf2` (no external GTK, C, or browser dependencies required).

---

## Features

- **Interactive CLI Workflow:** Guided terminal prompts for project metadata, scope, methodology, limitations, and multi-line finding details.
- **Automatic Risk Triage & Sorting:** Sorts findings from highest to lowest severity (`Critical`, `High`, `Medium`, `Low`, `Informational`), tallies counts per severity level, and renders a visual severity scale.
- **Structured PDF Deliverable:** Generates a clean A4 PDF report featuring:
  - Header banner and engagement metadata table
  - Confidentiality notice
  - Executive Summary, Scope, Methodology, and Limitations sections
  - Risk Overview summary table
  - Detailed Findings breakdown (severity, affected asset, description, impact, recommendation, evidence, and references)
  - Findings Register index table and automatic page numbering
- **Cross-Platform Pure Python:** Uses `fpdf2`, so it works out of the box on Windows, Linux, and macOS without native system library setup.

---

## Requirements

- **Python:** 3.10 or higher
- **Dependency:** [`fpdf2`](https://py-pdf.github.io/fpdf2/)

---

## Installation

1. **Clone or download the repository:**

   ```bash
   git clone https://github.com/Soubhi-Marwane/AuditDraft.git
   cd AuditDraft
   ```

2. **Create and activate a virtual environment (recommended):**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **Linux / macOS:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install fpdf2
   ```

---

## Usage

### Basic Interactive Run

Run the script and follow the prompts in your terminal:

```bash
python AuditDraft.py
```

OR:

```bash
py AuditDraft.py
```

By default, the generated PDF is saved in the current working directory as:

```text
<project_name>_pentest_report.pdf
```

### Command-Line Options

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

## Interactive Prompt Flow

When launched, **AuditDraft** walks through:

1. **Engagement Details:** Project name, client/organization, tester/team name, assessment type, start date, and end date.
2. **Narrative Sections:** In-scope assets, executive summary, methodology, and limitations/assumptions _(press `Enter` on an empty line to finish multi-line inputs)_.
3. **Findings Entry:** Specify the number of findings, then enter each finding's title, severity (`1–5`), affected asset/endpoint, description, business/technical impact, remediation recommendation, optional evidence, and optional references.

---

## Project Structure

```text
AuditDraft/
├── auditdraft.py   # Main CLI application and fpdf2 PDF builder
└── README.md       # Project documentation
```

---

## Disclaimer

**AuditDraft** is intended strictly for authorized security assessments, educational lab documentation, and lawful reporting. Always ensure you have explicit written permission before testing any system.

---

## License

MIT License — feel free to use, modify, and distribute for educational or professional reporting workflows.
