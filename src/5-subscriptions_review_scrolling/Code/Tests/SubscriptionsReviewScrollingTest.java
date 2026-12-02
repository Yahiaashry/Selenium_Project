package coursework.Tests.subscriptions_review_scrolling;

import coursework.Tests.StorefrontTestSupport;
import org.junit.jupiter.api.*;
import static coursework.Utils.Browser.css;

@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class SubscriptionsReviewScrollingTest extends StorefrontTestSupport {
    @Test
    @Order(21)
    @DisplayName("TC-21 Subscribe from the home page")
    void case21() throws Exception {
        browser.nav("/");
        home.subscribe();
    }

    @Test
    @Order(22)
    @DisplayName("TC-22 Subscribe from the cart page")
    void case22() throws Exception {
        browser.nav("/view_cart");
        home.subscribe();
    }

    @Test
    @Order(23)
    @DisplayName("TC-23 Submit a demo product review")
    void case23() throws Exception {
        catalog.detail(1);
        browser.contains(css("a[href='#reviews']"), "Write Your Review");
        browser.fill(css("#name"), "Coursework Tester");
        browser.fill(css("#email"), account.account().email());
        browser.fill(css("#review"), "Demo review for Selenium coursework.");
        browser.click(css("#button-review"));
        browser.contains(css("#review-section"), "Thank you for your review.");
    }

    @Test
    @Order(24)
    @DisplayName("TC-24 Scroll back with the arrow")
    void case24() throws Exception {
        home.scrollToFooter();
        browser.click(css("#scrollUp"));
        home.atTop();
    }

    @Test
    @Order(25)
    @DisplayName("TC-25 Scroll back without the arrow")
    void case25() throws Exception {
        home.scrollToFooter();
        browser.script("window.scrollTo(0, 0)");
        home.atTop();
    }
}
