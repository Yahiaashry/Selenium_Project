package coursework.Tests.checkout_orders;

import coursework.Tests.StorefrontTestSupport;
import org.junit.jupiter.api.*;
import coursework.Pages.AccountPage.Account;
import java.util.List;
import static coursework.Utils.Browser.textLink;
import static coursework.Utils.Browser.css;

@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class CheckoutOrdersTest extends StorefrontTestSupport {
    @Test
    @Order(16)
    @DisplayName("TC-16 Order after registering at checkout")
    void case16() throws Exception {
        cart.addFromDetails(1);
        browser.click(textLink("Proceed To Checkout"));
        browser.click(css("#checkoutModal a[href='/login']"));
        account.registerFromSignup(account.account());
        browser.nav("/view_cart");
        checkout.checkout();
        checkout.placeOrder();
    }

    @Test
    @Order(17)
    @DisplayName("TC-17 Order with a newly registered account")
    void case17() throws Exception {
        account.register(account.account());
        cart.addFromDetails(1);
        checkout.checkout();
        checkout.placeOrder();
    }

    @Test
    @Order(18)
    @DisplayName("TC-18 Order after signing in")
    void case18() throws Exception {
        Account a = account.account();
        account.register(a);
        account.logout();
        account.login(a);
        account.loggedIn();
        cart.addFromDetails(1);
        checkout.checkout();
        checkout.placeOrder();
    }

    @Test
    @Order(19)
    @DisplayName("TC-19 Verify billing and delivery addresses")
    void case19() throws Exception {
        account.register(account.account());
        cart.addFromDetails(1);
        checkout.checkout();
        for (String selector : List.of("#address_delivery", "#address_invoice")) for (String value : List.of("Jamie Tester", "12 Test Lane", "Test City", "Test State", "12345", "Canada", "5550101234")) browser.contains(css(selector), value);
    }

    @Test
    @Order(20)
    @DisplayName("TC-20 Download the demo invoice")
    void case20() throws Exception {
        account.register(account.account());
        cart.addFromDetails(1);
        int expectedTotal = checkout.checkout();
        checkout.placeOrder();
        checkout.verifyInvoice(expectedTotal);
    }
}
