# Automated E-Commerce Website Testing Using Selenium and Java

Software Verification and Validation final project. This project uses Selenium WebDriver in Java to check the core shopping flows on [Automation Exercise](https://automationexercise.com/). It contains 25 JUnit tests split into five scenarios. Python runs the Java tests through Maven and formats the results for the terminal and HTML reports. Apache JMeter provides a separate load and performance run.

## Assignment requirements and deliverables

The provided **Final Project.pdf** requires functional coverage, a Page Object Model framework, test setup and teardown, assertions, waits, an HTML or XML test report, and a README with an overview, setup instructions, and run commands. Screenshots and logging are optional in the brief and included here as evidence.

- **Valid and invalid login** is covered by TC-02 and TC-03.
- **Product search and filtering** is covered by TC-08 for keyword search, TC-09 for categories, and TC-10 for brands.
- **Adding and removing cart items** is covered by TC-11 and TC-13. TC-12 also checks quantity and line totals.
- **Checkout and order confirmation** are covered by TC-16 through TC-18. TC-19 checks billing and delivery addresses, and TC-20 verifies the downloaded invoice against the checkout amount.
- **Page Object Model** is in [Pages](src/test/java/coursework/Pages). The numbered scenario folders contain `Code/Tests/` classes. The shared [Tests](src/test/java/coursework/Tests) package provides JUnit setup and teardown, and [Utils](src/test/java/coursework/Utils) contains the WebDriver helper.
- **Assertions and explicit waits** verify visible text, URLs, cart quantities, order details, and invoice contents. The lifecycle captures browser screenshots and cleans up temporary demo accounts.
- **Test report** is available in [HTML](target/reports/index.html). JUnit also writes [XML results](target/surefire-reports/). The report describes all 25 cases and links to their screenshots.
- **Overview, setup, and run instructions** are in this README and the five scenario READMEs below.

## Setup

1. Install Java 17 or newer, Python 3.10 or newer, Google Chrome, and Apache Maven. Install Apache JMeter 5.6.3 to run the performance plan.
2. Put Maven and JMeter on PATH or extract their distributions into `.tools/` in the project folder. On Windows you can use `MAVEN_BIN` and `JMETER_BIN` to point to the respective `.cmd` and `.bat` files.
3. If Maven cannot find Java, set `JAVA_HOME` to your JDK folder. The runner also checks standard Windows JDK locations.
4. Open PowerShell in the project folder. The first run may need internet access to download dependencies and a matching ChromeDriver through Selenium Manager. Live Selenium tests also need access to Automation Exercise.

Check your prerequisites with these commands.

```powershell
java -version
python --version
mvn -version
jmeter -v
```

If Maven or JMeter is installed in `.tools/`, the Python runner can locate it even when the command is outside PATH.

## Run the full Selenium suite

```powershell
python run_tests.py selenium
```

Chrome is visible by default. For headless execution or a focused test, use the appropriate command below.

```powershell
python run_tests.py selenium --headless
python run_tests.py selenium --case 12 --headless
```

Repeat `--case` to select multiple IDs. Each result row shows the case ID, title, status, and duration in seconds. The HTML report records the wall time of Selenium and Maven, including browser setup, test execution, and teardown.

### Measured runtime

On December 2, 2026, the headless run passed all 25 live tests in **206.027 seconds** of Selenium and Maven wall time. Ten cases finished in under five seconds individually. The sum of the recorded case times was **201.051 seconds**, compared with **354.170 seconds** in the earlier scenario reports. Site response times varied across those runs. The full live suite exceeded the five-second target. [Saved run transcript](target/selenium-terminal.txt)

## Run one scenario

From the project folder, run the command for the scenario you want.

```powershell
python 'src/1-account_regitartion/run.py'
python 'src/2-store_navigation/run.py'
python 'src/3-shopping_cart/run.py'
python 'src/4-checkout_orders/run.py'
python 'src/5-subscriptions_review_scrolling/run.py'
```

1. [Account and authentication](src/1-account_regitartion/README.md) covers TC-01 through TC-05.
2. [Store navigation and discovery](src/2-store_navigation/README.md) covers TC-06 through TC-10.
3. [Shopping cart](src/3-shopping_cart/README.md) covers TC-11 through TC-15.
4. [Checkout and orders](src/4-checkout_orders/README.md) covers TC-16 through TC-20.
5. [Subscriptions, review, and scrolling](src/5-subscriptions_review_scrolling/README.md) covers TC-21 through TC-25.

Each scenario folder contains `Code/Tests/`, `run.py`, and `Output/selenium-terminal.txt`. A scenario run overwrites its transcript and prints the same test results in PowerShell. The case screenshots, JUnit XML, HTML report, and log are saved under `target/scenarios/<scenario-key>/`. The keys are `account`, `navigation`, `cart`, `checkout`, and `subscriptions`. You can also select a group directly with `python run_tests.py selenium --scenario account`. Single-case selections save under `target/cases/`.

## Framework and test data

Each scenario runs sequentially and can reuse one Chrome process. Every case after the first opens a fresh tab, clears cookies and storefront site storage, and uses its own download directory. Explicit waits poll for the exact condition a step needs. Product tests that begin on a known detail page go directly to it. The catalog navigation case still opens a product using its visible link.

Tests use unique demo email addresses and fictional customer and payment details. Account-dependent cases create their own account and attempt to remove it during teardown. The suite draws on 25 of the 26 published practice cases, including both scrolling cases. It omits the contact form submission. Test identifiers, explanations, and expected outcomes are listed in [cases.json](reports/cases.json).

## JMeter load and performance

JMeter is an additional coursework deliverable. It runs separately from Selenium.

```powershell
python run_tests.py load | Tee-Object -FilePath target/jmeter-terminal.txt
```

The [JMeter plan](jmeter/storefront-load.jmx) runs ten virtual users through ten iterations of five read-only routes. Each route contributes 100 requests for a total of 500. The plan uses a five-second ramp-up and a 500 ms timer before each request. Each sample checks HTTP 200 and an expected body marker. The run passes if it records exactly 500 samples, with at least 475 successful requests and 100 samples per route.

The saved JMeter run achieved **500 successful requests out of 500 (100%)**, above the 95% requirement. The default target is the local storefront fixture. Its metrics describe that fixture on the test machine. The combined HTML report links to the Apache JMeter dashboard and raw JTL data. For a private deployment you are authorized to load-test, use `python run_tests.py load --staging https://your-staging-host.example`.

## Evidence and submission

- Submit the source code, `pom.xml`, the Python launchers, this README, and the scenario READMEs.
- Include the saved [combined HTML report](target/reports/index.html) and its linked files so the screenshots, execution log, and JMeter dashboard open from the submitted copy. The full-suite JUnit XML is in `target/surefire-reports/`.
- If submitting through Git, include the generated report and evidence explicitly in the submission package. The project ignores `target/` in Git.
- Review the terminal summaries in the five scenario `Output/` folders and the full-suite transcript at `target/selenium-terminal.txt`. To regenerate the combined HTML from the existing evidence, run `python run_tests.py report`.
- Run `python reports/build_pdf.py` with ReportLab installed to build the final PDF from the saved results. It writes to `output/pdf/`. To add contributor details to the cover, create a local `reports/contributors.local.json` containing a JSON list of objects with `name` and `student_id` fields. Pass terminal screenshot paths as arguments to append them. Local student details, screenshots, and generated reports are excluded from Git.

## References

- [Automation Exercise practice cases](https://automationexercise.com/test_cases)
- [Selenium WebDriver documentation](https://www.selenium.dev/documentation/webdriver/)
- [Apache JMeter dashboard guide](https://jmeter.apache.org/usermanual/generating-dashboard.html)
