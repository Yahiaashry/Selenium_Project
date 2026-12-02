package coursework.Pages;

import coursework.Utils.Browser;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static coursework.Utils.Browser.css;

public final class HomePage {
    private final Browser browser;
    private final AccountPage account;

    public HomePage(Browser browser, AccountPage account) {
        this.browser = browser;
        this.account = account;
    }

    public void subscribe() {
        browser.contains(css("#footer .single-widget h2"), "Subscription");
        browser.fill(css("#susbscribe_email"), account.account().email());
        browser.click(css("#subscribe"));
        browser.contains(css("#success-subscribe"), "You have been successfully subscribed!");
    }

    public void scrollToFooter() {
        browser.nav("/");
        browser.script("window.scrollTo(0, document.body.scrollHeight)");
        browser.contains(css("#footer .single-widget h2"), "Subscription");
        assertTrue(((Number) browser.script("return window.scrollY")).longValue() > 0);
    }

    public void atTop() {
        browser.waits().until(driver -> ((Number) browser.script("return window.scrollY")).longValue() == 0);
        browser.visible(css("#slider .item.active h2"));
    }
}
