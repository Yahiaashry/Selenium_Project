"""Run the Selenium suite, run JMeter, or regenerate the evidence report."""
import argparse
import csv
from collections import Counter
from datetime import datetime
from html import escape
import json
from pathlib import Path
from time import perf_counter
import os
import shutil
import subprocess
import sys
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from http.server import ThreadingHTTPServer
from threading import Thread
from jmeter.local_storefront import StorefrontFixture

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "target"
CASES = json.loads((ROOT / "reports/cases.json").read_text(encoding="utf-8"))
SCENARIOS = {case["scenario_key"]: case["scenario"] for case in CASES}
SCENARIO_FOLDERS = {
    "account": "1-account_regitartion",
    "navigation": "2-store_navigation",
    "cart": "3-shopping_cart",
    "checkout": "4-checkout_orders",
    "subscriptions": "5-subscriptions_review_scrolling",
}
ROUTES = ["Home", "Product catalog", "Product details", "Sign-in page", "Guest cart"]


def executable(name, env_key, local_pattern):
    explicit = os.environ.get(env_key)
    local = sorted(ROOT.glob(local_pattern))
    result = explicit or (str(local[-1].resolve()) if local else shutil.which(name))
    if not result:
        raise SystemExit(f"{name} was not found. Install it or set {env_key} to the executable path.")
    return result


def java_env():
    env = os.environ.copy()
    java_binary = "java.exe" if os.name == "nt" else "java"
    if not (Path(env.get("JAVA_HOME", "")) / "bin" / java_binary).is_file():
        env.pop("JAVA_HOME", None)
    if not env.get("JAVA_HOME"):
        java = shutil.which("java")
        if java:
            java = Path(java).resolve()
            if (java.parent.parent / "bin" / java_binary).is_file() and "javapath" not in str(java).lower():
                env["JAVA_HOME"] = str(java.parent.parent)
    if os.name == "nt" and not env.get("JAVA_HOME"):
        base = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Java"
        installs = sorted((p.parent.parent for p in base.glob("jdk*/bin/javac.exe")),
                          key=lambda path: path.stat().st_mtime, reverse=True)
        if installs:
            env["JAVA_HOME"] = str(installs[0])
    return env


def run(command, log, overrides=None):
    log.parent.mkdir(parents=True, exist_ok=True)
    env = java_env()
    env.update(overrides or {})
    # Use the full binary path and pass arguments independently.
    with log.open("w", encoding="utf-8") as output:
        return subprocess.run(command, cwd=ROOT, env=env, stdout=output,
                              stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, check=False).returncode


def local_maven_repo():
    return ["-Dmaven.repo.local=.tools/m2"] if (ROOT / ".tools/m2").is_dir() else []


def functional_scope(args):
    if args.scenario:
        return TARGET / "scenarios" / args.scenario, [
            case for case in CASES if case["scenario_key"] == args.scenario]
    if args.case:
        cases = [case for case in CASES if int(case["id"][3:]) in args.case]
        return TARGET / "cases" / "-".join(case["id"] for case in cases), cases
    return TARGET, CASES


def functional(args, run_dir, cases):
    maven = executable("mvn", "MAVEN_BIN", ".tools/apache-maven-*/bin/mvn.cmd" if os.name == "nt"
                       else ".tools/apache-maven-*/bin/mvn")
    for path in [*run_dir.glob("surefire-reports/TEST-*.xml"), *run_dir.glob("evidence/screenshots/TC-*.png"),
                 *run_dir.glob("retry/surefire-reports/TEST-*.xml")]:
        path.unlink()
    command = [maven, "-B", "-ntp", *local_maven_repo(), f"-Dshop.url={args.url}",
               f"-Dheadless={str(args.headless).lower()}"]
    classes = {}
    for case in cases:
        classes.setdefault(case["test_class"], []).append(case["method"])
    selectors = [name + "#" + "+".join(methods) if args.case else name for name, methods in classes.items()]
    command += ["-Dtest=" + ",".join(selectors)]
    if run_dir != TARGET:
        command += [f"-Dshop.surefire.reports={(run_dir / 'surefire-reports').relative_to(ROOT).as_posix()}",
                    f"-Dshop.evidence={(run_dir / 'evidence').relative_to(ROOT).as_posix()}"]
    requested = {case["id"] for case in cases}
    record = {"url": args.url, "requested": sorted(requested), "headless": args.headless,
              "started": datetime.now().astimezone().isoformat()}
    write_json("functional-run.json", record, run_dir)
    print(f"Running Selenium in Chrome against {args.url}  |  {len(requested)} cases", flush=True)
    driver_env = {}
    if os.name == "nt":
        driver_cache = ROOT / ".tools/selenium"
        driver_cache.mkdir(parents=True, exist_ok=True)
        driver_env["SE_CACHE_PATH"] = str(driver_cache)
        driver_env["SE_AVOID_STATS"] = "true"
    start = perf_counter()
    status = run([*command, "test"], run_dir / "logs/selenium.log", driver_env)
    record["wall_seconds"] = round(perf_counter() - start, 3)
    write_json("functional-run.json", record, run_dir)
    results = functional_results(run_dir)
    lines, counts = functional_summary(results, requested)
    print("\n".join(lines))
    return status or int(counts.get("PASS", 0) != len(requested))


