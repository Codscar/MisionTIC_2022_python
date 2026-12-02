import re, sys, urllib.request
def get(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"}), timeout=30)
        return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, str(e)
B = "https://zeroq.cl"
for path in ["/api/v1/lines/35731", "/api/v1/lines/35731/info", "/api/v1/offices/3698", "/api/v1/offices/3698/state",
             "/api/v1/offices/3698/lines", "/api/v2/lines/35731", "/api/v2/offices/3698", "/api/v3/offices/3698",
             "/api/v1/state?office_id=3698", "/api/v1/lines/35731/state"]:
    s, t = get(B + path)
    print("EP", s, path, "::", t[:2500].replace("\n", " "))
_, html = get(B + "/home")
src = get(B + [j for j in re.findall(r'src="(/static/js/main[^"]+\.js)"', html)][0])[1]
for m in re.finditer(r'"/state"|"/lines"|\(T,"|qr/|path:"/qr', src):
    print("@@", m.start(), src[max(0, m.start()-400):m.start()+400].replace("\n", " "))
