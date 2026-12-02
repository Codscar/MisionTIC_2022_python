"""Abre la página pública del ticket (como un celular) y publica el estado como commit status."""
import json, os, re, time, urllib.request
from playwright.sync_api import sync_playwright

URL = os.environ["TICKET_URL"]
MI_TURNO = int(os.environ.get("MI_TURNO", "206"))
REPO, SHA, TOKEN = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_SHA"], os.environ["GITHUB_TOKEN"]
FIN = time.time() + 5 * 3600

def publicar(desc, state="pending"):
    print(time.strftime("%H:%M:%S"), desc, flush=True)
    body = json.dumps({"state": state, "context": "turno", "description": desc[:139]}).encode()
    req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/statuses/{SHA}", data=body, method="POST",
                                 headers={"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json"})
    try:
        urllib.request.urlopen(req, timeout=20).read()
    except Exception as e:
        print("status error", e, flush=True)

def leer(texto):
    t = " ".join(texto.split())
    m_at = re.search(r"([A-Z]{1,3}\s?-?\s?\d+)\s*Ticket en atenci", t)
    m_pe = re.search(r"(\d+)\s*Personas antes", t)
    m_mi = re.search(r"(\d+)\s*Minutos", t)
    return (m_at.group(1).replace(" ", "") if m_at else None,
            int(m_pe.group(1)) if m_pe else None,
            int(m_mi.group(1)) if m_mi else None, t)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(**p.devices["Pixel 5"], locale="es-CO", timezone_id="America/Bogota")
    pg = ctx.new_page()
    pg.goto(URL, wait_until="networkidle", timeout=90000)
    while time.time() < FIN:
        try:
            if "/qr/" not in pg.url:
                pg.goto(URL, wait_until="networkidle", timeout=90000)
            pg.wait_for_timeout(5000)
            at, pe, mi, t = leer(pg.inner_text("body"))
            if pe is None and at is None:
                publicar("SIN_DATO url=" + pg.url[-40:] + " | " + t[:80])
            else:
                publicar(f"atencion={at} antes={pe} min={mi}")
                num = int(re.sub(r"\D", "", at or "0") or 0)
                if (pe is not None and pe <= 0) or num >= MI_TURNO:
                    publicar(f"TU_TURNO atencion={at} antes={pe}", "success")
                    break
        except Exception as e:
            publicar("ERROR " + str(e)[:100])
        pg.wait_for_timeout(25000)
    b.close()
