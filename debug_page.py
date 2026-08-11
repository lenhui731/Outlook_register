"""Debug: open device code page and screenshot."""
import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = await context.new_page()
        await page.goto("https://accounts.x.ai/oauth2/device?user_code=23F3-4XJ7",
                        wait_until='domcontentloaded', timeout=30000)
        await page.wait_for_timeout(5000)

        # Take screenshot
        await page.screenshot(path='debug_device_page.png')
        print("Screenshot saved")

        # Print page content
        content = await page.content()
        print(f"Page title: {await page.title()}")
        print(f"Page URL: {page.url}")
        print(f"Body text (first 500): {(await page.inner_text('body'))[:500]}")

        # Find all inputs
        inputs = await page.query_selector_all('input')
        print(f"\nFound {len(inputs)} input elements:")
        for inp in inputs[:10]:
            name = await inp.get_attribute('name') or ''
            type_ = await inp.get_attribute('type') or ''
            placeholder = await inp.get_attribute('placeholder') or ''
            id_ = await inp.get_attribute('id') or ''
            print(f"  input: type={type_}, name={name}, id={id_}, placeholder={placeholder}")

        await page.wait_for_timeout(30000)
        await browser.close()

asyncio.run(main())
