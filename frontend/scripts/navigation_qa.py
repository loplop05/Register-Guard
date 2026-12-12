"""Measure the running RegisterGuard shell in headless Edge via CDP."""

import argparse
import base64
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen

import websocket

EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
WIDTHS = (360, 390, 720, 768, 1024, 1280, 1440, 1920)
ROUTES = (
    "/", "/how-it-works", "/about",
    "/workspace/tree", "/workspace/completed", "/workspace/planner",
    "/workspace/results", "/workspace/advisor", "/workspace/course/0114150",
)


class EdgeSession:
    def __init__(self, profile: str):
        self.process = subprocess.Popen(
            [str(EDGE), "--headless=new", "--no-first-run", "--disable-extensions",
             "--disable-background-networking", "--remote-allow-origins=*",
             "--remote-debugging-port=0", f"--user-data-dir={profile}", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        port_file = Path(profile) / "DevToolsActivePort"
        for _ in range(100):
            if port_file.exists():
                break
            time.sleep(.1)
        port = port_file.read_text().splitlines()[0]
        tabs = json.load(urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5))
        page = next(tab for tab in tabs if tab["type"] == "page")
        self.ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=15)
        self.request_id = 0
        self.send("Page.enable")
        self.send("Runtime.enable")

    def send(self, method: str, params: dict | None = None) -> dict:
        self.request_id += 1
        request_id = self.request_id
        self.ws.send(json.dumps({"id": request_id, "method": method, "params": params or {}}))
        while True:
            message = json.loads(self.ws.recv())
            if message.get("id") == request_id:
                if "error" in message:
                    raise RuntimeError(message["error"])
                return message.get("result", {})

    def evaluate(self, expression: str):
        result = self.send("Runtime.evaluate", {
            "expression": expression, "returnByValue": True, "awaitPromise": True,
        })["result"]
        if "exceptionDetails" in result:
            raise RuntimeError(result["exceptionDetails"])
        return result.get("value")

    def width(self, width: int):
        self.send("Emulation.setDeviceMetricsOverride", {
            "width": width, "height": 900, "deviceScaleFactor": 1, "mobile": False,
        })

    def navigate(self, url: str):
        self.send("Page.navigate", {"url": url})
        time.sleep(.9)
        self.evaluate("document.fonts.ready")

    def screenshot(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        data = self.send("Page.captureScreenshot", {
            "format": "png", "captureBeyondViewport": False,
        })["data"]
        path.write_bytes(base64.b64decode(data))

    def close(self):
        self.ws.close()
        self.process.terminate()
        self.process.wait(timeout=10)
        time.sleep(1)


METRICS = """(() => {
  const box = selector => document.querySelector(selector)?.getBoundingClientRect();
  const main = document.querySelector('main');
  const style = main && getComputedStyle(main);
  const header = box('header');
  const content = box('main');
  return {
    path: location.pathname, language: document.documentElement.lang,
    direction: document.documentElement.dir,
    viewport: innerWidth, client: document.documentElement.clientWidth,
    scroll: document.documentElement.scrollWidth,
    headerWidth: Math.round(header?.width ?? 0),
    headerHeight: Math.round(header?.height ?? 0),
    mainWidth: Math.round(content?.width ?? 0),
    innerWidth: Math.round((content?.width ?? 0) - parseFloat(style?.paddingInlineStart ?? '0') - parseFloat(style?.paddingInlineEnd ?? '0')),
    heading: document.querySelector('main h1')?.textContent?.trim() ?? '',
  };
})()"""


def measure(browser: EdgeSession) -> dict:
    return browser.evaluate(METRICS)


def run(base: str, out: Path, baseline: bool):
    records: list[dict] = []
    with tempfile.TemporaryDirectory(prefix="rg-navigation-edge-", ignore_cleanup_errors=True) as profile:
        browser = EdgeSession(profile)
        try:
            for width in WIDTHS:
                browser.width(width)
                for language in ("en", "ar"):
                    browser.navigate(f"{base}/workspace")
                    if language == "ar":
                        browser.evaluate("document.querySelector('button[lang=ar]').click()")
                        time.sleep(.2)
                    row = measure(browser)
                    row["case"] = "overview"
                    records.append(row)
                    print(f"{row['case']} {language} {width}: client={row['client']} scroll={row['scroll']} main={row['mainWidth']} inner={row['innerWidth']}")
                    if not baseline and width in (360, 390, 768, 1440):
                        browser.screenshot(out / f"overview-{width}-{language}.png")
                        if width in (390, 768, 1440):
                            control = "Menu" if width < 768 else ("More" if width < 1280 else "Planning")
                            browser.evaluate(f"Array.from(document.querySelectorAll('button')).find(b => b.textContent.trim() === {json.dumps(control if language == 'en' else {'Menu': 'القائمة', 'More': 'المزيد', 'Planning': 'التخطيط'}[control])})?.click()")
                            time.sleep(.25)
                            browser.screenshot(out / f"open-{control.lower()}-{width}-{language}.png")
                            records.append({"case": "menu", "width": width, "language": language,
                                            "control": control,
                                            "expanded": browser.evaluate("Array.from(document.querySelectorAll('button[aria-expanded]')).some(b => b.getAttribute('aria-expanded') === 'true')")})
            if not baseline:
                for width in (390, 768, 1440):
                    browser.width(width)
                    for language in ("en", "ar"):
                        for route in ROUTES:
                            browser.navigate(f"{base}{route}")
                            if language == "ar":
                                browser.evaluate("document.querySelector('button[lang=ar]').click()")
                                time.sleep(.15)
                            row = measure(browser)
                            row["case"] = "route"
                            records.append(row)
                            print(f"{route} {language} {width}: client={row['client']} scroll={row['scroll']} heading={row['heading']}")
                            if width in (390, 1440) and route in ("/workspace/tree", "/workspace/completed", "/workspace/planner", "/workspace/results", "/workspace/advisor"):
                                browser.screenshot(out / f"{route.rsplit('/', 1)[-1]}-{width}-{language}.png")
                browser.width(390)
                browser.navigate(f"{base}/workspace")
                browser.evaluate("window.scrollTo(0, 600)")
                time.sleep(.15)
                records.append({"case": "sticky", "top": browser.evaluate("document.querySelector('header').getBoundingClientRect().top")})
                browser.send("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce"}]})
                records.append({"case": "reduced-motion", "transition": browser.evaluate("getComputedStyle(document.querySelector('button[aria-expanded]')).transitionDuration")})
                browser.evaluate("Array.from(document.querySelectorAll('button')).find(b => b.textContent.trim() === 'Menu').click()")
                browser.send("Input.dispatchKeyEvent", {
                    "type": "keyDown", "key": "Escape", "code": "Escape", "windowsVirtualKeyCode": 27,
                })
                records.append({"case": "escape", "closed": browser.evaluate("document.querySelector('button[aria-controls=mobile-navigation]').getAttribute('aria-expanded') === 'false'"),
                                "focusReturned": browser.evaluate("document.activeElement === document.querySelector('button[aria-controls=mobile-navigation]')")})
                browser.navigate(f"{base}/workspace/tree")
                chosen = browser.evaluate("document.querySelector('button[role=option] bdi')?.textContent")
                browser.evaluate("document.querySelector('button[role=option]')?.click()")
                browser.evaluate("Array.from(document.querySelectorAll('button')).find(b => b.textContent.trim() === 'Mark completed')?.click()")
                browser.evaluate("document.querySelector('button[aria-controls=mobile-navigation]').click()")
                browser.evaluate("document.querySelector('#mobile-navigation a[href=\"/workspace/completed\"]').click()")
                time.sleep(.25)
                on_completed = browser.evaluate(f"location.pathname === '/workspace/completed' && document.querySelector('main').textContent.includes({json.dumps(chosen)})")
                browser.evaluate("document.querySelector('button[lang=ar]').click()")
                locale_preserved = browser.evaluate(f"document.documentElement.dir === 'rtl' && location.pathname === '/workspace/completed' && document.querySelector('main').textContent.includes({json.dumps(chosen)})")
                browser.evaluate("history.back()")
                time.sleep(.25)
                back = browser.evaluate("location.pathname")
                browser.evaluate("history.forward()")
                time.sleep(.25)
                forward = browser.evaluate("location.pathname")
                records.append({"case": "shared-state", "courseId": chosen, "completed": on_completed,
                                "localePreserved": locale_preserved, "back": back, "forward": forward})
                browser.width(768)
                browser.navigate(f"{base}/")
                browser.evaluate("document.querySelector('button[aria-controls=public-navigation]').click()")
                records.append({"case": "public-menu", "visible": browser.evaluate(
                    "getComputedStyle(document.querySelector('#public-navigation')).visibility === 'visible'"
                    " && document.querySelectorAll('#public-navigation a').length === 4")})
                browser.screenshot(out / "public-menu-768-en.png")
                browser.width(1440)
                browser.navigate(f"{base}/workspace")
                browser.evaluate("document.querySelector('button[aria-controls=planning-navigation]').focus()")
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
                time.sleep(.2)
                keyboard_open = browser.evaluate("document.querySelector('button[aria-controls=planning-navigation]').getAttribute('aria-expanded') === 'true'")
                browser.send("Input.dispatchKeyEvent", {
                    "type": "rawKeyDown", "key": "Tab", "code": "Tab",
                    "windowsVirtualKeyCode": 9, "nativeVirtualKeyCode": 9,
                })
                browser.send("Input.dispatchKeyEvent", {
                    "type": "keyUp", "key": "Tab", "code": "Tab",
                    "windowsVirtualKeyCode": 9, "nativeVirtualKeyCode": 9,
                })
                time.sleep(.1)
                tab_child = browser.evaluate("document.activeElement?.getAttribute('href') === '/workspace/completed'")
                records.append({"case": "keyboard", "enterOpens": keyboard_open, "tabReachesChild": tab_child})
        finally:
            browser.close()
    out.mkdir(parents=True, exist_ok=True)
    (out / "measurements.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    overflows = [row for row in records if row.get("scroll", 0) > row.get("client", 0)]
    print(f"Measured {len(records)} cases; horizontal overflow: {len(overflows)}")
    for row in overflows:
        print("OVERFLOW", row["case"], row.get("path"), row.get("language"), row.get("viewport"), row["scroll"] - row["client"])
    failed_checks = [row for row in records if row.get("case") == "menu" and not row.get("expanded")]
    failed_checks += [row for row in records if row.get("case") == "escape" and (not row["closed"] or not row["focusReturned"])]
    failed_checks += [row for row in records if row.get("case") == "shared-state" and (
        not row["completed"] or not row["localePreserved"] or row["back"] != "/workspace/tree" or row["forward"] != "/workspace/completed")]
    failed_checks += [row for row in records if row.get("case") == "public-menu" and not row["visible"]]
    failed_checks += [row for row in records if row.get("case") == "keyboard" and (
        not row["enterOpens"] or not row["tabReachesChild"])]
    print(f"Interaction failures: {len(failed_checks)}")
    for row in failed_checks:
        print("FAILED", row)
    return 1 if (overflows and not baseline) or failed_checks else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://127.0.0.1:5173")
    parser.add_argument("--out", type=Path, default=Path("artifacts/screenshots/navigation/after"))
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    sys.exit(run(args.base, args.out, args.baseline))
