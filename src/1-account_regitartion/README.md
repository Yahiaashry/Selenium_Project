# 1. Account and authentication

This scenario runs TC-01 through TC-05 on [Automation Exercise](https://automationexercise.com/) using Java, JUnit and Selenium WebDriver. Python launches Maven and formats the results.

## Run this scenario

Install the prerequisites in the [project README](../../README.md#setup). Run the following in PowerShell from the project folder.

```powershell
python 'src/1-account_regitartion/run.py'
```

Add `--headless` to run Chrome without opening a visible window. From this scenario folder, run `python run.py`.

## Test cases

- **TC-01 · Register and delete an account** (practice case 1). Start signup with a unique example.test email. Fill the account and delivery form, create the account, continue to the storefront, and select Delete Account. The page displays "Account Created!", the header displays "Logged in as Jamie" with Logout visible, and the deletion page displays "Account Deleted!"
- **TC-02 · Sign in with valid credentials** (practice case 2). Create a temporary account, use Logout, then submit the same email and password on the login form. After sign-in, the header displays Logged in as Jamie and the Logout control is visible.
- **TC-03 · Reject invalid credentials** (practice case 3). Open the login form and submit a newly generated email that was never registered, along with the demo password. The visible login form displays "Your email or password is incorrect!"
- **TC-04 · Sign out** (practice case 4). Create a temporary account and use Logout in the storefront header. The browser returns to /login, the Login to your account heading is visible, and the Logout link is absent.
- **TC-05 · Reject duplicate registration** (practice case 5). Create an account, sign out, and submit the signup form again with the same name and registered email. The visible signup form displays "Email Address already exist!"

## Code and results

- [Java test class](Code/Tests/AccountRegistrationTest.java) contains the five test methods.
- [Python launcher](run.py) runs this scenario and prints each case ID, status, and duration in seconds.
- [Latest terminal transcript](Output/selenium-terminal.txt) is overwritten on each scenario run.
- The scenario HTML report, JUnit XML, logs, and browser screenshots are saved under `target/scenarios/account/`. [Open the HTML report](../../target/scenarios/account/reports/index.html)
