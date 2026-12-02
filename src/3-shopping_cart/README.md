# 3. Shopping cart

This scenario runs TC-11 through TC-15 on [Automation Exercise](https://automationexercise.com/) using Java, JUnit and Selenium WebDriver. Python launches Maven and formats the results.

## Run this scenario

Install the prerequisites in the [project README](../../README.md#setup). Run the following in PowerShell from the project folder.

```powershell
python 'src/3-shopping_cart/run.py'
```

Add `--headless` to run Chrome without opening a visible window. From this scenario folder, run `python run.py`.

## Test cases

- **TC-11 · Add two products and verify totals** (practice case 12). Add Blue Top from the catalog, dismiss the first add-to-cart dialog, add Men Tshirt, and open the cart from the second dialog. The cart contains exactly two rows, Blue Top and Men Tshirt. Each row has quantity 1, a positive unit price, and a line total equal to unit price multiplied by quantity.
- **TC-12 · Preserve the selected quantity** (practice case 13). Open the Blue Top product detail page, enter 4 in the quantity field, add it to the cart, and open the cart. The Blue Top row shows quantity 4 and a positive unit price. The line total equals four times that price.
- **TC-13 · Remove a product from the cart** (practice case 17). Add one Blue Top from its detail page, open the cart, and click the remove control on its row. The Blue Top row becomes invisible and the cart displays Cart is empty.
- **TC-14 · Keep the cart after login** (practice case 20). Create a temporary account and sign out. Search for Blue Top, add one as a guest, verify its cart row, then sign in with the same account and reopen the cart. The header confirms sign-in. Before and after sign-in, the cart shows Blue Top with quantity 1, a positive unit price, and a line total consistent with that quantity.
- **TC-15 · Add a recommended product** (practice case 22). Open the home page and choose Add to cart for a visible item in the active Recommended Items carousel slide. Record its product ID and name, then open the cart. The cart row for the selected ID shows the recorded name, quantity 1, a positive unit price, and a line total consistent with the quantity.

## Code and results

- [Java test class](Code/Tests/ShoppingCartTest.java) contains the five test methods.
- [Python launcher](run.py) runs this scenario and prints each case ID, status, and duration in seconds.
- [Latest terminal transcript](Output/selenium-terminal.txt) is overwritten on each scenario run.
- The scenario HTML report, JUnit XML, logs, and browser screenshots are saved under `target/scenarios/cart/`. [Open the HTML report](../../target/scenarios/cart/reports/index.html)