def functional_summary(results, requested):
    lines = ["", "=" * 92, "SELENIUM  /  FUNCTIONAL TEST RESULTS", "=" * 92]
    scenario = None
    for case in CASES:
        if case["id"] not in requested:
            continue
        if scenario != case["scenario"]:
            scenario = case["scenario"]
            lines.extend(["", case["scenario"], f"{'CASE':<8} {'TEST':<56} {'STATUS':<12} {'SECONDS':>8}"])
        result = results.get(case["id"], {})
        duration = result.get("time", "-")
        lines.append(f"{case['id']:<8} {case['title']:<56} {result.get('status', 'NOT RUN'):<12} {duration:>8}")
    counts = Counter(results.get(case, {}).get("status", "NOT RUN") for case in requested)
    lines.extend(["", " | ".join(f"{count} {label}" for label, count in sorted(counts.items()))])
    retries = [case for case in requested if "initial_status" in results.get(case, {})]
    for case in sorted(retries):
        lines.append(f"{case} retried in isolation. Original result and retry evidence are in the HTML report.")
    return lines, counts


def scenario_transcript(run_dir):
    if run_dir.parent != TARGET / "scenarios":
        return None
    return ROOT / "src" / SCENARIO_FOLDERS[run_dir.name] / "Output" / "selenium-terminal.txt"


def functional_results(run_dir=TARGET):
    methods = {case["method"]: case["id"] for case in CASES}
    output = {}
    files = [*run_dir.glob("surefire-reports/TEST-*.xml"), *run_dir.glob("retry/surefire-reports/TEST-*.xml")]
    for file in files:
        retry = file.parent.parent.name == "retry"
        for test in ET.parse(file).iter("testcase"):
            case_id = methods.get(test.get("name", ""))
            if not case_id:
                continue
            status, message = "PASS", ""
            for tag, description in (("failure", "FAIL"), ("error", "ERROR"), ("skipped", "SKIPPED")):
                element = test.find(tag)
                if element is not None:
                    status = description
                    message = (element.get("message") or element.text or "").split("\n")[0]
                    break
            if "Cloudflare verification page" in message:
                status = "BLOCKED"
            result = {"status": status, "time": test.get("time", "0"), "message": message}
            if retry:
                previous = output.get(case_id, {})
                result["initial_status"] = previous.get("status", "NOT RUN")
                result["initial_message"] = previous.get("message", "")
                result["screenshot"] = f"retry/evidence/screenshots/{case_id}.png"
            output[case_id] = result
    return output


def write_json(name, value, run_dir=TARGET):
    reports = run_dir / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def read_json(name, run_dir=TARGET):
    path = run_dir / "reports" / name
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def percentile(values, fraction):
    from math import ceil
    return sorted(values)[ceil(len(values) * fraction) - 1] if values else None


def summarize_load(jtl):
    with jtl.open(encoding="utf-8-sig", newline="") as result_file:
        rows = list(csv.DictReader(result_file))
    if not rows:
        return {}
    def stats(samples):
        elapsed = [int(row["elapsed"]) for row in samples]
        passed = sum(row["success"].strip().lower() == "true" for row in samples)
        if not elapsed:
            return {"count": 0, "passed": 0, "failed": 0, "success_pct": 0, "mean_ms": None, "p95_ms": None}
        return {"count": len(elapsed), "passed": passed, "failed": len(elapsed) - passed,
                "success_pct": 100 * passed / len(elapsed),
                "mean_ms": sum(elapsed) / len(elapsed), "p95_ms": percentile(elapsed, .95)}
    metrics = stats(rows)
    first = min(int(row["timeStamp"]) for row in rows)
    last = max(int(row["timeStamp"]) + int(row["elapsed"]) for row in rows)
    metrics["requests_per_second"] = len(rows) * 1000 / max(1, last - first)
    metrics["endpoints"] = {name: stats([row for row in rows if row["label"] == name]) for name in ROUTES}
    metrics["gate_passed"] = (metrics["count"] == 500 and metrics["passed"] >= 475
                              and all(data["count"] == 100 for data in metrics["endpoints"].values()))
    return metrics


