"""Tiny Chrome DevTools Protocol driver (no Node needed) for visual + functional QA.
Usage: python cdp.py <url> <out.png> [--wait ms] [--eval "js expr"] [--w 1440] [--h 950] [--mobile] [--full]
"""
import base64, json, os, shutil, subprocess, sys, tempfile, time, urllib.request
import websocket  # websocket-client

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
    args = sys.argv[1:]
    url = args[0]; out = args[1]
    wait = 1500; evaljs = None; w = 1440; h = 950; mobile = False
    i = 2
    while i < len(args):
        a = args[i]
        if a == "--wait": wait = int(args[i+1]); i += 2
        elif a == "--eval": evaljs = args[i+1]; i += 2
        elif a == "--eval-file":
            with open(args[i+1], "r", encoding="utf-8") as f: evaljs = f.read()
            i += 2
        elif a == "--w": w = int(args[i+1]); i += 2
        elif a == "--h": h = int(args[i+1]); i += 2
        elif a == "--mobile": mobile = True; i += 1
        else: i += 1
    port = 9400 + (os.getpid() % 400)
    ud = tempfile.mkdtemp(prefix="talon-cdp-", dir=r"F:\bm-build\logs")
    proc = subprocess.Popen([
        EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
        "--disable-extensions", "--mute-audio", "--autoplay-policy=no-user-gesture-required",
        f"--remote-debugging-port={port}", f"--user-data-dir={ud}", "about:blank"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws = None
    try:
        target = None
        for _ in range(80):
            try:
                data = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=1).read())
                pages = [t for t in data if t.get("type") == "page"]
                if pages: target = pages[0]; break
            except Exception: pass
            time.sleep(0.25)
        if not target: raise RuntimeError("no CDP target")
        ws = websocket.create_connection(target["webSocketDebuggerUrl"], timeout=60, max_size=64*1024*1024)
        seq = [0]; errors = []
        def send(method, params=None, timeout=45):
            seq[0] += 1
            my = seq[0]
            ws.send(json.dumps({"id": my, "method": method, "params": params or {}}))
            end = time.time() + timeout
            while time.time() < end:
                msg = json.loads(ws.recv())
                if msg.get("id") == my: return msg
                handle_event(msg)
            raise TimeoutError(method)
        def handle_event(msg):
            m = msg.get("method"); p = msg.get("params", {})
            if m == "Runtime.exceptionThrown":
                d = p.get("exceptionDetails", {})
                errors.append("EXC: " + (d.get("exception", {}).get("description") or d.get("text") or "")[:400])
            elif m == "Runtime.consoleAPICalled" and p.get("type") in ("error", "warning"):
                txt = " ".join(str(a.get("value", a.get("description", ""))) for a in p.get("args", []))
                if p.get("type") == "error": errors.append("CONSOLE: " + txt[:400])
            elif m == "Log.entryAdded":
                e = p.get("entry", {})
                if e.get("level") == "error" and "favicon" not in e.get("url", ""):
                    errors.append("LOG: " + e.get("text", "")[:300])
        send("Page.enable"); send("Runtime.enable"); send("Log.enable")
        mobile_ua = "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36"
        send("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 1 if mobile else 1, "mobile": mobile})
        if mobile:
            send("Emulation.setTouchEmulationEnabled", {"enabled": True})
            send("Network.setUserAgentOverride", {"userAgent": mobile_ua})
        send("Page.navigate", {"url": url})
        time.sleep(max(0.5, wait / 1000))
        result = None
        if evaljs:
            r = send("Runtime.evaluate", {"expression": evaljs, "awaitPromise": True, "returnByValue": True}, timeout=90)
            if "exceptionDetails" in r.get("result", {}):
                result = "EVAL-ERR: " + str(r["result"]["exceptionDetails"].get("exception", {}).get("description"))[:500]
            else:
                result = r.get("result", {}).get("result", {}).get("value")
            time.sleep(1.2)
        # drain events
        try:
            ws.settimeout(0.4)
            while True: handle_event(json.loads(ws.recv()))
        except Exception: pass
        ws.settimeout(60)
        shot = send("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": False}, timeout=60)
        with open(out, "wb") as f: f.write(base64.b64decode(shot["result"]["data"]))
        print("SHOT", out, os.path.getsize(out))
        if result is not None: print("EVAL:", json.dumps(result)[:1500] if not isinstance(result, str) else result[:1500])
        print("ERRORS:", json.dumps(errors[:8]) if errors else "none")
    finally:
        try: ws and ws.close()
        except Exception: pass
        try: proc.terminate(); proc.wait(timeout=4)
        except Exception:
            try: proc.kill()
            except Exception: pass
        shutil.rmtree(ud, ignore_errors=True)

if __name__ == "__main__":
    main()
