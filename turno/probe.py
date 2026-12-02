import re, sys, urllib.request
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8", "replace")
html = get("https://zeroq.cl/home")
js = re.findall(r'src="(/static/js/[^"]+\.js)"', html)
print("JS", js)
for j in js:
    src = get("https://zeroq.cl" + j)
    for m in re.finditer(r'qr/|/lines|line_id|\bturn|meeting', src):
        a = max(0, m.start() - 300)
        print("@@", j, m.start(), src[a:m.start() + 500].replace("\n", " "))
        print()
