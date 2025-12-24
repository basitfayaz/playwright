import json
import os
from playwright.sync_api import sync_playwright, Page, expect

# ---------------- LambdaTest credentials ----------------
LT_USERNAME = os.getenv("bfayaz") or "YOUR_LT_USERNAME"
LT_ACCESS_KEY = os.getenv("LT_P7vq4MKI0Yvp6LG68ByAeS8fbD23SlcG14nY6OJ41hbqjik") or "YOUR_LT_ACCESS_KEY"

# ---------------- Capabilities (Playwright + SmartUI) ----------------
capabilities = {
    "browserName": "Chrome",          # or "pw-chromium" for bundled browser
    "browserVersion": "latest",
    "LT:Options": {
        "user": LT_USERNAME,
        "accessKey": LT_ACCESS_KEY,
        "platform": "Windows 10",
        "build": "Playwright 101 – Assignment",
        "name": "Playwright Selenium Playground Scenarios",
        "projectName": "Untitled",
        "smartUI.project": "MyProject",  # Smart UI project name
        "network": True,
        "console": "info",
        "video": True,
        "visual": True,                # required for SmartUI
        "w3c": True,
    },
}

LT_CDP_URL = (
    "wss://cdp.lambdatest.com/playwright?"
    f"capabilities={json.dumps(capabilities)}"
)


# --------------- helper to set LambdaTest status ---------------
def set_test_status(page: Page, status: str, remark: str) -> None:
    # Official pattern from LT docs for Playwright Python.[web:769]
    page.evaluate(
        "_ => {}",
        f'lambdatest_action: {json.dumps({"action": "setTestStatus", "arguments": {"status": status, "remark": remark}})}',
    )


# --------------- helper SmartUI screenshot ---------------
def smartui_screenshot(page: Page) -> None:
    page.evaluate("smartui.takeScreenshot")


# --------------- main test logic (3 scenarios) ---------------
def run_assignment_scenarios(page: Page) -> None:
    # ========= Scenario 1: Simple Form Demo =========
    page.goto("https://www.lambdatest.com/selenium-playground")

    # locator 1 – text
    page.get_by_text("Simple Form Demo", exact=True).click()

    expect(page).to_have_url(lambda url: "simple-form-demo" in url)
    smartui_screenshot(page)

    message = "Welcome to LambdaTest"

    # locator 2 – id
    message_input = page.locator("#user-message")
    message_input.fill(message)

    # locator 3 – CSS selector
    page.locator("#showInput").click()

    output = page.locator("#message")
    expect(output).to_have_text(message)
    smartui_screenshot(page)

    # ========= Scenario 2: Drag & Drop Sliders =========
    page.goto("https://www.lambdatest.com/selenium-playground")
    page.get_by_text("Drag & Drop Sliders", exact=True).click()

    # locator 4 – XPath-like CSS attribute
    slider = page.locator("input[type='range'][value='15']")
    range_output = page.locator("#rangeSuccess")

    target_value = 95
    smartui_screenshot(page)

    box = slider.bounding_box()
    if not box:
        raise AssertionError("Slider not visible")

    steps = 20
    for i in range(steps + 1):
        x = box["x"] + (box["width"] * i / steps)
        y = box["y"] + box["height"] / 2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.up()
        try:
            current = int((range_output.text_content() or "").strip())
        except ValueError:
            continue
        if current == target_value:
            break

    expect(range_output).to_have_text(str(target_value))
    smartui_screenshot(page)

    # ========= Scenario 3: Input Form Submit =========
    page.goto("https://www.lambdatest.com/selenium-playground")
    page.get_by_text("Input Form Submit", exact=True).click()

    submit_btn = page.locator("button[type='submit']")
    submit_btn.click()
    smartui_screenshot(page)

    # soft assertion for validation message
    soft_errors = []

    try:
        # locator 5 – XPath
        error_msg = page.locator("//*[text()='Please fill in this field.']")
        # Playwright's locator; must ensure it exists
        text = error_msg.first.text_content() or ""
        if "Please fill in the fields" not in text:
            soft_errors.append(
                f"Validation message mismatch. Actual: '{text}'"
            )
    except Exception as e:
        soft_errors.append(f"Validation element not found: {e}")

    # Fill the form – various locators (id, name, etc.)
    page.locator("#name").fill("Test User")
    page.locator("#inputEmail4").fill("testuser@example.com")
    page.locator("#inputPassword4").fill("Password123!")
    page.locator("#company").fill("LambdaTest User")
    page.locator("#websitename").fill("https://example.com")

    page.locator("#inputCity").fill("Delhi")
    page.locator("#inputAddress1").fill("123 Main St")
    page.locator("#inputAddress2").fill("Friends colony")
    page.locator("#inputState").fill("DEL")
    page.locator("#inputZip").fill("12345")

    # Country dropdown – locator 6 – select by visible text
    country = page.locator("select[name='country']")
    country.select_option(label="United States")

    submit_btn.click()

    # success message – locator 7 – XPath-like CSS
    success = page.locator("p.success-msg")
    expect(success).to_have_text(
        lambda t: "Thanks for contacting us, we will get back to you shortly." in t
    )
    smartui_screenshot(page)

    if soft_errors:
        raise AssertionError("Soft assertion failures:\n" + "\n".join(soft_errors))


# --------------- entry point ---------------
def main():
    with sync_playwright() as p:
        browser = p.chromium.connect(LT_CDP_URL)
        page = browser.new_page()

        try:
            run_assignment_scenarios(page)
            set_test_status(page, "passed", "All scenarios passed")
        except Exception as e:
            set_test_status(page, "failed", str(e))
            raise
        finally:
            browser.close()


if __name__ == "__main__":
    main()
