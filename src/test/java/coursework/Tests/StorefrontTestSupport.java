package coursework.Tests;

import coursework.Pages.*;
import coursework.Utils.Browser;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.TestInfo;
import org.junit.jupiter.api.TestInstance;
import org.junit.jupiter.api.parallel.Execution;
import org.junit.jupiter.api.parallel.ExecutionMode;

@TestInstance(TestInstance.Lifecycle.PER_CLASS)
@Execution(ExecutionMode.SAME_THREAD)
public abstract class StorefrontTestSupport {
    protected final Browser browser = new Browser();
    protected final AccountPage account = new AccountPage(browser);
    protected final CatalogPage catalog = new CatalogPage(browser);
    protected final CartPage cart = new CartPage(browser, catalog);
    protected final CheckoutPage checkout = new CheckoutPage(browser, cart);
    protected final HomePage home = new HomePage(browser, account);

    @BeforeEach
    void openBrowser(TestInfo info) throws Exception {
        browser.start(caseId(info));
    }

    @AfterEach
    void finishCase(TestInfo info) throws Exception {
        if (!browser.started()) return;
        try {
            browser.screenshot(caseId(info));
        } finally {
            try {
                account.cleanUp();
            } catch (RuntimeException | AssertionError error) {
                browser.quit();
                throw error;
            }
        }
    }

    @AfterAll
    void closeBrowser() {
        browser.quit();
    }

    private static String caseId(TestInfo info) {
        return info.getDisplayName().split(" ", 2)[0];
    }
}
