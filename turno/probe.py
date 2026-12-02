import asyncio, sys
from playwright.async_api import async_playwright

URL = sys.argv[1]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        pg.on("request", lambda r: print("REQ", r.resource_type, r.method, r.url[:200]) if r.resource_type in ("xhr", "fetch", "websocket", "document", "eventsource") else None)
        def on_ws(ws):
            print("WS", ws.url)
            ws.on("framesent", lambda f: print("WS>", str(f)[:800]))
            ws.on("framereceived", lambda f: print("WS<", str(f)[:1500]))
        pg.on("websocket", on_ws)
        async def on_resp(r):
            if r.request.resource_type in ("xhr", "fetch") and "/static/" not in r.url and "offices/web" not in r.url and "categories" not in r.url:
                try:
                    t = await r.text()
                    print("RESP", r.status, r.url[:200], "::", t[:1500].replace("\n", " "))
                except Exception as e:
                    print("RESP-ERR", r.url, e)
        pg.on("response", lambda r: asyncio.ensure_future(on_resp(r)))
        resp = await pg.goto(URL, wait_until="domcontentloaded", timeout=60000)
        print("STATUS", resp.status if resp else None)
        await pg.wait_for_timeout(45000)
        print("=== BODY TEXT ===")
        print(await pg.inner_text("body"))
        print("=== HTML (first 6000) ===")
        print((await pg.content())[:6000])
        await b.close()

asyncio.run(main())
