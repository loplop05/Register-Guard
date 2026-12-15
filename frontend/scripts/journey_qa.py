"""Exercise the local Planner, Results and gated Advisor in real Edge."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from navigation_qa import EdgeSession, measure


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts/acceptance/journey"
BASE = "http://127.0.0.1:5175"


def wait_for(browser: EdgeSession, expression: str) -> None:
    browser.evaluate(
        "new Promise((resolve,reject)=>{const end=Date.now()+15000;"
        "const check=()=>{" + f"if ({expression}) resolve(true); "
        "else if (Date.now()>end) reject(Error('timed out')); "
        "else setTimeout(check,50)};check()})"
    )


def press_enter(browser: EdgeSession) -> None:
    browser.send("Input.dispatchKeyEvent", {
        "type": "rawKeyDown", "key": "Enter", "code": "Enter",
        "windowsVirtualKeyCode": 13, "nativeVirtualKeyCode": 13,
    })
    browser.send("Input.dispatchKeyEvent", {
        "type": "char", "key": "Enter", "code": "Enter", "text": "\r",
        "windowsVirtualKeyCode": 13, "nativeVirtualKeyCode": 13,
    })
    browser.send("Input.dispatchKeyEvent", {
        "type": "keyUp", "key": "Enter", "code": "Enter",
        "windowsVirtualKeyCode": 13, "nativeVirtualKeyCode": 13,
    })


def set_input(browser: EdgeSession, selector: str, value: str) -> None:
    browser.evaluate(
        "(() => {const el=document.querySelector(" + json.dumps(selector) + ");"
        "if(!el) throw Error('input missing');"
        "const setter=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;"
        "setter.call(el," + json.dumps(value) + ");"
        "el.dispatchEvent(new Event('input',{bubbles:true}));el.focus()})()"
    )


def set_locale(browser: EdgeSession, locale: str) -> None:
    if browser.evaluate("document.documentElement.lang") != locale:
        browser.evaluate(
            "document.querySelector(" + json.dumps(f"button[lang={locale}]") + ").click()"
        )
    assert browser.evaluate("document.documentElement.lang") == locale
    assert browser.evaluate("document.documentElement.dir") == ("rtl" if locale == "ar" else "ltr")


def check_planner(browser: EdgeSession, locale: str) -> dict:
    browser.navigate(f"{BASE}/workspace/planner")
    set_locale(browser, locale)
    wait_for(browser, "document.querySelectorAll('[class*=catalogRow]').length>0")
    browser.evaluate("""(() => {
      const original=window.fetch.bind(window);
      window.__auditCalls=[];
      window.fetch=async (...args)=>{
        const reply=await original(...args);
        if(String(args[0]).includes('/api/v1/eligibility/check')){
          const request=JSON.parse(args[1].body);
          const result=await reply.clone().json();
          window.__auditCalls.push({http:reply.status,
            desired:request.desired_course_ids,
            statuses:result.checks.map(item=>item.status)});
        }
        return reply;
      };
    })()""")
    browser.evaluate("""(() => {
      const row=Array.from(document.querySelectorAll('[class*=catalogRow]'))
        .find(item=>item.textContent.includes('0420101'));
      if(!row) throw Error('synthetic course missing');
      row.querySelector('button').click();
    })()""")
    wait_for(browser, "document.querySelector('[class*=selectedList]')?.textContent.includes('0420101')")
    browser.evaluate("""Array.from(document.querySelectorAll('button'))
      .find(item=>item.textContent.trim()==='Check eligibility' ||
                  item.textContent.trim()==='فحص الأهلية').click()""")
    wait_for(browser, "location.pathname==='/workspace/results'")
    wait_for(browser, "document.querySelector('main')?.textContent.includes('Needs review') || document.querySelector('main')?.textContent.includes('يحتاج إلى مراجعة')")
    calls = browser.evaluate("window.__auditCalls")
    assert len(calls) == 1 and calls[0]["http"] == 200
    assert calls[0]["desired"] == ["0420101"]
    assert calls[0]["statuses"] == ["needs_review"]
    badge = browser.evaluate("document.querySelector('main').textContent")
    assert ("يحتاج إلى مراجعة" if locale == "ar" else "Needs review") in badge
    assert "0420101" in badge
    browser.screenshot(OUT / f"results-{locale}.png")
    browser.evaluate("document.querySelector('a[href=\"/workspace/planner\"]').click()")
    wait_for(browser, "location.pathname==='/workspace/planner'")
    wait_for(browser, "document.querySelector('main h1')?.textContent.includes('Course planner') || document.querySelector('main h1')?.textContent.includes('مخطط المقررات')")
    browser.evaluate("document.querySelector('[class*=selectedList] button').click()")
    wait_for(browser, "document.querySelector('[class*=selectedList]')===null")
    browser.evaluate("document.querySelector('a[href=\"/workspace/results\"]').click()")
    wait_for(browser, "location.pathname==='/workspace/results'")
    wait_for(browser, "document.querySelector('main h2')?.textContent.includes('No current results') || document.querySelector('main h2')?.textContent.includes('لا توجد نتائج حديثة')")
    assert ("لا توجد نتائج حديثة" if locale == "ar" else "No current results") in browser.evaluate(
        "document.querySelector('main').textContent"
    )
    return {"locale": locale, "live_core_http": 200, "requested_course": "0420101",
            "core_status": "needs_review", "stale_result_hidden": True}


def check_advisor_gate(browser: EdgeSession, locale: str) -> dict:
    browser.navigate(f"{BASE}/workspace/tree")
    set_locale(browser, locale)
    wait_for(browser, "document.querySelectorAll('.react-flow__node').length===45")
    browser.evaluate("""(() => {
      const original=window.fetch.bind(window);
      window.__advisorPosts=0;
      window.fetch=(...args)=>{
        if(String(args[0]).includes('/api/v1/advisor/message')) window.__advisorPosts++;
        return original(...args);
      };
    })()""")
    set_input(browser, "input[aria-label='Search all courses'],input[aria-label='بحث في جميع المقررات']", "0114150")
    press_enter(browser)
    wait_for(browser, "document.querySelector('[class*=detailTop] bdi')?.textContent==='0114150'")
    browser.evaluate("document.querySelector('aside a[href=\"/workspace/advisor\"]').click()")
    wait_for(browser, "location.pathname==='/workspace/advisor'")
    state_id = browser.evaluate("history.state?.usr?.course_context?.course_id")
    assert state_id == "0114150"
    assert browser.evaluate("document.querySelector('#advisor-question').disabled") is True
    assert browser.evaluate("Array.from(document.querySelectorAll('button')).some(button => (button.textContent.trim()==='Send'||button.textContent.trim()==='إرسال') && button.disabled)") is True
    assert browser.evaluate("window.__advisorPosts") == 0
    assert browser.evaluate("document.querySelector('[class*=transcript]')===null") is True
    assert browser.evaluate("document.querySelector('[class*=sourceCard]')===null") is True
    browser.screenshot(OUT / f"advisor-{locale}.png")
    return {"locale": locale, "selected_course": state_id, "composer_disabled": True,
            "message_posts": 0, "transcripts": 0, "citation_cards": 0}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for locale in ("en", "ar"):
        with tempfile.TemporaryDirectory(prefix="rg-journey-", dir=OUT) as profile:
            assert Path(profile).resolve().parent == OUT.resolve()
            browser = EdgeSession(profile)
            try:
                browser.width(1440)
                rows.append({"planner_results": check_planner(browser, locale),
                             "advisor_gate": check_advisor_gate(browser, locale),
                             "viewport": measure(browser)})
            finally:
                browser.close()
    (OUT / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Planner to Results to gated Advisor: PASS in English and Arabic")


if __name__ == "__main__":
    main()
