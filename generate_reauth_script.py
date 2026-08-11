"""Automate device code auth for all grok2api Build accounts using Playwright."""
import json, time, subprocess, sys, os

# Read device codes from reauth_results.json
with open('reauth_results.json', 'r', encoding='utf-8') as f:
    sessions = json.load(f)

# Read passwords from outlook_token.txt (format: email---pass---tokens...)
passwords = {}
with open('../Results/outlook_token.txt', 'r', encoding='utf-8') as f:
    for line in f:
        parts = line.strip().split('---')
        if len(parts) >= 2:
            email = parts[0]
            pwd = parts[1]
            passwords[email] = pwd

print(f"Loaded {len(passwords)} passwords")
print(f"Loaded {len(sessions)} sessions")

# Check how many we have passwords for
matched = 0
for s in sessions:
    if s.get('email') in passwords:
        matched += 1
print(f"Matched: {matched}/{len(sessions)}")

# Generate a Playwright script
script_lines = [
    "import { chromium } from 'playwright';",
    "import time",
    "",
    "async function main() {",
    "    const browser = await chromium.launch({ headless: false });",
    "    const context = await browser.newContext();",
    "    const page = await context.newPage();",
    ""
]

for s in sessions:
    email = s.get('email', '')
    pwd = passwords.get(email, '')
    url = s.get('verificationUriComplete', '')
    code = s.get('userCode', '')
    session_id = s.get('sessionId', '')

    if not pwd:
        script_lines.append(f"    // SKIP {email} - no password")
        continue

    script_lines.append(f"    // === {email} ===")
    script_lines.append(f'    await page.goto("{url}");')
    script_lines.append(f'    await page.waitForTimeout(2000);')
    script_lines.append(f'    await page.fill(\'input[type="email"]\', "{email}");')
    script_lines.append(f'    await page.click(\'input[type="submit"]\');')
    script_lines.append(f'    await page.waitForTimeout(3000);')
    script_lines.append(f'    await page.fill(\'input[type="password"]\', "{pwd}");')
    script_lines.append(f'    await page.click(\'input[type="submit"]\');')
    script_lines.append(f'    await page.waitForTimeout(3000);')
    script_lines.append(f'    // Enter device code if prompted')
    script_lines.append(f'    await page.fill(\'input[name="otc"]\', "{code}");')
    script_lines.append(f'    await page.click(\'input[type="submit"]\');')
    script_lines.append(f'    await page.waitForTimeout(5000);')
    script_lines.append(f'    // Approve if prompted')
    script_lines.append(f'    const approveBtn = await page.$(\'input[type="submit"], button:has-text("Accept"), button:has-text("Allow"), button:has-text("同意")\');')
    script_lines.append(f'    if (approveBtn) {{ await approveBtn.click(); await page.waitForTimeout(3000); }}')
    script_lines.append(f"")

script_lines.extend([
    "    console.log('All done!');",
    "    await browser.waitForTimeout(5000);",
    "    await browser.close();",
    "}"
])
script_lines.append("main().catch(console.error);")

output_path = 'auto_reauth.js'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(script_lines))

print(f"\nScript written to {output_path}")
print(f"Total accounts to process: {matched}")
