"""Build the coursework PDF from saved results and optional terminal screenshots."""
import argparse
from collections import Counter
from datetime import datetime
from html import escape
import json
from pathlib import Path
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    BaseDocTemplate, Frame, Image, KeepTogether, NextPageTemplate, PageBreak, PageTemplate,
    Paragraph, Preformatted, Spacer, Table, TableStyle,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_tests import CASES, ROOT, TARGET, functional_results, read_json

NAVY = colors.HexColor("#142b43")
INK = colors.HexColor("#24374a")
MUTED = colors.HexColor("#51677e")
LIGHT = colors.HexColor("#e8eef4")
TEAL = colors.HexColor("#116a5e")
AMBER = colors.HexColor("#8d3e15")
PAGE_WIDTH, PAGE_HEIGHT = A4
MARGIN = 48
WIDTH = PAGE_WIDTH - MARGIN * 2 - 12
COVER_MARK = Path(__file__).with_name("assets") / "academy-mark.png"
COVER_COLOR = colors.HexColor("#1d355f")
CONTRIBUTOR_FILE = Path(__file__).with_name("contributors.local.json")
SCREENSHOT_DIR = COVER_MARK.parent / "terminal"
SCENARIO_EVIDENCE = {
    "01-account.jpeg": ("Account and authentication", "TC-01 to TC-05. Four passed. TC-03 reported a stale element error while reading the refreshed login form."),
    "02-navigation.jpeg": ("Store navigation and discovery", "TC-06 to TC-10. All five passed."),
    "03-cart.jpeg": ("Shopping cart", "TC-11 to TC-15. Four passed. TC-14 timed out waiting for the catalog Add to cart control before sign-in."),
    "04-checkout.jpeg": ("Checkout and orders", "TC-16 to TC-20. All five passed."),
    "05-subscriptions.jpeg": ("Subscriptions, review and scrolling", "TC-21 to TC-25. All five passed."),
}

STYLES = {
    "kicker": ParagraphStyle("Kicker", fontName="Helvetica-Bold", textColor=TEAL,
                             fontSize=9, leading=12, spaceAfter=9),
    "title": ParagraphStyle("Title", fontName="Helvetica-Bold", textColor=NAVY,
                            fontSize=31, leading=34, spaceAfter=15),
    "h2": ParagraphStyle("Section", fontName="Helvetica-Bold", textColor=NAVY,
                         fontSize=21, leading=25, spaceAfter=12),
    "h3": ParagraphStyle("Case", fontName="Helvetica-Bold", textColor=NAVY,
                         fontSize=12, leading=15, spaceAfter=3),
    "body": ParagraphStyle("Body", fontName="Helvetica", textColor=INK, alignment=TA_LEFT,
                           fontSize=10, leading=15, spaceAfter=7),
    "small": ParagraphStyle("Small", fontName="Helvetica", textColor=MUTED,
                            fontSize=8.5, leading=12, spaceAfter=4),
    "terminal": ParagraphStyle("Terminal", fontName="Courier", textColor=INK,
                               fontSize=8.2, leading=10.5),
}


def para(text, style="body"):
    return Paragraph(text, STYLES[style])


def rule_table(rows, widths):
    table = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("TEXTCOLOR", (0, 1), (-1, -1), INK),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return table


def cover_page(canvas, _doc, contributors):
    canvas.saveState()
    center = PAGE_WIDTH / 2
    mark = ImageReader(str(COVER_MARK))
    pixel_width, pixel_height = mark.getSize()
    mark_width = 276
    mark_height = mark_width * pixel_height / pixel_width
    canvas.drawImage(mark, center - mark_width / 2, 722 - mark_height,
                     width=mark_width, height=mark_height)
    canvas.setFillColor(COVER_COLOR)
    canvas.setFont("Helvetica-Bold", 32)
    canvas.drawCentredString(center, 537, "Software Verification")
    canvas.drawCentredString(center, 498, "And Validation project")
    canvas.setStrokeColor(COVER_COLOR)
    canvas.setLineWidth(1.2)
    canvas.line(71, 471, PAGE_WIDTH - 71, 471)
    canvas.setFillColor(colors.black)
    canvas.setFont("Helvetica-Bold", 12)
    for index, contributor in enumerate(contributors):
        name, student_id = contributor["name"], contributor["student_id"]
        canvas.drawCentredString(center, 437 - index * 20, f"{name}  -  {student_id}")
    canvas.restoreState()


