"""AuditDraft — Interactive CLI tool that collects penetration test details and
findings, then exports a formatted PDF security assessment report.

Author: M4N715 | Soubhi Marwane
License: MIT
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Iterable

from fpdf import FPDF


class Color:
    RESET = "\033[0m"
    CYAN = "\033[36m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    RED = "\033[31m"
    BOLD = "\033[1m"


SEVERITIES = ("Critical", "High", "Medium", "Low", "Informational")
SEVERITY_SCORE = {
    "Critical": 5,
    "High": 4,
    "Medium": 3,
    "Low": 2,
    "Informational": 1,
}
SEVERITY_RGB = {
    "Critical": (153, 27, 27),
    "High": (154, 52, 18),
    "Medium": (146, 64, 14),
    "Low": (30, 64, 175),
    "Informational": (51, 65, 85),
}


@dataclass
class Finding:
    title: str
    severity: str
    affected_asset: str
    description: str
    impact: str
    recommendation: str
    evidence: str = ""
    references: str = ""


@dataclass
class Report:
    project_name: str
    client_name: str
    tester_name: str
    assessment_type: str
    start_date: str
    end_date: str
    scope: str
    executive_summary: str
    methodology: str
    limitations: str
    findings: list[Finding] = field(default_factory=list)


def ascii_safe(value: str) -> str:
    """Keep text safe for built-in PDF core fonts without breaking layout."""
    normalized = re.sub(r"\s+", " ", value.replace("\r", " ").replace("\n", " ")).strip()
    return normalized.encode("latin-1", errors="replace").decode("latin-1")


def prompt(label: str, default: str = "", required: bool = True) -> str:
    suffix = f" [{default}]" if default else ""
    while True:
        try:
            raw = input(f"{Color.CYAN}{label}{suffix}: {Color.RESET}")
        except EOFError:
            raise KeyboardInterrupt
        value = re.sub(r"\s+", " ", raw.replace("\r", " ").replace("\n", " ")).strip()
        if value:
            return value
        if default:
            return default
        if not required:
            return ""
        print(f"{Color.YELLOW}A value is required.{Color.RESET}")


def prompt_multiline(label: str, default: str = "") -> str:
    print(f"{Color.CYAN}{label}{Color.RESET}")
    print("  Enter text on one line, or press Enter on an empty line to finish.")
    lines: list[str] = []
    while True:
        try:
            line = input("  ")
        except EOFError:
            raise KeyboardInterrupt
        if not line:
            break
        cleaned = re.sub(r"\s+", " ", line.replace("\r", " ").replace("\n", " ")).strip()
        if cleaned:
            lines.append(cleaned)
    return " ".join(lines) or default


def prompt_choice(label: str, choices: Iterable[str], default: str = "") -> str:
    options = list(choices)
    print(f"{Color.CYAN}{label}{Color.RESET}")
    for index, option in enumerate(options, 1):
        print(f"  {index}. {option}")
    while True:
        answer = prompt("Select number", default=default or "1")
        if answer.isdigit() and 1 <= int(answer) <= len(options):
            return options[int(answer) - 1]
        print(f"{Color.YELLOW}Choose a number from 1 to {len(options)}.{Color.RESET}")


def prompt_findings() -> list[Finding]:
    findings: list[Finding] = []
    count_text = prompt("Number of findings", "0")
    while not count_text.isdigit():
        count_text = prompt("Number of findings", "0")
    for number in range(1, int(count_text) + 1):
        print(f"\n{Color.BOLD}{Color.YELLOW}Finding {number}{Color.RESET}")
        findings.append(
            Finding(
                title=prompt("Title"),
                severity=prompt_choice("Severity", SEVERITIES),
                affected_asset=prompt("Affected asset or endpoint"),
                description=prompt_multiline("Description"),
                impact=prompt_multiline("Business/technical impact"),
                recommendation=prompt_multiline("Recommendation"),
                evidence=prompt_multiline("Evidence (optional)", ""),
                references=prompt("References (optional)", "", required=False),
            )
        )
    return findings


def collect_interactive() -> Report:
    print(f"\n{Color.BOLD}{Color.GREEN}Pentest Report Builder (PDF){Color.RESET}")
    print("Create a client-ready PDF penetration-test report.\n")
    return Report(
        project_name=prompt("Project name"),
        client_name=prompt("Client or organization"),
        tester_name=prompt("Tester or team"),
        assessment_type=prompt("Assessment type", "Web application penetration test"),
        start_date=prompt("Assessment start date", date.today().isoformat()),
        end_date=prompt("Assessment end date", date.today().isoformat()),
        scope=prompt_multiline("In-scope assets"),
        executive_summary=prompt_multiline(
            "Executive summary",
            "The assessment identified security issues requiring remediation.",
        ),
        methodology=prompt_multiline(
            "Methodology",
            "The assessment combined manual testing with industry-standard security testing techniques.",
        ),
        limitations=prompt_multiline(
            "Limitations and assumptions",
            "Testing was performed against the agreed scope during the stated assessment window.",
        ),
        findings=prompt_findings(),
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a PDF penetration-test report interactively."
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default=".",
        help="Directory for the PDF report (default: current directory)",
    )
    parser.add_argument(
        "--filename",
        help="PDF filename (default: <project-name>_pentest_report.pdf)",
    )
    parser.add_argument("--version", action="version", version="pentest-report-pdf 1.1")
    return parser.parse_args()


def safe_filename(name: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    return slug or "pentest_report"


class PentestPDF(FPDF):
    def __init__(self, client_name: str) -> None:
        super().__init__(orientation="P", unit="mm", format="A4")
        self.client_name = ascii_safe(client_name)
        self.set_auto_page_break(auto=True, margin=18)

    def footer(self) -> None:
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, f"CONFIDENTIAL - {self.client_name}", align="L")
        self.set_x(self.l_margin)
        self.cell(0, 8, f"Page {self.page_no()}/{{nb}}", align="R")

    def section_title(self, title: str) -> None:
        self.ln(4)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(15, 23, 42)
        self.cell(0, 7, ascii_safe(title), new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(203, 213, 225)
        y = self.get_y()
        self.line(self.l_margin, y, self.w - self.r_margin, y)
        self.ln(3)

    def body_text(self, text: str) -> None:
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 41, 59)
        self.multi_cell(0, 5.5, ascii_safe(text), new_x="LMARGIN", new_y="NEXT")
        self.ln(1)


def build_pdf_bytes(report: Report) -> bytes:
    pdf = PentestPDF(report.client_name)
    pdf.alias_nb_pages()
    pdf.add_page()

    # Header banner
    pdf.set_fill_color(15, 23, 42)
    pdf.set_text_color(248, 250, 252)
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 12, "  PENETRATION TEST SECURITY ASSESSMENT REPORT", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # Metadata rows
    meta_rows = [
        ("Project", report.project_name),
        ("Client", report.client_name),
        ("Assessment", report.assessment_type),
        ("Tester", report.tester_name),
        ("Date Range", f"{report.start_date} to {report.end_date}"),
        ("Generated", date.today().isoformat()),
    ]
    pdf.set_font("Helvetica", "", 9.5)
    for label, val in meta_rows:
        pdf.set_fill_color(248, 250, 252)
        pdf.set_text_color(71, 85, 105)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.cell(32, 6.5, f" {ascii_safe(label)}:", border=1, fill=True)
        pdf.set_font("Helvetica", "", 9.5)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 6.5, f" {ascii_safe(val)}", border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(2)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(12, 74, 110)
    pdf.multi_cell(
        0,
        5,
        "Confidentiality Notice: This report contains sensitive security information. "
        "Share it only with authorized recipients and handle it according to the client's policy.",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    # Sections 1 - 4
    pdf.section_title("1. Executive Summary")
    pdf.body_text(report.executive_summary)

    pdf.section_title("2. Scope")
    pdf.body_text(report.scope)

    pdf.section_title("3. Methodology")
    pdf.body_text(report.methodology)

    pdf.section_title("4. Limitations and Assumptions")
    pdf.body_text(report.limitations)

    # Section 5: Risk Overview
    findings = sorted(
        report.findings, key=lambda item: SEVERITY_SCORE[item.severity], reverse=True
    )
    counts = {
        sev: sum(item.severity == sev for item in findings) for sev in SEVERITIES
    }

    pdf.section_title("5. Risk Overview")
    pdf.set_fill_color(241, 245, 249)
    pdf.set_text_color(15, 23, 42)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(45, 7, " Severity", border=1, fill=True)
    pdf.cell(25, 7, " Count", border=1, fill=True)
    pdf.cell(25, 7, " Weight", border=1, fill=True)
    pdf.cell(0, 7, " Visual Scale", border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 9.5)
    for sev in SEVERITIES:
        score = SEVERITY_SCORE[sev]
        bar = "#" * score + "-" * (5 - score)
        r, g, b = SEVERITY_RGB[sev]
        pdf.set_text_color(r, g, b)
        pdf.cell(45, 6.5, f" {sev}", border=1)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(25, 6.5, f" {counts[sev]}", border=1)
        pdf.cell(25, 6.5, f" {score}/5", border=1)
        pdf.cell(0, 6.5, f" [{bar}]", border=1, new_x="LMARGIN", new_y="NEXT")

    # Section 6: Findings
    pdf.section_title("6. Findings")
    if not findings:
        pdf.body_text("No findings were recorded for this assessment.")
    else:
        for idx, f in enumerate(findings, 1):
            r, g, b = SEVERITY_RGB[f.severity]
            pdf.set_font("Helvetica", "B", 10.5)
            pdf.set_text_color(15, 23, 42)
            pdf.multi_cell(
                0,
                6,
                ascii_safe(f"6.{idx} {f.title} [{f.severity.upper()}]"),
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(r, g, b)
            pdf.cell(0, 5, ascii_safe(f"Affected Asset: {f.affected_asset}"), new_x="LMARGIN", new_y="NEXT")

            for label, content in [
                ("Description", f.description),
                ("Business / Technical Impact", f.impact),
                ("Recommendation", f.recommendation),
                ("Evidence", f.evidence),
                ("References", f.references),
            ]:
                if content:
                    pdf.set_font("Helvetica", "B", 9)
                    pdf.set_text_color(71, 85, 105)
                    pdf.cell(0, 5, f"{label}:", new_x="LMARGIN", new_y="NEXT")
                    pdf.body_text(content)
            pdf.ln(2)

    # Section 7: Findings Register
    pdf.section_title("7. Findings Register")
    if not findings:
        pdf.body_text("No entries in the findings register.")
    else:
        pdf.set_fill_color(241, 245, 249)
        pdf.set_text_color(15, 23, 42)
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(12, 7, " #", border=1, fill=True)
        pdf.cell(75, 7, " Finding", border=1, fill=True)
        pdf.cell(28, 7, " Severity", border=1, fill=True)
        pdf.cell(0, 7, " Affected Asset", border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

        pdf.set_font("Helvetica", "", 9)
        for idx, item in enumerate(findings, 1):
            pdf.cell(12, 6.5, f" {idx}", border=1)
            pdf.cell(75, 6.5, f" {ascii_safe(item.title)[:42]}", border=1)
            pdf.cell(28, 6.5, f" {ascii_safe(item.severity)}", border=1)
            pdf.cell(0, 6.5, f" {ascii_safe(item.affected_asset)[:35]}", border=1, new_x="LMARGIN", new_y="NEXT")

    raw_out = pdf.output()
    return bytes(raw_out) if isinstance(raw_out, (bytes, bytearray)) else raw_out.encode("latin-1")


def write_pdf(report: Report, output_path: Path) -> Path:
    pdf_bytes = build_pdf_bytes(report)
    output_path.write_bytes(pdf_bytes)
    return output_path


def main() -> int:
    args = parse_args()
    try:
        report = collect_interactive()
        output_dir = Path(args.output_dir).expanduser().resolve()
        output_dir.mkdir(parents=True, exist_ok=True)

        raw_name = args.filename or f"{safe_filename(report.project_name)}_pentest_report.pdf"
        stem = Path(raw_name).stem or "pentest_report"
        filename = f"{safe_filename(stem)}.pdf"
        output_path = output_dir / filename

        write_pdf(report, output_path)
    except KeyboardInterrupt:
        print(f"\n{Color.YELLOW}Cancelled. No PDF report was written.{Color.RESET}")
        return 130
    except OSError as exc:
        print(f"{Color.RED}Could not write the PDF report: {exc}{Color.RESET}", file=sys.stderr)
        return 1

    print(f"\n{Color.GREEN}PDF report saved to: {output_path}{Color.RESET}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())