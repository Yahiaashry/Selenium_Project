package coursework.Pages;

import coursework.Utils.Browser;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.interactions.Actions;
import static org.junit.jupiter.api.Assertions.*;
import static coursework.Utils.Browser.css;

public final class CartPage {
    private final Browser browser;
    private final CatalogPage catalog;

    public CartPage(Browser browser, CatalogPage catalog) {
        this.browser = browser;
        this.catalog = catalog;
    }

    public void addFromDetails(int quantity) {
        catalog.detail(1);
        browser.fill(css("#quantity"), String.valueOf(quantity));
        browser.click(css(".product-information button.cart"));
        viewAddedCart();
    }

    public void addCatalog(int id) {
        WebElement button = browser.visible(css(".productinfo .add-to-cart[data-product-id='" + id + "']"));
        // The card's hover overlay covers the underlying button after pointer movement.
        new Actions(browser.driver()).moveToElement(button).perform();
        browser.click(css(".product-overlay .add-to-cart[data-product-id='" + id + "']"));
        browser.visible(css("#cartModal .modal-content"));
    }

    public void viewAddedCart() {
        browser.click(css("#cartModal a[href='/view_cart']"));
        browser.path("/view_cart");
    }

    public int cartLine(int id, String name, int quantity) {
        WebElement row = browser.visible(css("#product-" + id));
        assertEquals(name, row.findElement(css(".cart_description h4")).getText());
        assertEquals(quantity, Integer.parseInt(row.findElement(css(".cart_quantity button")).getText()));
        int price = amount(row.findElement(css(".cart_price p")).getText());
        assertTrue(price > 0);
        int total = amount(row.findElement(css(".cart_total_price")).getText());
        assertEquals(price * quantity, total);
        return total;
    }

    private int amount(String label) { return Integer.parseInt(label.replaceAll("[^0-9]", "")); }
}
