package coursework.Tests.store_navigation;

import coursework.Tests.StorefrontTestSupport;
import org.junit.jupiter.api.*;
import java.util.List;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static coursework.Utils.Browser.css;

@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class StoreNavigationTest extends StorefrontTestSupport {
    @Test
    @Order(6)
    @DisplayName("TC-06 Open the practice test-case page")
    void case06() throws Exception {
        browser.open("/");
        browser.nav("/test_cases");
        browser.path("/test_cases");
        browser.contains(css("body"), "Test Case 1: Register User");
    }

    @Test
    @Order(7)
    @DisplayName("TC-07 Browse products and inspect details")
    void case07() throws Exception {
        catalog.products();
        String name = browser.visible(css(".productinfo p")).getText();
        browser.click(css(".choose a"));
        assertEquals(name, browser.visible(css(".product-information h2")).getText());
        for (String label : List.of("Category", "Rs.", "Availability", "Condition", "Brand")) browser.contains(css(".product-information"), label);
    }

    @Test
    @Order(8)
    @DisplayName("TC-08 Search for a product")
    void case08() throws Exception {
        catalog.searchBlueTop();
    }

    @Test
    @Order(9)
    @DisplayName("TC-09 Switch between women and men categories")
    void case09() throws Exception {
        browser.nav("/");
        catalog.category("Women", "/category_products/1", "WOMEN - DRESS PRODUCTS");
        catalog.category("Men", "/category_products/3", "MEN - TSHIRTS PRODUCTS");
    }

    @Test
    @Order(10)
    @DisplayName("TC-10 Switch between product brands")
    void case10() throws Exception {
        catalog.products();
        catalog.brand("Polo");
        catalog.brand("H&M");
    }
}
