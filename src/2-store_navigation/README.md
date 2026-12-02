# 2. Store navigation and discovery

This scenario runs TC-06 through TC-10 on [Automation Exercise](https://automationexercise.com/) using Java, JUnit and Selenium WebDriver. Python launches Maven and formats the results.

## Run this scenario

Install the prerequisites in the [project README](../../README.md#setup). Run the following in PowerShell from the project folder.

```powershell
python 'src/2-store_navigation/run.py'
```

Add `--headless` to run Chrome without opening a visible window. From this scenario folder, run `python run.py`.

## Test cases

- **TC-06 · Open the practice test-case page** (practice case 7). Open the home page and follow the Test Cases link in the header. The URL path is /test_cases and the page contains the Test Case 1: Register User entry.
- **TC-07 · Browse products and inspect details** (practice case 8). Open Products, read the name shown on the first catalog card, and follow that card's View Product link. The detail heading matches the catalog card name. The detail panel contains Category, Rs., Availability, Condition, and Brand.
- **TC-08 · Search for a product** (practice case 9). Open Products, enter Blue Top in the search field, and submit the search. The Searched Products heading appears, at least one product name is visible, and every returned product-name element contains Blue Top, ignoring capitalization.
- **TC-09 · Switch between women and men categories** (practice case 18). From the home page, expand Women and choose Dress. Then expand Men and choose Tshirts. The first page is /category_products/1 with the Women - Dress Products heading. The second is /category_products/3 with the Men - Tshirts Products heading. Both show a product name.
- **TC-10 · Switch between product brands** (practice case 19). In the Products sidebar, select Polo and then H&M. The catalog shows Brand - Polo Products and then Brand - H&M Products. A product name is visible after each selection.

## Code and results

- [Java test class](Code/Tests/StoreNavigationTest.java) contains the five test methods.
- [Python launcher](run.py) runs this scenario and prints each case ID, status, and duration in seconds.
- [Latest terminal transcript](Output/selenium-terminal.txt) is overwritten on each scenario run.
- The scenario HTML report, JUnit XML, logs, and browser screenshots are saved under `target/scenarios/navigation/`. [Open the HTML report](../../target/scenarios/navigation/reports/index.html)
