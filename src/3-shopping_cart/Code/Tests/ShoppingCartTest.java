package coursework.Tests.shopping_cart;

import coursework.Tests.StorefrontTestSupport;
import org.junit.jupiter.api.*;
import coursework.Pages.AccountPage.Account;
import org.openqa.selenium.By;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.ExpectedConditions;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static coursework.Utils.Browser.css;

@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class ShoppingCartTest extends StorefrontTestSupport {
    @Test
    @Order(11)
    @DisplayName("TC-11 Add two products and verify totals")
    void case11() throws Exception {
        catalog.products();
        cart.addCatalog(1);
        browser.click(css("#cartModal button.close-modal"));
        cart.addCatalog(2);
        cart.viewAddedCart();
        cart.cartLine(1, "Blue Top", 1);
        cart.cartLine(2, "Men Tshirt", 1);
        assertEquals(2, browser.driver().findElements(css("#cart_info_table tbody tr")).size());
    }

    @Test
    @Order(12)
    @DisplayName("TC-12 Preserve the selected quantity")
    void case12() throws Exception {
        cart.addFromDetails(4);
        cart.cartLine(1, "Blue Top", 4);
    }

    @Test
    @Order(13)
    @DisplayName("TC-13 Remove a product from the cart")
    void case13() throws Exception {
        cart.addFromDetails(1);
        browser.click(css("#product-1 .cart_quantity_delete"));
        browser.waits().until(ExpectedConditions.invisibilityOfElementLocated(css("#product-1")));
        browser.contains(css("#empty_cart"), "Cart is empty");
    }

    @Test
    @Order(14)
    @DisplayName("TC-14 Keep the cart after login")
    void case14() throws Exception {
        Account a = account.account();
        account.register(a);
        account.logout();
        catalog.searchBlueTop();
        cart.addCatalog(1);
        cart.viewAddedCart();
        cart.cartLine(1, "Blue Top", 1);
        account.login(a);
        account.loggedIn();
        browser.nav("/view_cart");
        cart.cartLine(1, "Blue Top", 1);
    }

    @Test
    @Order(15)
    @DisplayName("TC-15 Add a recommended product")
    void case15() throws Exception {
        browser.nav("/");
        browser.contains(css(".recommended_items h2"), "RECOMMENDED ITEMS");
        WebElement add = browser.visible(css("#recommended-item-carousel .item.active .add-to-cart"));
        int id = Integer.parseInt(add.getDomAttribute("data-product-id"));
        String name = add.findElement(By.xpath(".." )).findElement(css("p")).getText();
        browser.click(add);
        cart.viewAddedCart();
        cart.cartLine(id, name, 1);
    }
}
