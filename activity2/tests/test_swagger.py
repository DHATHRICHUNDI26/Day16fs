
from playwright.sync_api import sync_playwright


def test_swagger_ui_loads():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        response = page.goto("http://127.0.0.1:8000/docs")

        # Verify HTTP response
        assert response is not None
        assert response.status == 200

        # Verify Swagger UI is visible
        assert page.locator(".swagger-ui").is_visible()

        # Verify API title using the actual application title
        api_title = page.locator(".title")
        assert api_title.is_visible()
        assert api_title.inner_text().strip() != ""

        # Verify API endpoints are displayed
        assert page.locator(".opblock").count() > 0

        browser.close()
