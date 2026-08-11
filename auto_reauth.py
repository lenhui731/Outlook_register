"""Auto-reauth: handle device code page -> MS login -> approval."""
import json, time, asyncio
from playwright.async_api import async_playwright

with open('reauth_results.json', 'r', encoding='utf-8') as f:
    sessions = json.load(f)

passwords = {}
with open('Results/outlook_token.txt', 'r', encoding='utf-8') as f:
    for line in f:
        parts = line.strip().split('---')
        if len(parts) >= 2:
            passwords[parts[0]] = parts[1]

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'

async def auth_one(page, email, pwd, url, code):
    try:
        await page.goto(url, wait_until='domcontentloaded', timeout=30000)
        await page.wait_for_timeout(3000)

        # Step 1: Device code page - click submit
        btn = await page.query_selector('button[type="submit"], button:has-text("下一步"), button:has-text("Continue")')
        if btn:
            await btn.click()
            await page.wait_for_timeout(3000)

        # Step 2: Microsoft login - email
        email_input = await page.query_selector('input[type="email"], input[name="login"], input[id="i0116"]')
        if email_input:
            await email_input.fill(email)
            next_btn = await page.query_selector('input[type="submit"], #idSIButton9, button[type="submit"]')
            if next_btn:
                await next_btn.click()
                await page.wait_for_timeout(3000)

        # Step 3: Microsoft login - password
        pwd_input = await page.query_selector('input[type="password"], input[name="passwd"], input[id="i0118"]')
        if pwd_input:
            await pwd_input.fill(pwd)
            next_btn = await page.query_selector('input[type="submit"], #idSIButton9, button[type="submit"]')
            if next_btn:
                await next_btn.click()
                await page.wait_for_timeout(3000)

        # Step 4: Stay signed in? Click No
        nosign = await page.query_selector('#idBtn_Back, input[value="否"], input[value="No"]')
        if nosign:
            await nosign.click()
            await page.wait_for_timeout(2000)

        # Step 5: Enter device code if prompted
        code_input = await page.query_selector('input[name="user_code"], input[name="otc"]')
        if code_input:
            await code_input.fill(code)
            submit = await page.query_selector('button[type="submit"], input[type="submit"]')
            if submit:
                await submit.click()
                await page.wait_for_timeout(3000)

        # Step 6: Approve/Consent
        for text in ['Accept', '同意', 'Allow', '继续', 'Yes', '是']:
            btn = await page.query_selector(f'button:has-text("{text}"), input[value="{text}"]')
            if btn:
                await btn.click()
                await page.wait_for_timeout(2000)
                break

        return True
    except Exception as e:
        print(f"  ERR: {e}")
        return False

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(user_agent=UA)

        ok, fail = 0, 0
        for i, s in enumerate(sessions):
            email = s['email']
            pwd = passwords.get(email)
            if not pwd:
                print(f"[{i+1}/{len(sessions)}] {email} NO PASSWORD")
                fail += 1
                continue
            print(f"[{i+1}/{len(sessions)}] {email}...", end=' ', flush=True)
            page = await context.new_page()
            r = await auth_one(page, email, pwd, s['verificationUriComplete'], s['userCode'])
            await page.close()
            if r:
                print("OK")
                ok += 1
            else:
                print("FAIL")
                fail += 1
            await context.clear_cookies()
            await asyncio.sleep(1)

        print(f"\nResult: {ok} success, {fail} fail")
        await asyncio.sleep(10)
        await browser.close()

asyncio.run(main())
