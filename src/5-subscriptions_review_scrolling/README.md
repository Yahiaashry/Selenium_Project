# 5. Subscriptions, review and scrolling

This scenario runs TC-21 through TC-25 on [Automation Exercise](https://automationexercise.com/) using Java, JUnit and Selenium WebDriver. Python launches Maven and formats the results.

## Run this scenario

Install the prerequisites in the [project README](../../README.md#setup). Run the following in PowerShell from the project folder.

```powershell
python 'src/5-subscriptions_review_scrolling/run.py'
```

Add `--headless` to run Chrome without opening a visible window. From this scenario folder, run `python run.py`.

## Test cases

- **TC-21 · Subscribe from the home page** (practice case 10). Open the home page, locate the Subscription section in its footer, and submit a unique example.test email. The footer displays "You have been successfully subscribed!"
- **TC-22 · Subscribe from the cart page** (practice case 11). Open /view_cart, locate the Subscription section in the cart footer, and submit a unique example.test email. The cart footer displays "You have been successfully subscribed!"
- **TC-23 · Submit a demo product review** (practice case 21). Open the Blue Top detail page, locate Write Your Review, and submit the coursework name, a unique example.test email, and the demo review. The product review section displays Thank you for your review.
- **TC-24 · Scroll back with the arrow** (practice case 25). Open the home page and scroll down to the Subscription footer. Verify the page is below the top, then click the back-to-top arrow. The vertical scroll position returns to zero and the active home carousel heading is visible.
- **TC-25 · Scroll back without the arrow** (practice case 26). Open the home page and scroll down to the Subscription footer. Verify the page is below the top, then call window.scrollTo(0, 0). The vertical scroll position returns to zero and the active home carousel heading is visible.

## Code and results

- [Java test class](Code/Tests/SubscriptionsReviewScrollingTest.java) contains the five test methods.
- [Python launcher](run.py) runs this scenario and prints each case ID, status, and duration in seconds.
- [Latest terminal transcript](Output/selenium-terminal.txt) is overwritten on each scenario run.
- The scenario HTML report, JUnit XML, logs, and browser screenshots are saved under `target/scenarios/subscriptions/`. [Open the HTML report](../../target/scenarios/subscriptions/reports/index.html)
