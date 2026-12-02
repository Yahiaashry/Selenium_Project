package coursework.Pages;

import coursework.Utils.Browser;
import java.util.Locale;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static coursework.Utils.Browser.css;

public final class CatalogPage {
    private final Browser browser;

    public CatalogPage(Browser browser) {
        this.browser = browser;
    }

    public void products() {
        browser.nav("/products");
        browser.contains(css(".features_items h2.title"), "All Products");
        browser.visible(css(".productinfo p"));
    }

    public void searchBlueTop() {
        products();
        browser.fill(css("#search_product"), "Blue Top");
        browser.click(css("#submit_search"));
        browser.contains(css(".features_items h2.title"), "Searched Products");
        browser.visible(css(".productinfo p"));
        assertTrue(browser.driver().findElements(css(".productinfo p")).stream()
            .allMatch(item -> item.getText().toLowerCase(Locale.ROOT).contains("blue top")));
    }

    public void category(String audience, String route, String title) {
        browser.click(css(".category-products a[href='#" + audience + "']"));
        browser.click(css(".category-products a[href='" + route + "']"));
        browser.path(route);
        browser.contains(css(".features_items h2.title, .features_items h2"), title);
        browser.visible(css(".productinfo p"));
    }

    public void brand(String brand) {
        browser.click(css(".brands-name a[href='/brand_products/" + brand + "']"));
        browser.contains(css(".features_items h2.title, .features_items h2"), "Brand - " + brand + " Products");
        browser.visible(css(".productinfo p"));
    }

    public void detail(int id) {
        String route = "/product_details/" + id;
        browser.open(route);
        browser.path(route);
        browser.visible(css(".product-information h2"));
    }
}
