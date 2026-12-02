package coursework.Tests.account_registration;

import coursework.Tests.StorefrontTestSupport;
import org.junit.jupiter.api.*;
import coursework.Pages.AccountPage.Account;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static coursework.Utils.Browser.css;

@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class AccountRegistrationTest extends StorefrontTestSupport {
    @Test
    @Order(1)
    @DisplayName("TC-01 Register and delete an account")
    void case01() throws Exception {
        Account a = account.account();
        account.register(a);
        account.deleteAccount();
    }

    @Test
    @Order(2)
    @DisplayName("TC-02 Sign in with valid credentials")
    void case02() throws Exception {
        Account a = account.account();
        account.register(a);
        account.logout();
        account.login(a);
        account.loggedIn();
    }

    @Test
    @Order(3)
    @DisplayName("TC-03 Reject invalid credentials")
    void case03() throws Exception {
        account.login(account.account());
        browser.contains(css(".login-form"), "Your email or password is incorrect!");
    }

    @Test
    @Order(4)
    @DisplayName("TC-04 Sign out")
    void case04() throws Exception {
        Account a = account.account();
        account.register(a);
        account.logout();
        assertFalse(account.signedIn());
    }

    @Test
    @Order(5)
    @DisplayName("TC-05 Reject duplicate registration")
    void case05() throws Exception {
        Account a = account.account();
        account.register(a);
        account.logout();
        account.startSignup(a);
        browser.contains(css(".signup-form"), "Email Address already exist!");
    }
}
