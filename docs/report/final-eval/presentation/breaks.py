"""breaks.py deck.pdf: line ends that split an ID (R-136), a number from its unit, or a range, read with pdftotext -raw."""
import sys, re, subprocess
txt = subprocess.run(["pdftotext", "-raw", "-enc", "UTF-8", sys.argv[1], "-"], capture_output=True).stdout.decode("utf-8")
UNIT = re.compile(r"^(%|min|ms|s|m|m²|dB|GB|MB|mm|cm|FPS|°)([,.;:)]|$)")
n = 0
for pg, page in enumerate(txt.split("\f"), 1):
    lines = [l.rstrip() for l in page.split("\n")]
    for i, l in enumerate(lines[:-1]):
        nxt = lines[i + 1].lstrip()
        if not l or not nxt:
            continue
        last = l.split()[-1]
        if (re.search(r"(^|\()[A-Z]{1,2}-$", last) or re.search(r"\d-$", last) or last in ("–", "→", "±", "−")
                or re.search(r"\d[–−]$", last) or (re.search(r"\d$", last) and UNIT.match(nxt))
                or (last in ("scan", "scans", "RTX", "within") and re.match(r"[#\d]", nxt))):
            n += 1
            print(f"page {pg}: ...{l[-45:]} | {nxt[:30]}")
print(n, "suspect line ends")
