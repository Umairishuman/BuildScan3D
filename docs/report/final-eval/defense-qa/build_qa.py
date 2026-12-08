"""Build the defense Q&A PDF: python build_qa.py  ->  BuildScan3D-Defense-QA.html / .pdf (Chrome headless)."""
import html, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from qa_content import S  # noqa: E402

CSS = """
@page { size: A4; margin: 18mm 17mm 18mm 17mm;
  @bottom-center { content: counter(page); font: 9pt Calibri, Arial, sans-serif; color: #6B7280; }
  @top-right { content: "BuildScan 3D \\00B7  Defense Q&A"; font: 8.5pt Calibri, Arial, sans-serif; color: #9CA3AF; } }
@page :first { @bottom-center { content: none; } @top-right { content: none; } }
* { box-sizing: border-box; }
body { font-family: Calibri, Arial, sans-serif; font-size: 10.5pt; line-height: 1.42; color: #1F2937; margin: 0; }
.cover { height: 255mm; display: flex; flex-direction: column; justify-content: center; page-break-after: always; }
.cover .kick { color: #2563EB; font-weight: 700; letter-spacing: .12em; font-size: 10pt; text-transform: uppercase; }
.cover h1 { font-size: 32pt; color: #0F2A5F; margin: 6pt 0 4pt; line-height: 1.1; }
.cover .sub { font-size: 13pt; color: #374151; margin-bottom: 22pt; }
.cover .box { border-left: 3pt solid #2563EB; padding: 6pt 12pt; background: #F3F6FC; font-size: 10pt; color: #374151; }
.cover .box p { margin: 3pt 0; }
.toc { margin-top: 22pt; font-size: 10.5pt; }
.toc div { padding: 2pt 0; border-bottom: 0.5pt dotted #CBD5E1; display: flex; justify-content: space-between; }
.toc span.n { color: #6B7280; }
h2 { font-size: 15pt; color: #0F2A5F; border-bottom: 1.2pt solid #0F2A5F; padding-bottom: 3pt; margin: 0 0 9pt;
     page-break-after: avoid; }
section { page-break-before: always; }
.qa { margin: 0 0 9pt; page-break-inside: avoid; }
.q { font-weight: 700; color: #0F2A5F; margin-bottom: 2pt; display: flex; gap: 6pt; }
.q .num { color: #2563EB; min-width: 24pt; }
.must { display: inline-block; font-size: 7.5pt; font-weight: 700; color: #fff; background: #0F2A5F; border-radius: 3pt;
        padding: 0 4pt; margin-right: 4pt; letter-spacing: .05em; vertical-align: 1pt; }
.a { margin-left: 30pt; padding-left: 8pt; border-left: 1.5pt solid #DBE4F3; }
.a ul, .a ol { margin: 2pt 0 2pt 0; padding-left: 15pt; }
.a li { margin: 1pt 0; }
.a i { color: #8A5A16; }
code { font-family: Consolas, monospace; font-size: 9pt; background: #F1F5F9; padding: 0 2pt; border-radius: 2pt; }
"""


def main():
    total = sum(len(q) for _, q in S)
    must = sum(1 for _, qs in S for q, _ in qs if q.startswith("!"))
    out = ["<!DOCTYPE html><html><head><meta charset='utf-8'><title>BuildScan 3D - Defense Q&amp;A</title>",
           f"<style>{CSS}</style></head><body>"]
    toc = "".join(f"<div><span>{html.escape(t)}</span><span class='n'>{len(q)} questions</span></div>" for t, q in S)
    out.append(f"""<div class='cover'><div class='kick'>FYP-1 final evaluation · preparation</div>
<h1>BuildScan 3D<br>Defense questions and answers</h1>
<div class='sub'>{total} likely panel questions with answers from the final report and the project records</div>
<div class='box'><p><b>How to use it.</b> Answers are written to be said, not read. Every number comes from the final report
(6 December 2026) or the run log, with its run (R-), decision (D-) or open-item (O-, OD-) ID. Results after the report,
from the branch <code>feature/robust-capture</code>, are marked <b>branch</b>.</p>
<p><span class='must'>MUST</span> marks the {must} questions to prepare first. <i style='color:#8A5A16'>Brown italic text</i> is a
note for you (what to check or prepare), not part of the answer.</p>
<p>Rule for the room: when something was not measured, say "not measured". Admitting a limit the report already states
is safer than defending it.</p></div>
<div class='toc'>{toc}</div></div>""")
    n = 0
    for title, qs in S:
        out.append(f"<section><h2>{html.escape(title)}</h2>")
        for q, a in qs:
            n += 1
            is_must = q.startswith("!")
            q = q.lstrip("!")
            badge = "<span class='must'>MUST</span>" if is_must else ""
            out.append(f"<div class='qa'><div class='q'><span class='num'>Q{n}</span><span>{badge}{html.escape(q)}</span></div>"
                       f"<div class='a'>{a}</div></div>")
        out.append("</section>")
    out.append("</body></html>")
    h = HERE / "BuildScan3D-Defense-QA.html"
    h.write_text("\n".join(out), encoding="utf-8")
    chrome = os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    pdf = HERE / "BuildScan3D-Defense-QA.pdf"
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", h.as_uri()], check=True, capture_output=True)
    print(f"{n} questions ({must} must-know) -> {pdf}")


if __name__ == "__main__":
    main()
