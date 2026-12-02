# 4. Checkout and orders

This scenario runs TC-16 through TC-20 on [Automation Exercise](https://automationexercise.com/) using Java, JUnit and Selenium WebDriver. Python launches Maven and formats the results.

## Run this scenario

Install the prerequisites in the [project README](../../README.md#setup). Run the following in PowerShell from the project folder.

```powershell
python 'src/4-checkout_orders/run.py'
```

Add `--headless` to run Chrome without opening a visible window. From this scenario folder, run `python run.py`.

## Test cases

- **TC-16 · Order after registering at checkout** (practice case 14). Add one Blue Top as a guest, start checkout, and use the Register / Login link in the checkout dialog to create an account. Return to the cart, proceed to checkout, and submit demo payment details. Checkout opens at /checkout, shows Review Your Order, and still contains the Blue Top row with quantity 1 and a correct line total. Payment shows "Order Placed!" and confirmation text.
- **TC-17 · Order with a newly registered account** (practice case 15). Create an account before adding one Blue Top. Open checkout and submit the demo payment form. The review page shows one Blue Top with a positive unit price and correct line total. The confirmation page shows "Order Placed!" and contains the word confirmed.
- **TC-18 · Order after signing in** (practice case 16). Create an account, sign out, sign in again, then add one Blue Top and submit the demo payment form at checkout. The header confirms sign-in, the order review contains the expected Blue Top row, and the confirmation page shows "Order Placed!" and contains the word confirmed.
- **TC-19 · Verify billing and delivery addresses** (practice case 23). Register with the demo delivery details, add one Blue Top, and open order review. Inspect the delivery and billing blocks. Both blocks show Jamie Tester, 12 Test Lane, Test City, Test State, 12345, Canada, and 5550101234. Order review also shows the expected cart row.
- **TC-20 · Download the demo invoice** (practice case 24). Register, add one Blue Top, capture its checkout line total, submit a demo order, then use Download Invoice. A nonempty invoice.txt is downloaded. Its text contains Jamie Tester and a purchase amount equal to the Blue Top line total captured at checkout.

## Code and results

- [Java test class](Code/Tests/CheckoutOrdersTest.java) contains the five test methods.
- [Python launcher](run.py) runs this scenario and prints each case ID, status, and duration in seconds.
- [Latest terminal transcript](Output/selenium-terminal.txt) is overwritten on each scenario run.
- The scenario HTML report, JUnit XML, logs, and browser screenshots are saved under `target/scenarios/checkout/`. [Open the HTML report](../../target/scenarios/checkout/reports/index.html)
