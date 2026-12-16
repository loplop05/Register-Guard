"""Check the built GitHub Pages demo in real headless Edge."""

from __future__ import annotations

import tempfile

from journey_qa import set_locale, wait_for
from navigation_qa import EdgeSession


BASE = "http://127.0.0.1:4173/Register-Guard/"


def run(locale: str) -> None:
    with tempfile.TemporaryDirectory(prefix="rg-pages-demo-edge-") as profile:
        browser = EdgeSession(profile)
        try:
            browser.width(320)
            browser.navigate(BASE + "#/workspace/planner")
            set_locale(browser, locale)
            wait_for(browser, "document.querySelectorAll('[class*=catalogRow]').length===61")
            assert browser.evaluate("document.querySelector('[class*=demoBanner]')!==null")
            assert browser.evaluate("document.documentElement.scrollWidth<=document.documentElement.clientWidth")
            browser.evaluate("""(() => {
              const row=[...document.querySelectorAll('[class*=catalogRow]')]
                .find(item=>item.textContent.includes('0101101'));
              if(!row) throw Error('demo course missing');
              row.querySelector('button').click();
            })()""")
            wait_for(browser, "document.querySelector('[class*=selectedList]')?.textContent.includes('0101101')")
            browser.evaluate("""[...document.querySelectorAll('button')]
              .find(item=>item.textContent.trim()==='Check eligibility' ||
                          item.textContent.trim()==='فحص الأهلية').click()""")
            wait_for(browser, "location.hash==='#/workspace/results'")
            wait_for(browser, "document.querySelector('main')?.textContent.includes('0101101')")
            text = browser.evaluate("document.querySelector('main').textContent")
            assert ("مؤهل" if locale == "ar" else "Eligible") in text
            assert browser.evaluate("document.documentElement.scrollWidth<=document.documentElement.clientWidth")
            assert browser.evaluate("performance.getEntriesByType('resource').filter(item=>item.name.includes('/api/v1/')).length") == 0
            browser.navigate(BASE + "#/workspace/advisor")
            wait_for(browser, "document.querySelector('#advisor-question')!==null")
            assert browser.evaluate("document.querySelector('#advisor-question').disabled") is True
            print(f"Pages demo {locale}: catalog, saved Core result, gated Advisor, 320px: PASS")
        finally:
            browser.close()


if __name__ == "__main__":
    for language in ("en", "ar"):
        run(language)
