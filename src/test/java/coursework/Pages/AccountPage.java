package coursework.Pages;

import coursework.Utils.Browser;
import org.openqa.selenium.By;
import org.openqa.selenium.support.ui.Select;
import java.util.UUID;
import static coursework.Utils.Browser.css;

public final class AccountPage {
    private final Browser browser;

    public record Account(String email, String password) {}
    private static final By LOGOUT = css("header a[href='/logout']");
    private static final By DELETE_ACCOUNT = css("header a[href='/delete_account']");
    private Account temporaryAccount;

    public boolean signedIn() { return !browser.driver().findElements(LOGOUT).isEmpty(); }

    public void cleanUp() {
        if (temporaryAccount == null) return;
        try {
            if (browser.driver().findElements(DELETE_ACCOUNT).isEmpty()) login(temporaryAccount);
            deleteAccount();
        } finally {
            temporaryAccount = null;
        }
    }

    public AccountPage(Browser browser) {
        this.browser = browser;
    }

    public Account account() {
        return new Account("selenium-" + UUID.randomUUID() + "@example.test", "Coursework-Password-42!");
    }

    public void startSignup(Account account) {
        browser.fill(css("[data-qa=signup-name]"), "Jamie");
        browser.fill(css("[data-qa=signup-email]"), account.email());
        browser.click(css("[data-qa=signup-button]"));
    }

    public void register(Account account) {
        browser.nav("/login");
        registerFromSignup(account);
    }

    public void registerFromSignup(Account account) {
        startSignup(account);
        browser.contains(css(".login-form h2"), "Enter Account Information");
        browser.click(css("#id_gender1"));
        browser.fill(css("#password"), account.password());
        new Select(browser.visible(css("#days"))).selectByValue("12");
        new Select(browser.visible(css("#months"))).selectByValue("5");
        new Select(browser.visible(css("#years"))).selectByValue("2000");
        browser.click(css("#newsletter"));
        browser.click(css("#optin"));
        browser.fill(css("#first_name"), "Jamie");
        browser.fill(css("#last_name"), "Tester");
        browser.fill(css("#address1"), "12 Test Lane");
        new Select(browser.visible(css("#country"))).selectByVisibleText("Canada");
        browser.fill(css("#state"), "Test State");
        browser.fill(css("#city"), "Test City");
        browser.fill(css("#zipcode"), "12345");
        browser.fill(css("#mobile_number"), "5550101234");
        browser.click(css("[data-qa=create-account]"));
        browser.contains(css("[data-qa=account-created]"), "Account Created!");
        temporaryAccount = account;
        browser.click(css("[data-qa=continue-button]"));
        loggedIn();
    }

    public void login(Account account) {
        browser.nav("/login");
        browser.fill(css("[data-qa=login-email]"), account.email());
        browser.fill(css("[data-qa=login-password]"), account.password());
        browser.click(css("[data-qa=login-button]"));
    }

    public void loggedIn() {
        browser.contains(css("#header .shop-menu"), "Logged in as Jamie");
        browser.visible(LOGOUT);
    }

    public void logout() {
        browser.click(LOGOUT);
        browser.path("/login");
        browser.contains(css(".login-form h2"), "Login to your account");
    }

    public void deleteAccount() {
        browser.click(DELETE_ACCOUNT);
        browser.contains(css("[data-qa=account-deleted]"), "Account Deleted!");
        temporaryAccount = null;
    }
}
