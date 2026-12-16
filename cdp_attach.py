"""Attach to a running WebView2/Chrome remote debugging port for QA.

Usage: python cdp_attach.py [--port 9333] [--out shot.png] [--eval "js"] [--wait 1.0]
"""
import base64, json, sys, time, urllib.request
import websocket


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    args = sys.argv[1:]
    port = 9333
    out = None
    evaljs = None
    wait = 0.4
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--port":
            port = int(args[i + 1]); i += 2
        elif a == "--out":
            out = args[i + 1]; i += 2
        elif a == "--eval":
            evaljs = args[i + 1]; i += 2
        elif a == "--eval-file":
            with open(args[i + 1], "r", encoding="utf-8") as f:
                evaljs = f.read()
            i += 2
        elif a == "--wait":
            wait = float(args[i + 1]); i += 2
        else:
            i += 1

    data = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5).read())
    pages = [t for t in data if t.get("type") == "page"]
    if not pages:
        raise SystemExit("no page target")
    target = pages[0]
    ws = websocket.create_connection(target["webSocketDebuggerUrl"], timeout=90, max_size=128 * 1024 * 1024)
    seq = [0]
    errors = []

    def handle(msg):
        m = msg.get("method")
        p = msg.get("params", {})
        if m == "Runtime.exceptionThrown":
            d = p.get("exceptionDetails", {})
            errors.append("EXC: " + (d.get("exception", {}).get("description") or d.get("text") or "")[:600])
        elif m == "Runtime.consoleAPICalled" and p.get("type") in ("error", "warning"):
            txt = " ".join(str(a.get("value", a.get("description", ""))) for a in p.get("args", []))
            errors.append(("CONSOLE: " if p.get("type") == "error" else "WARN: ") + txt[:500])
        elif m == "Log.entryAdded":
            e = p.get("entry", {})
            if e.get("level") == "error" and "favicon" not in e.get("url", ""):
                errors.append("LOG: " + e.get("text", "")[:400])

    def send(method, params=None, timeout=90):
        seq[0] += 1
        my = seq[0]
        ws.send(json.dumps({"id": my, "method": method, "params": params or {}}))
        end = time.time() + timeout
        while time.time() < end:
            msg = json.loads(ws.recv())
            if msg.get("id") == my:
                return msg
            handle(msg)
        raise TimeoutError(method)

    try:
        send("Runtime.enable")
        send("Log.enable")
        if evaljs:
            r = send("Runtime.evaluate", {
                "expression": evaljs, "awaitPromise": True, "returnByValue": True,
                "userGesture": True
            }, timeout=180)
            if "exceptionDetails" in r.get("result", {}):
                print("EVAL-ERR:", str(r["result"]["exceptionDetails"].get("exception", {}).get("description"))[:2000])
            else:
                val = r.get("result", {}).get("result", {}).get("value")
                print("EVAL:", json.dumps(val, ensure_ascii=False)[:4000] if not isinstance(val, str) else val[:4000])
            time.sleep(wait)
        try:
            ws.settimeout(0.35)
            while True:
                handle(json.loads(ws.recv()))
        except Exception:
            pass
        if out:
            ws.settimeout(90)
            shot = send("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": False}, timeout=90)
            with open(out, "wb") as f:
                f.write(base64.b64decode(shot["result"]["data"]))
            import os
            print("SHOT", out, os.path.getsize(out))
        print("ERRORS:", json.dumps(errors[:10], ensure_ascii=False) if errors else "none")
    finally:
        try:
            ws.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
