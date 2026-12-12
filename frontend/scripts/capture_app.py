"""Capture the running React app with local Microsoft Edge over CDP."""
import base64
import json
import time
from pathlib import Path
from urllib.request import urlopen

import websocket

EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
OUT = Path("artifacts/screenshots")


def main() -> None:
    import subprocess
    import sys
    import tempfile

    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="rg-app-edge-") as profile:
        process = subprocess.Popen([
            str(EDGE), "--headless=new", "--no-first-run", "--disable-extensions",
            "--disable-background-networking", "--remote-allow-origins=*",
            "--remote-debugging-port=0", f"--user-data-dir={profile}", "about:blank",
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            port_file = Path(profile) / "DevToolsActivePort"
            for _ in range(100):
                if port_file.exists():
                    break
                time.sleep(.1)
            port = port_file.read_text().splitlines()[0]
            tabs = json.load(urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5))
            tab = next(item for item in tabs if item["type"] == "page")
            ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=10)
            request_id = 0

            def send(method: str, params: dict | None = None) -> dict:
                nonlocal request_id
                request_id += 1
                ws.send(json.dumps({"id": request_id, "method": method, "params": params or {}}))
                while True:
                    event = json.loads(ws.recv())
                    if event.get("id") == request_id:
                        if "error" in event:
                            raise RuntimeError(event["error"])
                        return event

            send("Page.enable")
            send("Network.enable")
            send("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 1100, "deviceScaleFactor": 1, "mobile": False})

            def navigate(path: str, filename: str, arabic: bool = False) -> None:
                send("Page.navigate", {"url": f"http://127.0.0.1:5173{path}"})
                time.sleep(1.5)
                send("Runtime.evaluate", {"expression": "document.fonts.ready", "awaitPromise": True})
                if arabic:
                    send("Runtime.evaluate", {"expression": "document.querySelector('button[lang=ar]').click()"})
                    time.sleep(.5)
                result = send("Runtime.evaluate", {"expression": "({title:document.title,viewport:innerWidth,width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,resources:performance.getEntriesByType('resource').map(entry=>entry.name)})", "returnByValue": True})["result"]["result"]["value"]
                if result["width"] != result["scroll"]:
                    raise AssertionError(f"Horizontal overflow: {result}")
                external = [url for url in result["resources"] if not url.startswith("http://127.0.0.1:5173")]
                if external:
                    raise AssertionError(f"Unexpected external requests: {external}")
                shot = send("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": False})["result"]["data"]
                (OUT / filename).write_bytes(base64.b64decode(shot))
                print(f"{filename}: viewport={result['viewport']}, client={result['width']}, scroll={result['scroll']}, resources={len(result['resources'])}, external=0, title={result['title']}")

            navigate("/workspace", "overview-desktop-en.png")
            navigate("/about", "about-desktop-en.png")
            navigate("/about", "about-desktop-ar.png", arabic=True)
            ws.close()
        finally:
            process.terminate()
            process.wait(timeout=10)


if __name__ == "__main__":
    main()
