package coursework.Pages;

import coursework.Utils.Browser;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.regex.Pattern;
import static org.junit.jupiter.api.Assertions.*;
import static coursework.Utils.Browser.textLink;
import static coursework.Utils.Browser.css;

public final class CheckoutPage {
    private final Browser browser;
    private final CartPage cart;

    public CheckoutPage(Browser browser, CartPage cart) {
        this.browser = browser;
        this.cart = cart;
    }

    public int checkout() {
        browser.click(textLink("Proceed To Checkout"));
        browser.path("/checkout");
        browser.contains(css("#cart_items"), "Review Your Order");
        return cart.cartLine(1, "Blue Top", 1);
    }

    public void placeOrder() {
        browser.fill(css("textarea[name=message]"), "Demo order for college Selenium coursework.");
        browser.click(textLink("Place Order"));
        browser.fill(css("[data-qa=name-on-card]"), "Jamie Tester");
        browser.fill(css("[data-qa=card-number]"), "4111111111111111");
        browser.fill(css("[data-qa=cvc]"), "123");
        browser.fill(css("[data-qa=expiry-month]"), "12");
        browser.fill(css("[data-qa=expiry-year]"), "2030");
        browser.click(css("[data-qa=pay-button]"));
        browser.contains(css("[data-qa=order-placed]"), "Order Placed!");
        browser.contains(css("#form"), "confirmed");
    }

    public void verifyInvoice(int expectedTotal) throws Exception {
        browser.click(textLink("Download Invoice"));
        Path invoice = browser.waits().until(driver -> {
            try (var files = Files.list(browser.downloads())) {
                return files.filter(file -> file.getFileName().toString().equalsIgnoreCase("invoice.txt"))
                    .filter(file -> file.toFile().length() > 0).findFirst().orElse(null);
            } catch (java.io.IOException e) {
                throw new java.io.UncheckedIOException(e);
            }
        });
        String contents = Files.readString(invoice);
        assertTrue(contents.contains("Jamie Tester"), contents);
        var total = Pattern.compile("(?i)total purchase amount is\\s+(?:Rs\\.\\s*)?(\\d+)\\b")
            .matcher(contents);
        assertTrue(total.find(), "Missing purchase total in " + contents);
        assertEquals(expectedTotal, Integer.parseInt(total.group(1)), "Invoice total differs from checkout");
    }
}
