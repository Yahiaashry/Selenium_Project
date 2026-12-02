package coursework.Utils;

import org.openqa.selenium.*;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.net.URI;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.List;
import java.util.Locale;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.fail;

public final class Browser {
    private static final Path EVIDENCE = Path.of(System.getProperty("shop.evidence", "target/evidence")).toAbsolutePath();
    private static final String BASE = System.getProperty("shop.url", "https://automationexercise.com").replaceAll("/+$", "");
    private ChromeDriver driver;
    private WebDriverWait wait;
    private JavascriptExecutor js;
    private Path downloads;

    public void start(String id) throws Exception {
        downloads = Files.createTempDirectory(Files.createDirectories(EVIDENCE.resolve("downloads")), id + "-");
        Files.createDirectories(EVIDENCE.resolve("screenshots"));
        if (!started()) {
            launch();
        } else {
            resetTab();
        }
        driver.executeCdpCommand("Network.enable", Map.of());
        driver.executeCdpCommand("Network.setBlockedURLs", Map.of("urls", List.of(
            "*googlesyndication.com/*", "*doubleclick.net/*", "*googleadservices.com/*")));
        driver.executeCdpCommand("Browser.setDownloadBehavior",
            Map.of("behavior", "allow", "downloadPath", downloads.toString()));
    }

    private void launch() {
        ChromeOptions options = new ChromeOptions();
        options.addArguments("--window-size=1440,1000", "--disable-notifications");
        options.setPageLoadStrategy(PageLoadStrategy.EAGER);
        if (Boolean.getBoolean("headless")) options.addArguments("--headless=new");
        options.setExperimentalOption("prefs", Map.of(
            "download.default_directory", downloads.toString(),
            "download.prompt_for_download", false));
        String binary = System.getProperty("chrome.binary");
        if (binary != null) options.setBinary(binary);
        driver = new ChromeDriver(options);
        driver.manage().timeouts().pageLoadTimeout(Duration.ofSeconds(45));
        wait = new WebDriverWait(driver, Duration.ofSeconds(12));
        wait.pollingEvery(Duration.ofMillis(150));
        js = (JavascriptExecutor) driver;
    }

    private void resetTab() {
        // Discard the old document and its session storage before opening the next case.
        String previous = driver.getWindowHandle();
        URI previousUrl = URI.create(driver.getCurrentUrl());
        driver.switchTo().newWindow(WindowType.TAB);
        String fresh = driver.getWindowHandle();
        driver.switchTo().window(previous).close();
        driver.switchTo().window(fresh);
        driver.executeCdpCommand("Network.clearBrowserCookies", Map.of());
        for (URI page : List.of(URI.create(BASE), previousUrl)) {
            if (page.getAuthority() != null) {
                driver.executeCdpCommand("Storage.clearDataForOrigin", Map.of(
                    "origin", page.getScheme() + "://" + page.getAuthority(), "storageTypes", "all"));
            }
        }
    }

    public boolean started() { return driver != null; }
    public WebDriver driver() { return driver; }
    public WebDriverWait waits() { return wait; }
    public Path downloads() { return downloads; }
    public Object script(String script) { return js.executeScript(script); }

    public void screenshot(String id) throws java.io.IOException {
        Files.write(EVIDENCE.resolve("screenshots").resolve(id + ".png"),
            ((TakesScreenshot) driver).getScreenshotAs(OutputType.BYTES));
    }

    public void quit() {
        if (driver == null) return;
        try {
            driver.quit();
        } finally {
            driver = null;
        }
    }

    public static By css(String selector) { return By.cssSelector(selector); }

    public static By textLink(String label) { return By.linkText(label); }

    public WebElement visible(By locator) { return wait.until(ExpectedConditions.visibilityOfElementLocated(locator)); }

    public void contains(By locator, String expected) {
        String expectedText = expected.toLowerCase(Locale.ROOT);
        try {
            wait.withMessage(() -> "Expected '" + expected + "' in " + locator + " at " + driver.getCurrentUrl())
                .until(ExpectedConditions.refreshed(browser -> browser.findElements(locator).stream().anyMatch(element ->
                    element.isDisplayed() && element.getText().toLowerCase(Locale.ROOT).contains(expectedText))));
        } finally {
            wait.withMessage("");
        }
    }

    public void click(By locator) {
        click(wait.until(ExpectedConditions.elementToBeClickable(locator)));
    }

    public void click(WebElement element) {
        js.executeScript("arguments[0].scrollIntoView({block:'center'});", element);
        element.click();
    }

    public void fill(By locator, String value) {
        WebElement field = visible(locator);
        field.clear();
        field.sendKeys(value);
    }

    public void open(String route) {
        driver.get(BASE + route);
        if (driver.getTitle().equalsIgnoreCase("Just a moment...")
                || driver.getPageSource().contains("cf-chl-")) {
            fail("The storefront returned a Cloudflare verification page at " + driver.getCurrentUrl());
        }
        visible(css("#header .logo img"));
    }

    public void nav(String route) {
        if (" / /login /products /view_cart /test_cases ".contains(" " + route + " ")
                && !driver.getCurrentUrl().startsWith("data:")
                && !driver.getCurrentUrl().equals("about:blank")) {
            click(css("#header a[href='" + route + "']"));
            path(route);
        } else {
            open(route);
        }
    }

    public void path(String expected) {
        wait.withMessage(() -> "Expected URL path " + expected + " but was " + driver.getCurrentUrl())
            .until(browser -> expected.equals(URI.create(browser.getCurrentUrl()).getPath()));
        wait.withMessage("");
    }

}