def page_footer(canvas, doc, width=PAGE_WIDTH):
    canvas.saveState()
    canvas.setStrokeColor(LIGHT)
    canvas.line(MARGIN, 43, width - MARGIN, 43)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(MARGIN, 29, "SOFTWARE VERIFICATION AND VALIDATION  /  AUTOMATION EXERCISE")
    canvas.drawRightString(width - MARGIN, 29, str(doc.page))
    canvas.restoreState()


def heading(section, title):
    return [para(section, "kicker"), para(title, "h2")]


def date_value(record):
    stamp = record.get("started")
    return datetime.fromisoformat(stamp).strftime("%Y-%m-%d %H:%M %z") if stamp else "Unavailable"


def figure(path, max_height, max_width=WIDTH):
    reader = ImageReader(str(path))
    pixel_width, pixel_height = reader.getSize()
    scale = min(max_width / pixel_width, max_height / pixel_height)
    return Image(str(path), width=pixel_width * scale, height=pixel_height * scale, hAlign="LEFT")


def case_block(case, result):
    status = result.get("status", "NOT RUN")
    color = TEAL.hexval() if status == "PASS" else AMBER.hexval()
    items = [
        para(f'{case["id"]}  {escape(case["title"])}', "h3"),
        para(f'Practice case {case["source"]}  /  <font color="{color}"><b>{status}</b></font>'
             + (f'  /  {escape(result["time"])} s' if "time" in result else ""), "small"),
        para(f'<b>Steps</b> {escape(case["steps"])}<br/><b>Expected</b> {escape(case["expected"])}'),
    ]
    if result.get("message"):
        detail = result["message"]
        items.append(para("<b>Observed</b> " + escape(detail[:250] + ("..." if len(detail) > 250 else "")), "small"))
    if "initial_status" in result:
        items.append(para(f'<b>Original attempt</b> {escape(result["initial_status"])}. '
                          f'{escape(result["initial_message"])} The status above is from the isolated retry.', "small"))
    return KeepTogether([*items, Spacer(1, 8)])


def terminal_section(filename, title):
    transcript = TARGET / filename
    if not transcript.is_file():
        return []
    return [PageBreak(), *heading("05  /  TERMINAL EVIDENCE", title),
            para("Saved terminal transcript", "small"), Spacer(1, 5),
            Preformatted(transcript.read_text(encoding="utf-8-sig").rstrip(), STYLES["terminal"])]


