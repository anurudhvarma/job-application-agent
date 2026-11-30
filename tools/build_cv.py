"""Build a one-page CV (.docx) from profile/cv_content.json, then export PDF with Microsoft Word.

    python tools/build_cv.py [--content profile/cv_content.json] [--out profile/resume_v2.docx] [--font-size 10]

Layout: A4, narrow margins, Calibri, centered header, section rules, role line with right-aligned dates.
PDF export + page count use Word via PowerShell COM (Windows + Word required).
"""
import argparse
import json
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT  # noqa: F401
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent


def add_hyperlink(par, text, url, size):
    part = par.part
    r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), r_id)
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    color = OxmlElement("w:color"); color.set(qn("w:val"), "1F4E99"); rpr.append(color)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rpr.append(u)
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rpr.append(sz)
    r.append(rpr)
    t = OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve"); r.append(t)
    h.append(r)
    par._p.append(h)


def bottom_border(par):
    ppr = par._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    for k, v in {"w:val": "single", "w:sz": "6", "w:space": "1", "w:color": "404040"}.items():
        b.set(qn(k), v)
    pbdr.append(b)
    ppr.append(pbdr)


def tight(par, before=0, after=0, line=1.0):
    pf = par.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line


def add_rich(par, text, size, bold_all=False):
    """**bold** segments supported."""
    parts = text.split("**")
    for i, seg in enumerate(parts):
        if not seg:
            continue
        run = par.add_run(seg)
        run.font.size = Pt(size)
        run.bold = bold_all or (i % 2 == 1)


def build(c, out, fs):
    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    sec.top_margin = sec.bottom_margin = Cm(1.2)
    sec.left_margin = sec.right_margin = Cm(1.5)
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    st.font.size = Pt(fs)
    text_width = sec.page_width - sec.left_margin - sec.right_margin

    p = doc.add_paragraph(); tight(p, after=1); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(c["name"].upper()); r.bold = True; r.font.size = Pt(fs + 8)

    p = doc.add_paragraph(); tight(p, after=4); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, item in enumerate(c["contact"]):
        if i:
            p.add_run("  |  ").font.size = Pt(fs - 0.5)
        if isinstance(item, dict):
            add_hyperlink(p, item["text"], item["url"], fs - 0.5)
        else:
            p.add_run(item).font.size = Pt(fs - 0.5)

    def heading(title):
        h = doc.add_paragraph(); tight(h, before=5, after=2)
        rr = h.add_run(title.upper()); rr.bold = True; rr.font.size = Pt(fs + 1); rr.font.color.rgb = RGBColor(0x1F, 0x1F, 0x1F)
        bottom_border(h)

    def bullet(text):
        b = doc.add_paragraph(style="List Bullet"); tight(b, after=1)
        b.paragraph_format.left_indent = Cm(0.45); b.paragraph_format.first_line_indent = Cm(-0.3)
        add_rich(b, text, fs)

    def role_line(left, right, sub=None):
        rl = doc.add_paragraph(); tight(rl, before=3, after=1)
        rl.paragraph_format.tab_stops.add_tab_stop(text_width, WD_TAB_ALIGNMENT.RIGHT)
        add_rich(rl, left, fs, bold_all=False)
        if sub:
            s = rl.add_run(" — " + sub); s.font.size = Pt(fs); s.italic = True
        rr = rl.add_run("\t" + right); rr.font.size = Pt(fs); rr.bold = True; rr.italic = True

    heading("Summary")
    p = doc.add_paragraph(); tight(p, after=1); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_rich(p, c["summary"], fs)

    heading("Work Experience")
    for job in c["experience"]:
        role_line(f"**{job['title']}, {job['company']}**", job["dates"], job.get("location"))
        for b in job["bullets"]:
            bullet(b)

    if c.get("projects"):
        heading("Project")
        for pr in c["projects"]:
            rl = doc.add_paragraph(); tight(rl, before=2, after=1)
            add_rich(rl, f"**{pr['name']}**", fs)
            s = rl.add_run(" — " + pr["stack"] + "  |  "); s.font.size = Pt(fs); s.italic = True
            add_hyperlink(rl, pr["link_text"], pr["url"], fs)
            for b in pr["bullets"]:
                bullet(b)

    heading("Technical Skills & Certifications")
    for line in c["skills"]:
        bullet(line)

    heading("Education")
    for e in c["education"]:
        bullet(e)

    doc.save(out)


def word_export(docx_path, pdf_path):
    ps = f"""
$w = New-Object -ComObject Word.Application; $w.Visible = $false
try {{
  $d = $w.Documents.Open('{docx_path}', $false, $true)
  $pages = $d.ComputeStatistics(2)
  $d.ExportAsFixedFormat('{pdf_path}', 17)
  $d.Close($false); Write-Output "PAGES=$pages"
}} finally {{ $w.Quit() }}
"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    for line in r.stdout.splitlines():
        if line.startswith("PAGES="):
            return int(line.split("=")[1])
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--content", default=str(ROOT / "profile" / "cv_content.json"))
    ap.add_argument("--out", default=str(ROOT / "profile" / "resume_v2.docx"))
    ap.add_argument("--font-size", type=float, default=10)
    a = ap.parse_args()
    c = json.loads(Path(a.content).read_text(encoding="utf-8"))
    out = Path(a.out).resolve()
    build(c, out, a.font_size)
    pages = word_export(str(out), str(out.with_suffix(".pdf")))
    print(f"Saved {out.name} and {out.with_suffix('.pdf').name}; pages={pages}")


if __name__ == "__main__":
    main()