def load_test(args):
    jmeter = executable("jmeter", "JMETER_BIN", ".tools/apache-jmeter-*/bin/jmeter.bat" if os.name == "nt"
                        else ".tools/apache-jmeter-*/bin/jmeter")
    server = None
    if args.staging:
        endpoint = urlsplit(args.staging)
        if (endpoint.scheme not in ("http", "https") or not endpoint.hostname or endpoint.username
                or endpoint.path not in ("", "/") or endpoint.query or endpoint.fragment):
            raise SystemExit("Provide an authorized staging origin such as https://staging.example.test.")
        if endpoint.hostname.lower().rstrip(".") in {"automationexercise.com", "www.automationexercise.com"}:
            raise SystemExit("Use the local fixture or a separate authorized staging deployment.")
        scheme, host, port = endpoint.scheme, endpoint.hostname, endpoint.port or (443 if endpoint.scheme == "https" else 80)
        target = "Staging deployment"
    else:
        server = ThreadingHTTPServer(("127.0.0.1", 0), StorefrontFixture)
        Thread(target=server.serve_forever, daemon=True).start()
        scheme, host, port = "http", "127.0.0.1", server.server_port
        target = "Local storefront fixture"
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    output = TARGET / "jmeter" / stamp
    output.mkdir(parents=True)
    jtl = output / "samples.jtl"
    dashboard = output / "dashboard"
    log = output / "jmeter.log"
    origin = f"{scheme}://{host}:{port}"
    record = {"target": target, "url": origin, "log": log.relative_to(TARGET).as_posix(),
              "started": datetime.now().astimezone().isoformat()}
    write_json("load-run.json", record)
    print(f"Running JMeter against {target} ({origin})\n10 users x 10 iterations x 5 requests", flush=True)
    try:
        status = run([jmeter, "-n", "-t", str(ROOT / "jmeter/storefront-load.jmx"),
                      "-l", str(jtl), "-j", str(output / "engine.log"), "-e", "-o", str(dashboard),
                      f"-Jshop.host={host}", f"-Jshop.port={port}", f"-Jshop.protocol={scheme}",
                      "-Jhttpclient4.retrycount=0"], log)
    finally:
        if server:
            server.shutdown()
            server.server_close()
    metrics = summarize_load(jtl) if jtl.is_file() else {}
    record.update(metrics)
    record["exit_code"] = status
    if (dashboard / "index.html").is_file():
        record["dashboard"] = (dashboard / "index.html").relative_to(TARGET).as_posix()
    if jtl.is_file():
        record["samples"] = jtl.relative_to(TARGET).as_posix()
    write_json("load-run.json", record)
    if not metrics:
        print(f"No JMeter samples available. See {log.relative_to(ROOT)}")
        return status or 1
    print("\n" + "=" * 79)
    print("JMETER  /  LOAD AND PERFORMANCE RESULTS")
    print("=" * 79)
    print(f"{'ENDPOINT':<22} {'REQUESTS':>9} {'PASSED':>7} {'SUCCESS':>9} {'MEAN MS':>9} {'P95 MS':>9}")
    for name, data in [*metrics["endpoints"].items(), ("TOTAL", metrics)]:
        mean = f"{data['mean_ms']:.2f}" if data["mean_ms"] is not None else "-"
        p95 = data["p95_ms"] if data["p95_ms"] is not None else "-"
        print(f"{name:<22} {data['count']:>9} {data['passed']:>7} {data['success_pct']:>8.2f}% "
              f"{mean:>9} {p95:>9}")
    print(f"\nThroughput: {metrics['requests_per_second']:.2f} requests/second")
    print(f"Success gate (500 total, at least 475 passed): {'PASS' if metrics['gate_passed'] else 'FAIL'}")
    if record.get("dashboard"):
        print(f"JMeter dashboard: {(dashboard / 'index.html').relative_to(ROOT)}")
    else:
        print(f"Dashboard unavailable. See {log.relative_to(ROOT)}")
    print("Combined HTML report: target/reports/index.html")
    return status or int(not metrics["gate_passed"] or not record.get("dashboard"))


