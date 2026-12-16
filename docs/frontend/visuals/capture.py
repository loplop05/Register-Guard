"""Export the disposable FE-AM-02 HTML study to review PNGs with local Edge."""

import base64
import json
import tempfile
import time
from pathlib import Path
from subprocess import DEVNULL, Popen
from urllib.parse import urlencode
from urllib.request import urlopen

import websocket


HERE = Path(__file__).resolve().parent
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
OUTPUT = HERE / "previews"


def capture(name: str, width: int, height: int, **query: str) -> None:
    OUTPUT.mkdir(exist_ok=True)
    url = f"{(HERE / 'fe-am-02.html').as_uri()}?{urlencode({'capture': '1', **query})}"
    target = OUTPUT / f"{name}.png"
    with tempfile.TemporaryDirectory(prefix="rg-design-edge-", ignore_cleanup_errors=True) as profile:
        process = Popen(
            [str(EDGE), "--headless=new", "--no-first-run", "--disable-extensions",
             "--disable-background-networking", "--remote-allow-origins=*",
             "--remote-debugging-port=0", f"--user-data-dir={profile}", "about:blank"],
            stdout=DEVNULL, stderr=DEVNULL,
        )
        try:
            port_file = Path(profile) / "DevToolsActivePort"
            for _ in range(100):
                if port_file.exists():
                    break
                time.sleep(0.1)
            if not port_file.exists():
                raise RuntimeError("Edge did not expose its debugging port")
            port = port_file.read_text().splitlines()[0]
            tabs = json.load(urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5))
            page = next(tab for tab in tabs if tab["type"] == "page")
            ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=12)
            try:
                command_id = 0

                def send(method: str, params: dict | None = None) -> dict:
                    nonlocal command_id
                    command_id += 1
                    ws.send(json.dumps({"id": command_id, "method": method, "params": params or {}}))
                    while True:
                        message = json.loads(ws.recv())
                        if message.get("id") == command_id:
                            if "error" in message:
                                raise RuntimeError(message["error"])
                            return message.get("result", {})

                send("Page.enable")
                send("Emulation.setDeviceMetricsOverride", {
                    "width": width, "height": height, "deviceScaleFactor": 1, "mobile": width < 768,
                })
                send("Page.navigate", {"url": url})
                time.sleep(0.8)
                send("Runtime.evaluate", {
                    "expression": "document.fonts.ready", "awaitPromise": True,
                })
                metrics = send("Runtime.evaluate", {
                    "expression": "({width:innerWidth,scroll:document.documentElement.scrollWidth})",
                    "returnByValue": True,
                })["result"]["value"]
                if metrics["width"] != width or metrics["scroll"] > width:
                    raise AssertionError(f"{name}: unexpected viewport or horizontal overflow: {metrics}")
                screenshot = send("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": False})
                target.write_bytes(base64.b64decode(screenshot["data"]))
                print(f"{name}: {target.stat().st_size} bytes, viewport={metrics['width']}, scroll={metrics['scroll']}")
            finally:
                ws.close()
        finally:
            process.terminate()
            process.wait(timeout=10)
            time.sleep(0.2)


def main() -> None:
    if not EDGE.exists():
        raise FileNotFoundError(f"Microsoft Edge not found: {EDGE}")
    OUTPUT.mkdir(exist_ok=True)
    for screen in ("overview", "about"):
        for language in ("en", "ar"):
            height = 1250 if screen == "overview" else 1500
            capture(f"{screen}-desktop-{language}", 1440, height, screen=screen, lang=language)
            capture(f"{screen}-tablet-{language}", 1024, height + 250, screen=screen, lang=language)
            capture(f"{screen}-mobile-{language}", 375, height + 400, screen=screen, lang=language)
            capture(f"{screen}-tablet-768-{language}", 768, height + 350, screen=screen, lang=language)
    capture("overview-mobile-320-en", 320, 1600, screen="overview", lang="en")
    capture("about-mobile-320-ar", 320, 1900, screen="about", lang="ar")
    capture("overview-reflow-720-en", 720, 1650, screen="overview", lang="en")
    capture("overview-wireframe-desktop", 1440, 1250, screen="overview", mode="wireframe")
    capture("overview-wireframe-mobile", 375, 1650, screen="overview", mode="wireframe")
    capture("about-wireframe-desktop", 1440, 1500, screen="about", mode="wireframe")
    capture("about-wireframe-mobile", 375, 1900, screen="about", mode="wireframe")
    capture("overview-layout-alternative", 1440, 1250, screen="overview", layout="alternate")
    capture("overview-empty-mobile", 375, 1650, screen="overview", state="empty")
    capture("overview-error-desktop", 1440, 1250, screen="overview", state="error")
    capture("components-desktop-en", 1440, 1300, screen="components", lang="en")
    capture("components-mobile-ar", 375, 2100, screen="components", lang="ar")
    capture("components-dialog-desktop", 1440, 1300, screen="components", overlay="dialog")
    capture("overview-more-mobile-ar", 375, 1650, screen="overview", lang="ar", overlay="more")


if __name__ == "__main__":
    main()
