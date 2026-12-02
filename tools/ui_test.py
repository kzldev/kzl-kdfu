import asyncio, json, os, sys
from playwright.async_api import async_playwright

SITE = "/workspace/kzl-handoff-verify/kzl-kdfu-option-b"
BASE = "http://127.0.0.1:8098/index.html"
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
            script_rel = requested[0].split("8098/", 1)[-1] if requested else None

            # --- section moi (Carbon-style) ---
            about_count = await page.locator(".about-card").count()
            cert_count = await page.locator("a.cert-install").count()
            cert_text = ""
            cert_href = ""
            about_before_action = False
            about_lines = []
            if about_count:
                cert_text = (await page.locator("a.cert-install").inner_text()).strip()
                cert_href = await page.locator("a.cert-install").get_attribute("href")
                about_lines = [ (await page.locator(".about-block div").nth(i).inner_text()).strip()
                                for i in range(await page.locator(".about-block div").count()) ]
                about_before_action = await page.evaluate(
                    """() => {
                        const a = document.querySelector('.about-card');
                        const b = document.querySelector('.action-card');
                        if (!a || !b) return false;
                        return !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
                    }""")
            # profile co phai bi serve khong?
            prof_resp = await ctx.request.get(BASE.replace("index.html", "") + "KZLVN_Root_CA.mobileconfig")
            prof_ok = prof_resp.status == 200 and len(await prof_resp.body()) > 70000

            # toggle ngon ngu: locale en-US -> ban dau EN, toggle 1 -> VI, toggle 2 -> EN
            cert_en = (await page.locator("a.cert-install").inner_text()).strip()
            btn_en = (await btn.inner_text()).strip()
            await page.click("#langBtn")
            await page.wait_for_timeout(200)
            cert_vi = (await page.locator("a.cert-install").inner_text()).strip()
            btn_vi = (await btn.inner_text()).strip()
            await page.click("#langBtn")
            await page.wait_for_timeout(200)
            cert_back = (await page.locator("a.cert-install").inner_text()).strip()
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
            if about_count != 1:
                problems.append("thieu section about-card (%d)" % about_count)
            if cert_count != 1:
                problems.append("thieu lien ket install certs (%d)" % cert_count)
            if cert_href != "KZLVN_Root_CA.mobileconfig":
                problems.append("href sai: %r" % cert_href)
            if not about_before_action:
                problems.append("section about phai nam TRUOC card kiem tra thiet bi")
            if not prof_ok:
                problems.append("mobileconfig khong serve duoc")
            if cert_en != "Install root certificates":
                problems.append("i18n EN sai: %r" % cert_en)
            if cert_vi != "Cài chứng chỉ gốc (Install certs)":
                problems.append("i18n VI sai: %r" % cert_vi)
            if cert_back != cert_en or lang_back != btn_en:
                problems.append("toggle 2 lan khong quay lai trang thai ban dau")
            if btn_vi == btn_en:
                problems.append("toggle khong doi text cua nut")
            if errors:
                problems.append("JS error: %s" % errors)

            results.append({
                "scenario": name, "status": status, "device": device, "btn": btn_text,
                "disabled": btn_disabled, "script": script_rel, "click": click_result,
                "cert_text": cert_text, "cert_en": cert_en, "cert_vi": cert_vi, "cert_href": cert_href,
                "about_lines": about_lines, "prof_ok": prof_ok,
                "about_before_action": about_before_action,
                "PASS": not problems, "problems": problems,
            })
            await ctx.close()
        await browser.close()

    print("=" * 82)
    for r in results:
        print("%-9s %-5s | script=%-22s btn=%-22s" % (
            r["scenario"], "PASS" if r["PASS"] else "FAIL", r["script"], r["btn"]))
        print("           cert EN=%r / VI=%r | profile_ok=%s | about_truoc_check=%s" % (
            r["cert_en"], r["cert_vi"], r["prof_ok"], r["about_before_action"]))
        for l in r["about_lines"]:
            print("           about: %s" % l)
        for p in r["problems"]:
            print("           !! %s" % p)
    failed = [r for r in results if not r["PASS"]]
    print("=" * 82)
    print("KET QUA: %d/%d scenario PASS" % (len(results) - len(failed), len(results)))
    return 1 if failed else 0


sys.exit(asyncio.run(main()))