def report(run_dir=TARGET):
    output = []
    def add(markup):
        output.append(markup)
    def link(target, label):
        return f'<a href="{escape(target, quote=True)}">{escape(label)}</a>'
    report_dir = run_dir / "reports"
    results = functional_results(run_dir)
    browser = read_json("functional-run.json", run_dir)
    load = read_json("load-run.json")
    cases = CASES
    if browser:
        requested = browser["requested"]
        if run_dir != TARGET:
            cases = [case for case in CASES if case["id"] in requested]
        lines, _ = functional_summary(results, requested)
        heading = f"Running Selenium in Chrome against {browser['url']}  |  {len(requested)} cases"
        text = "\n".join([heading, *lines]) + "\n"
        (run_dir / "selenium-terminal.txt").write_text(text, encoding="utf-8")
        transcript = scenario_transcript(run_dir)
        if transcript:
            transcript.parent.mkdir(parents=True, exist_ok=True)
            transcript.write_text(text, encoding="utf-8")
    add("""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Automation Exercise | Test report</title>
<style>
body{margin:0;background:#edf2f7;color:#172638;font:16px/1.55 system-ui,sans-serif}main{max-width:1050px;margin:2.5rem auto;padding:0 1rem}
header,.panel{background:white;border:1px solid #cfd9e4;border-radius:14px;padding:1.4rem 1.6rem;margin-bottom:1rem}header{background:#142b43;color:white}
h1,h2,h3,p{margin:0 0 .6rem}h1{font-size:2.25rem;line-height:1.1}h3{margin-top:1.1rem}
p:last-child{margin-bottom:0}a{color:#155381}header a{color:#d0eaff}.meta{color:#45617b}article{padding:.75rem 0;border-top:1px solid #dce4ec}
article p{margin-bottom:.24rem}.badge{font-weight:700;color:#7e3500}.pass{color:#136344}.scroll{overflow-x:auto}
table{width:100%;border-collapse:collapse}td,th{text-align:right;border-bottom:1px solid #dce4ec;padding:.45rem}td:first-child,th:first-child{text-align:left}
@media print{body{background:white}main{margin:0;max-width:none}article{break-inside:avoid}.panel{box-shadow:none}header{background:white;color:#172638}header a{color:#155381}}
</style></head><body><main>
<header><p>SOFTWARE VERIFICATION AND VALIDATION</p><h1>Automation Exercise</h1>
<p>Selenium WebDriver functional coverage and Apache JMeter load testing</p></header>""")
    counts = Counter(results.get(case["id"], {}).get("status", "NOT RUN") for case in cases)
    add('<section class="panel"><h2>Selenium execution</h2>')
    add(f"<p>{len(cases)} planned tests. {', '.join(f'{number} {status}' for status, number in sorted(counts.items()))}.</p>")
    if browser:
        add(f"<p><strong>Target</strong> {escape(browser['url'])}.</p>")
        if "wall_seconds" in browser:
            add(f'<p><strong>Selenium and Maven wall time</strong> {browser["wall_seconds"]:.3f} seconds.</p>')
        if (run_dir / "logs/selenium.log").is_file():
            add(f'<p>{link("../logs/selenium.log", "Raw Selenium execution log")}</p>')
        if any("initial_status" in result for result in results.values()):
            add(f'<p>The summary uses the latest result for retried cases. '
                f'{link("../retry/selenium.log", "Isolated retry log")}</p>')
    add("</section>")
    add('<section class="panel"><h2>JMeter load and performance</h2>')
    add("<p>10 users, 10 iterations per user, and five GET requests per iteration. The plan uses a "
        "5-second ramp-up and a 500 ms timer before each request. Every sample checks HTTP 200 and a route-specific body marker.</p>")
    if load:
        add(f"<p><strong>Target</strong> {escape(load['target'])} ({escape(load['url'])}).</p>")
        if load["target"] == "Local storefront fixture":
            add("<p>The fixture serves five representative routes over loopback. These measurements describe its HTTP responses on this machine. Public-site capacity was outside this run.</p>")
        if "count" in load:
            add(f"<p><strong>{load['passed']}/{load['count']} successful ({load['success_pct']:.2f}%). "
                f"95% gate {'passed' if load['gate_passed'] else 'failed'}.</strong> "
                f"Throughput was {load['requests_per_second']:.2f} requests/second.</p>")
            add('<div class="scroll"><table><thead><tr><th>Endpoint</th><th>Requests</th><th>Passed</th><th>Failed</th>'
                '<th>Success</th><th>Mean (ms)</th><th>P95 (ms)</th></tr></thead><tbody>')
            for name, item in [*load["endpoints"].items(), ("Total", load)]:
                mean = f'{item["mean_ms"]:.2f}' if item["mean_ms"] is not None else "-"
                add(f"<tr><td>{escape(name)}</td><td>{item['count']}</td><td>{item['passed']}</td><td>{item['failed']}</td>"
                    f"<td>{item['success_pct']:.2f}%</td><td>{mean}</td><td>{item['p95_ms'] if item['p95_ms'] is not None else '-'}</td></tr>")
            add("</tbody></table></div>")
        else:
            add("<p>No sample results available.</p>")
        links = [link(Path(os.path.relpath(TARGET / load[key], report_dir)).as_posix(), label) for key, label in
                 [("dashboard", "JMeter dashboard"), ("samples", "Raw samples"), ("log", "Execution log")]
                 if key in load and (TARGET / load[key]).is_file()]
        add("<p>" + " · ".join(links) + "</p>")
    else:
        add("<p>Execution pending. Acceptance requires exactly 500 samples and at least 475 successful samples.</p>")
    add("</section>")
    for index, case in enumerate(cases):
        if index == 0 or cases[index - 1]["scenario"] != case["scenario"]:
            add(f'<section class="panel"><h2>{escape(case["scenario"])}</h2>')
        case_id = case["id"]
        result = results.get(case_id, {})
        status = result.get("status", "NOT RUN")
        style = "badge pass" if status == "PASS" else "badge"
        add(f'<article><h3>{case_id} · {escape(case["title"])}</h3>')
        add(f'<p class="meta">Automation Exercise case {case["source"]} · <span class="{style}">{status}</span></p>')
        add(f'<p><strong>Steps</strong> {escape(case["steps"])}</p>')
        add(f'<p><strong>Expected</strong> {escape(case["expected"])}</p>')
        if result.get("message"):
            add(f'<p><strong>Observed</strong> {escape(result["message"])}</p>')
        if "initial_status" in result:
            add(f'<p><strong>Original attempt</strong> {escape(result["initial_status"])}. '
                f'{escape(result["initial_message"])} '
                + link(f"../evidence/screenshots/{case_id}.png", "Original browser screenshot") + "</p>")
        png = run_dir / result.get("screenshot", f"evidence/screenshots/{case_id}.png")
        if png.is_file():
            add(f'<p>{link("../" + png.relative_to(run_dir).as_posix(), "Browser screenshot")}</p>')
        add("</article>")
        if index == len(cases) - 1 or case["scenario"] != cases[index + 1]["scenario"]:
            add("</section>")
    add('<section class="panel"><h2>References</h2><p>'
        + link("https://automationexercise.com/test_cases", "Automation Exercise practice cases") + " · "
        + link("https://www.selenium.dev/documentation/webdriver/", "Selenium WebDriver") + " · "
        + link("https://jmeter.apache.org/usermanual/generating-dashboard.html", "JMeter dashboard guide") +
        "</p></section></main></body></html>")
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / "index.html").write_text("\n".join(output) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    selenium = commands.add_parser("selenium")
    selenium.add_argument("--headless", action="store_true")
    selenium.add_argument("--url", default="https://automationexercise.com")
    scope = selenium.add_mutually_exclusive_group()
    scope.add_argument("--case", type=int, choices=range(1, 26), action="append")
    scope.add_argument("--scenario", choices=SCENARIOS)
    load = commands.add_parser("load")
    load.add_argument("--staging", help="Origin of an authorized private staging deployment.")
    commands.add_parser("report")
    args = parser.parse_args(argv)
    status = 0
    run_dir = TARGET
    try:
        if args.command == "selenium":
            run_dir, cases = functional_scope(args)
            status = functional(args, run_dir, cases)
        elif args.command == "load":
            status = load_test(args)
    finally:
        report(run_dir)
    return status


if __name__ == "__main__":
    sys.exit(main())
