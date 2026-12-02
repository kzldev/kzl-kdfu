import asyncio, json, os, sys
from playwright.async_api import async_playwright

SITE = "/workspace/kzl-handoff-verify/kzl-kdfu"
BASE = "http://127.0.0.1:8099/index.html"
OUT = os.path.join(SITE, "docs")

UA_IOS71 = ("Mozilla/5.0 (iPhone; CPU iPhone OS 7_1 like Mac OS X) AppleWebKit/534.46 "
            "(KHTML, like Gecko) Version/7.0 Mobile/9B206 Safari/7534.48.3")
UA_IOS84 = ("Mozilla/5.0 (iPhone; CPU iPhone OS 8_4 like Mac OS X) AppleWebKit/600.1.4 "
            "(KHTML, like Gecko) Version/8.0 Mobile/12H143 Safari/600.1.4")
UA_IOS936 = ("Mozilla/5.0 (iPhone; CPU iPhone OS 9_3_6 like Mac OS X) AppleWebKit/601.1.46 "
             "(KHTML, like Gecko) Version/9.0 Mobile/13E238 Safari/601.1")
UA_IOS10 = ("Mozilla/5.0 (iPhone; CPU iPhone OS 10_3_3 like Mac OS X) AppleWebKit/603.3.8 "
            "(KHTML, like Gecko) Version/10.0 Mobile/14G60 Safari/602.1")
UA_DESKTOP = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/120.0.0.0 Safari/537.36")

SCENARIOS = [
    ("ios71",   UA_IOS71,   "iPhone", "en-US", True,  "KDFU/7/exploit.js"),
    ("ios84",   UA_IOS84,   "iPhone", "en-US", True,  "KDFU/8-9/exploit.js"),
    ("ios936",  UA_IOS936,  "iPhone", "en-US", True,  "KDFU/8-9/exploit.js"),
    ("ios10",   UA_IOS10,   "iPhone", "en-US", False, None),
    ("desktop", UA_DESKTOP, "Linux x86_64", "en-US", False, None),
]


async def main():
    results = []
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        for name, ua, platform, locale, should_work, expect_script in SCENARIOS:
            ctx = await browser.new_context(user_agent=ua, locale=locale,
                                           viewport={"width": 320, "height": 568},
                                           device_scale_factor=2)
            await ctx.add_init_script(
                "Object.defineProperty(Navigator.prototype,'platform',{get:function(){return %s;}});"
                % json.dumps(platform))
            requested = []

            async def route_handler(route):
                u = route.request.url
                if "exploit.js" in u:
                    requested.append(u)
                    await route.abort()
                else:
                    await route.continue_()

            await ctx.route("**/*", route_handler)
            page = await ctx.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            await page.goto(BASE, wait_until="networkidle")
            await page.wait_for_timeout(400)

            btn = page.locator("#runBtn")
            btn_text = (await btn.inner_text()).strip()
            btn_disabled = await btn.is_disabled()
            status = (await page.locator("#statusText").inner_text()).strip()
            device = (await page.locator("#deviceInfo").inner_text()).strip()
            title = (await page.title()).strip()
            h1 = (await page.locator("h1").inner_text()).strip()
            lang_btn = (await page.locator("#langBtn").inner_text()).strip()
            credits_items = await page.locator("ul.credits li").count()
            # duong dan script exploit da duoc yeu cau (bo domain)
            script_rel = None
            if requested:
                script_rel = requested[0].split("8099/", 1)[-1]

            await page.click("#langBtn")
            await page.wait_for_timeout(200)
            lang_after = (await btn.inner_text()).strip()
            h1_after = (await page.locator("h1").inner_text()).strip()
            await page.click("#langBtn")
            await page.wait_for_timeout(200)
            lang_back = (await btn.inner_text()).strip()

            if name in ("ios71", "ios936"):
                await page.locator("#langBtn").click()
                await page.wait_for_timeout(150)
                await page.screenshot(path=os.path.join(OUT, "screenshot-%s.png" % name),
                                      full_page=True)
                await page.locator("#langBtn").click()
                await page.wait_for_timeout(150)

            click_result = "n/a"
            if should_work:
                await btn.click()
                await page.wait_for_timeout(400)
                click_result = (await btn.inner_text()).strip()

            problems = []
            if should_work:
                if btn_disabled:
                    problems.append("button disabled nhung phai bat")
                if script_rel != expect_script:
                    problems.append("script sai: %r != %r" % (script_rel, expect_script))
                if "compatible" not in status.lower() and "tương thích" not in status:
                    problems.append("status sai: %r" % status)
            else:
                if not btn_disabled:
                    problems.append("button phai bi khoa")
                if requested:
                    problems.append("khong duoc tai exploit: %s" % requested)
                if "compatible" not in status.lower() and "tương thích" not in status:
                    problems.append("status sai: %r" % status)
            if lang_btn not in ("VI", "EN"):
                problems.append("nut ngan ngu sai: %r" % lang_btn)
            if lang_after == lang_back:
                problems.append("toggle ngan ngu khong doi text")
            if credits_items < 8:
                problems.append("so muc ghi cong thieu: %d" % credits_items)
            if errors:
                problems.append("JS error: %s" % errors)

            results.append({
                "scenario": name, "title": title, "h1": h1, "status": status,
                "device": device, "btn": btn_text, "disabled": btn_disabled,
                "script": script_rel, "click": click_result, "lang_btn": lang_btn,
                "lang_after": lang_after, "h1_after": h1_after,
                "credits": credits_items, "js_errors": errors,
                "PASS": not problems, "problems": problems,
            })

            await ctx.close()
        await browser.close()

    print("=" * 78)
    for r in results:
        print("%-9s %-5s btn=%-24s disabled=%-6s script=%s" % (
            r["scenario"], "PASS" if r["PASS"] else "FAIL", r["btn"], r["disabled"], r["script"]))
        print("           title=%r h1=%r status=%r device=%r click=%r" % (
            r["title"], r["h1"], r["status"], r["device"], r["click"]))
        print("           lang=%s->%r (h1 after toggle=%r) credits=%d js_errors=%s" % (
            r["lang_btn"], r["lang_after"], r["h1_after"], r["credits"], r["js_errors"]))
        for p in r["problems"]:
            print("           !! %s" % p)
    failed = [r for r in results if not r["PASS"]]
    print("=" * 78)
    print("KET QUA: %d/%d scenario PASS" % (len(results) - len(failed), len(results)))
    return 1 if failed else 0


sys.exit(asyncio.run(main()))
