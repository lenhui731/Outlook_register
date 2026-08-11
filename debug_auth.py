"""Debug: single account with screenshots at each step."""
import asyncio, json
from playwright.async_api import async_playwright

with open('reauth_results.json', 'r', encoding='utf-8') as f:
    sessions = json.load(f)

passwords = {}
with open('Results/outlook_token.txt', 'r', encoding='utf-8') as f:
    for line in f:
        parts = line.strip().split('---')
        if len(parts) >= 2:
            passwords[parts[0]] = parts[1]

s = sessions[0]  # vuoh1jon9yhkej@outlook.com
email = s['email']
pwd = passwords[email]
url = s['verificationUriComplete']
code = s['userCode']

print(f"Email: {email}")
print(f"Password: {pwd}")
print(f"URL: {url}")
print(f"Code: {code}")

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(user_agent=UA)

        page = await context.new_page()

        # Step 1: Navigate to device page
        print("\n=== Step 1: Device page ===")
        await page.goto(url, wait_until='domcontentloaded', timeout=30000)
        await page.wait_for_timeout(3000)
        await page.screenshot(path='step1_device.png')
        print(f"URL: {page.url}")
        print(f"Title: {await page.title()}")
        print(f"Text: {(await page.inner_text('body'))[:300]}")

        # Click submit button on device page
        submit_btn = await page.query_selector('button[type="submit"]')
        if submit_btn:
            print("Clicking submit on device page...")
            await submit_btn.click()
            await page.wait_for_timeout(5000)
            await page.screenshot(path='step2_after_device_click.png')
            print(f"URL after click: {page.url}")
            print(f"Title: {await page.title()}")
            print(f"Text: {(await page.inner_text('body'))[:500]}")

        # Check if we're on Microsoft login
        if 'login.microsoft' in page.url or 'login.live' in page.url:
            print("\n=== Step 2: MS Login - Email ===")
            # Try multiple selectors
            for sel in ['input[type="email"]', 'input[name="login"]', 'input[id="i0116"]', 'input[autocomplete="username"]']:
                el = await page.query_selector(sel)
                if el:
                    print(f"Found email input: {sel}")
                    await el.fill(email)
                    break

            await page.screenshot(path='step2_email_filled.png')
            await page.wait_for_timeout(1000)

            # Click Next
            for sel in ['input[type="submit"]', '#idSIButton9', 'button[type="submit"]']:
                btn = await page.query_selector(sel)
                if btn:
                    print(f"Clicking Next: {sel}")
                    await btn.click()
                    break
            await page.wait_for_timeout(5000)
            await page.screenshot(path='step3_after_email_next.png')
            print(f"URL: {page.url}")
            print(f"Title: {await page.title()}")
            print(f"Text: {(await page.inner_text('body'))[:500]}")

            # Password
            print("\n=== Step 3: MS Login - Password ===")
            for sel in ['input[type="password"]', 'input[name="passwd"]', 'input[id="i0118"]', 'input[autocomplete="current-password"]']:
                el = await page.query_selector(sel)
                if el:
                    print(f"Found password input: {sel}")
                    await el.fill(pwd)
                    break

            await page.screenshot(path='step3_pwd_filled.png')
            await page.wait_for_timeout(1000)

            # Click Sign in
            for sel in ['input[type="submit"]', '#idSIButton9', 'button[type="submit"]']:
                btn = await page.query_selector(sel)
                if btn:
                    print(f"Clicking Sign in: {sel}")
                    await btn.click()
                    break
            await page.wait_for_timeout(5000)
            await page.screenshot(path='step4_after_pwd_signin.png')
            print(f"URL: {page.url}")
            print(f"Title: {await page.title()}")
            print(f"Text: {(await page.inner_text('body'))[:500]}")

            # Check for "Stay signed in?" or "Keep me signed in?"
            print("\n=== Step 4: Stay signed in? ===")
            for sel in ['#idBtn_Back', 'input[value="否"]', 'input[value="No"]', 'button:has-text("否")', 'button:has-text("No")']:
                el = await page.query_selector(sel)
                if el:
                    print(f"Clicking No: {sel}")
                    await el.click()
                    await page.wait_for_timeout(3000)
                    break

            await page.screenshot(path='step5_after_staysignedin.png')
            print(f"URL: {page.url}")
            print(f"Title: {await page.title()}")
            print(f"Text: {(await page.inner_text('body'))[:800]}")

        # Check for device code input
        print("\n=== Step 5: Device code ===")
        code_input = await page.query_selector('input[name="user_code"], input[name="otc"]')
        if code_input:
            print(f"Found code input, filling: {code}")
            await code_input.fill(code)
            await page.screenshot(path='step5_code_filled.png')
            submit = await page.query_selector('button[type="submit"], input[type="submit"]')
            if submit:
                await submit.click()
                await page.wait_for_timeout(5000)
                await page.screenshot(path='step6_after_code_submit.png')
                print(f"URL: {page.url}")
                print(f"Text: {(await page.inner_text('body'))[:500]}")

        # Check for approval/consent page
        print("\n=== Step 6: Approval ===")
        for text in ['Accept', '同意', 'Allow', '继续', 'Yes', '是']:
            for sel in [f'button:has-text("{text}")', f'input[value="{text}"]']:
                btn = await page.query_selector(sel)
                if btn:
                    print(f"Clicking: {text} ({sel})")
                    await btn.click()
                    await page.wait_for_timeout(3000)
                    await page.screenshot(path='step7_after_approval.png')
                    print(f"URL: {page.url}")
                    print(f"Title: {await page.title()}")
                    break

        print(f"\nFinal URL: {page.url}")
        print(f"Final Title: {await page.title()}")
        await page.screenshot(path='step_final.png')
        print("\nScreenshots saved. Check step*.png files")

        await asyncio.sleep(10)
        await browser.close()

asyncio.run(main())