def build(path, screenshots, draft):
    results = functional_results()
    browser = read_json("functional-run.json")
    load = read_json("load-run.json")
    contributors = (json.loads(CONTRIBUTOR_FILE.read_text(encoding="utf-8"))
                    if CONTRIBUTOR_FILE.is_file() else [])
    if not draft and (len(results) != len(CASES) or "count" not in load):
        raise SystemExit("Run all 25 Selenium cases and the JMeter plan before building the final report.")
    counts = Counter(results.get(case["id"], {}).get("status", "NOT RUN") for case in CASES)
    status_summary = ", ".join(f"{n} {status.lower()}" for status, n in sorted(counts.items()))
    report = [
        Spacer(1, 1), PageBreak(),
        para("COLLEGE COURSEWORK  /  SOFTWARE VERIFICATION AND VALIDATION", "kicker"),
        para("Automated testing of an<br/>e-commerce web application", "title"),
        para("Automation Exercise | Selenium WebDriver with Java and Apache JMeter"),
        Spacer(1, 18),
        *heading("01  /  EXECUTION SUMMARY", "Scope and results"),
        para(f'<b>Selenium full-suite run</b> {status_summary} across 25 planned cases and five scenarios. '
             f'<br/><b>Target</b> {escape(browser.get("url", "https://automationexercise.com"))}'
             f'<br/><b>Started</b> {date_value(browser)}'),
        para(f'<b>JMeter</b> {load["passed"]} of {load["count"]} passed ({load["success_pct"]:.2f}%). '
             f'Acceptance gate {"passed" if load["gate_passed"] else "failed"}.'
             if "count" in load else "<b>JMeter</b> No recorded sample results."),
        para(f'<b>Load target</b> {escape(load.get("target", "Pending"))}'
             f'<br/><b>Started</b> {date_value(load)}'),
        Spacer(1, 9),
        para("Each scenario reuses Chrome and clears site state between cases. It uses explicit waits for page changes, "
             "checks visible outputs and saves a browser screenshot before removing any temporary account."),
        para("The suite covers 25 of the site's documented practice cases. It omits the contact form scenario "
             "and includes both documented scrolling scenarios."),
        para("Java test classes are organized by scenario. Shared page objects, browser utilities, and JUnit "
             "setup and teardown support the tests. Python launches Maven and formats the results."),
        Spacer(1, 12),
        para("Run commands", "h3"),
        para("python run_tests.py selenium<br/>python run_tests.py load<br/>python run_tests.py report", "small"),
        para("Functional evidence comes from JUnit results. Performance evidence comes from JMeter's raw "
             "sample file and native HTML dashboard. The combined HTML report links to both sets of artifacts."),
    ]
    if "wall_seconds" in browser:
        report.append(para(f'<b>Full-suite wall time</b> {browser["wall_seconds"]:.3f} seconds, including Maven.'))
    focused = functional_results(TARGET / "cases" / "TC-03-TC-14")
    if all(focused.get(case, {}).get("status") == "PASS" for case in ("TC-03", "TC-14")):
        report.append(para("The later standalone scenario captures show 23 passes and two errors. TC-03 "
                           "hit a stale element while reading the login form. TC-14 timed out waiting for the "
                           "catalog Add to cart control before the post-login check. After the login text "
                           "wait was updated, both cases passed in a focused headless run."))
    if any("initial_status" in result for result in results.values()):
        report.append(para("The functional totals use the latest result per case. The HTML report preserves "
                           "the original result and screenshot for each isolated retry."))
    for start in range(0, len(CASES), 5):
        group = CASES[start:start + 5]
        report += [PageBreak(), *heading(f"02  /  FUNCTIONAL SCENARIO {start // 5 + 1}",
                                         escape(group[0]["scenario"]))]
        report += [case_block(case, results.get(case["id"], {})) for case in group]

    report += [PageBreak(), *heading("03  /  LOAD AND PERFORMANCE", "500-request JMeter run"),
               para("Ten users executed ten iterations of five read-only storefront requests. Threads ramped up "
                    "over five seconds, with a 500 ms timer before each request. Assertions checked HTTP 200 "
                    "and an expected marker in the response body."),
               para("Acceptance requires exactly 500 samples, 100 per route, and at least 475 successful samples.")]
    if "count" in load:
        rows = [["Route", "Count", "Pass", "Fail", "Success", "Mean ms", "P95 ms"]]
        for name, data in [*load["endpoints"].items(), ("Total", load)]:
            mean = f'{data["mean_ms"]:.2f}' if data["mean_ms"] is not None else "-"
            p95 = data["p95_ms"] if data["p95_ms"] is not None else "-"
            rows.append([name, data["count"], data["passed"], data["failed"],
                         f'{data["success_pct"]:.2f}%', mean, p95])
        report += [Spacer(1, 7), rule_table(rows, [WIDTH - 327, 47, 43, 40, 67, 65, 65]), Spacer(1, 14),
                   para(f'<b>Throughput</b> {load["requests_per_second"]:.2f} requests per second. '
                        "P95 uses the nearest-rank method on sample elapsed times."),
                   para(f'<b>Target</b> {escape(load["target"])} ({escape(load["url"])}).')]
        if load["target"] == "Local storefront fixture":
            report.append(para("The loopback fixture serves representative storefront routes with lightweight HTML. "
                               "These timings characterize the fixture on the test machine. Public-site capacity "
                               "was outside the scope of this run."))
    else:
        report.append(para("No measured results available."))
    report += [Spacer(1, 15), para("References", "h3")]
    for label, url in [
        ("Automation Exercise practice test cases", "https://automationexercise.com/test_cases"),
        ("Selenium WebDriver documentation", "https://www.selenium.dev/documentation/webdriver/"),
        ("Apache JMeter dashboard guide", "https://jmeter.apache.org/usermanual/generating-dashboard.html"),
    ]:
        report.append(para(f'<link href="{url}" color="#155381">{label}</link>', "small"))

    browser_examples = [
        (case, TARGET / "evidence/screenshots" / f'{case["id"]}.png')
        for case in CASES if case["id"] in {"TC-12", "TC-20"}
        and results.get(case["id"], {}).get("status") == "PASS"
    ]
    browser_examples = [(case, image) for case, image in browser_examples if image.is_file()]
    if browser_examples:
        report += [PageBreak(), *heading("04  /  BROWSER EVIDENCE", "Selected Selenium screenshots")]
        limit = min(265, 600 / len(browser_examples))
        for case, image in browser_examples:
            report += [KeepTogether([para(f'{case["id"]}  {escape(case["title"])}', "h3"),
                                     figure(image, limit), Spacer(1, 12)])]

    report += terminal_section("selenium-terminal.txt", "Selenium execution output")
    report += terminal_section("jmeter-terminal.txt", "JMeter execution output")
    report += terminal_section("cases/TC-03-TC-14/selenium-terminal.txt", "Focused Selenium rerun")

    landscape_width = PAGE_HEIGHT - 2 * MARGIN - 12
    if screenshots:
        report.append(NextPageTemplate("screenshots"))
    for index, screenshot in enumerate(screenshots, 1):
        name, caption = SCENARIO_EVIDENCE.get(screenshot.name, (screenshot.stem, "Supplied terminal screenshot."))
        report += [PageBreak(), *heading(f"06  /  SCENARIO SCREENSHOT {index}", escape(name)),
                   para(escape(caption)), Spacer(1, 10), figure(screenshot, 380, landscape_width)]

    path.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(str(path), pagesize=A4,
                          title="Software Verification And Validation Final Project",
                          author=", ".join(person["name"] for person in contributors)
                          or "Software Verification and Validation")
    portrait = Frame(MARGIN, 62, PAGE_WIDTH - 2 * MARGIN, PAGE_HEIGHT - 114)
    landscape = Frame(MARGIN, 62, PAGE_HEIGHT - 2 * MARGIN, PAGE_WIDTH - 114)
    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[portrait],
                     onPage=lambda canvas, document: cover_page(canvas, document, contributors),
                     autoNextPageTemplate="body"),
        PageTemplate(id="body", frames=[portrait], onPage=page_footer),
        PageTemplate(id="screenshots", frames=[landscape], pagesize=(PAGE_HEIGHT, PAGE_WIDTH),
                     onPage=lambda canvas, document: page_footer(canvas, document, PAGE_HEIGHT)),
    ])
    doc.build(report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("screenshots", type=Path, nargs="*", help="Terminal PNG or JPEG files in reading order.")
    parser.add_argument("--draft", action="store_true", help="Generate a preview before evidence arrives.")
    args = parser.parse_args()
    if not args.screenshots:
        args.screenshots = [SCREENSHOT_DIR / name for name in SCENARIO_EVIDENCE
                            if (SCREENSHOT_DIR / name).is_file()]
    for screenshot in args.screenshots:
        if not screenshot.is_file() or screenshot.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
            parser.error(f"Expected a PNG or JPEG screenshot at {screenshot}")
    path = (ROOT / "tmp/pdfs/report-preview.pdf" if args.draft
            else ROOT / "output/pdf/software-verification-and-validation-final-project.pdf")
    build(path, args.screenshots, args.draft)
    print(path)


if __name__ == "__main__":
    main()
