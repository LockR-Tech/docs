"""Small helpers on python-docx for build_report.py: text with inline marks, tables in the template's style, captions."""
from __future__ import annotations

import copy
import re

from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HEAD_FILL = "FFE8E1"            # header fill of the template tables
TOTAL_CM = 15.9
MARK = re.compile(r"(\*\*.+?\*\*|`.+?`|_[^_ ][^_]*?_(?=[\s.,;:)]|$))")
LINK_RE = re.compile(r"(doi:\s*10\.\d{4,9}/[^\s,;]+|arXiv:\d{4}\.\d{4,5}|https?://[^\s<>)\]]+)")


class Writer:
    """Inserts content before a moving anchor element of the document body."""

    def __init__(self, doc, anchor):
        self.doc, self.anchor = doc, anchor
        self.fig = self.tab = 0
        self.labels = {"Figure": "Figure", "Table": "Table"}

    def _place(self, element):
        self.anchor.addprevious(element)

    def _add_hyperlink(self, p, url, text, size=None):
        r_id = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
        hl = OxmlElement("w:hyperlink")
        hl.set(qn("r:id"), r_id)
        r = OxmlElement("w:r")
        rPr = OxmlElement("w:rPr")
        c = OxmlElement("w:color")
        c.set(qn("w:val"), "0563C1")
        rPr.append(c)
        u = OxmlElement("w:u")
        u.set(qn("w:val"), "single")
        rPr.append(u)
        if size:
            sz = OxmlElement("w:sz")
            sz.set(qn("w:val"), str(int(size * 2)))
            rPr.append(sz)
            szCs = OxmlElement("w:szCs")
            szCs.set(qn("w:val"), str(int(size * 2)))
            rPr.append(szCs)
        r.append(rPr)
        t = OxmlElement("w:t")
        t.set(qn("xml:space"), "preserve")
        t.text = text
        r.append(t)
        hl.append(r)
        p._p.append(hl)

    def _plain_or_links(self, p, text, size=None, bold=None, color=None):
        pos = 0
        for m in LINK_RE.finditer(text):
            if m.start() > pos:
                self._plain_run(p, text[pos:m.start()], size, bold, color)
            raw = m.group(0)
            core = raw.rstrip(".,;:)")
            trail = raw[len(core):]
            if core.lower().startswith("doi:"):
                prefix, doi = core[:4], core[4:].lstrip()
                sep = core[4:len(core) - len(doi)]
                self._plain_run(p, prefix + sep, size, bold, color)
                self._add_hyperlink(p, f"https://doi.org/{doi}", doi, size)
            elif core.startswith("arXiv:"):
                aid = core.split(":", 1)[1]
                self._add_hyperlink(p, f"https://arxiv.org/abs/{aid}", core, size)
            else:
                self._add_hyperlink(p, core, core, size)
            if trail:
                self._plain_run(p, trail, size, bold, color)
            pos = m.end()
        if pos < len(text):
            self._plain_run(p, text[pos:], size, bold, color)

    @staticmethod
    def _plain_run(p, text, size=None, bold=None, color=None):
        if not text:
            return
        r = p.add_run(text)
        if size:
            r.font.size = Pt(size)
        if bold:
            r.bold = True
        if color:
            r.font.color.rgb = RGBColor.from_string(color)

    def runs(self, p, text, size=None, bold=None, color=None):
        for part in MARK.split(text):
            if not part:
                continue
            if part.startswith("**"):
                r = p.add_run(part[2:-2])
                r.bold = True
            elif part.startswith("`"):
                r = p.add_run(part[1:-1])
                r.font.name = "Consolas"
                r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
                r.font.size = Pt((size or 11) - 1.5)
            elif part.startswith("_") and part.endswith("_") and len(part) > 2:
                r = p.add_run(part[1:-1])
                r.italic = True
            else:
                self._plain_or_links(p, part, size, bold, color)
                continue
            if size and not part.startswith("`"):
                r.font.size = Pt(size)
            if bold:
                r.bold = True
            if color:
                r.font.color.rgb = RGBColor.from_string(color)
        return p

    def para(self, text, *, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=5, before=0, size=11, keep=False):
        p = self.doc.add_paragraph()
        p.alignment = align
        f = p.paragraph_format
        f.space_after, f.space_before, f.line_spacing = Pt(after), Pt(before), 1.08
        f.keep_with_next = keep
        self.runs(p, text, size)
        self._place(p._element)
        return p

    def h3(self, text):
        p = self.doc.add_paragraph(style="Heading 3")
        p.add_run(text)
        p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(9), Pt(3)
        p.paragraph_format.keep_with_next = True
        self._place(p._element)

    def h4(self, text):
        p = self.doc.add_paragraph()
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
        p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(7), Pt(2)
        p.paragraph_format.keep_with_next = True
        self._place(p._element)

    def bullets(self, items, size=11):
        for t in items:
            p = self.doc.add_paragraph()
            f = p.paragraph_format
            f.left_indent, f.first_line_indent = Cm(0.75), Cm(-0.45)
            f.space_after, f.line_spacing = Pt(2.5), 1.05
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            tabs = f.tab_stops
            tabs.add_tab_stop(Cm(0.75))
            self.runs(p, "•\t" + t, size)
            self._place(p._element)

    def code(self, text):
        table = self.doc.add_table(rows=1, cols=1)
        self._format(table, [TOTAL_CM])
        cell = table.cell(0, 0)
        self._shade(cell, "F6F6F6")
        cell.paragraphs[0].paragraph_format.space_after = Pt(0)
        for i, line in enumerate(text.strip("\n").split("\n")):
            p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
            p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(0), 1.0
            r = p.add_run(line)
            r.font.name = "Consolas"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
            r.font.size = Pt(8.5)
        self._no_split(table)
        self._place(table._element)
        self.gap()

    def caption(self, kind, text, *, keep_next):
        if kind == "Figure":
            self.fig += 1
            n = self.fig
        else:
            self.tab += 1
            n = self.tab
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        f = p.paragraph_format
        f.space_before, f.space_after, f.keep_with_next = Pt(5 if keep_next else 2), Pt(3 if keep_next else 8), keep_next
        r = p.add_run(f"{self.labels[kind]} ")
        r.italic, r.font.size = True, Pt(10)
        self._seq(p, kind, n)
        r = p.add_run(f". {text}")
        r.italic, r.font.size = True, Pt(10)
        self._place(p._element)
        return n

    @staticmethod
    def _seq(p, kind, n):
        for what, value in (("begin", None), (None, f" SEQ {kind} \\* ARABIC "), ("separate", None), ("t", str(n)), ("end", None)):
            r = p.add_run()
            r.italic, r.font.size = True, Pt(10)
            if what == "t":
                r.text = value
            elif what is None:
                i = OxmlElement("w:instrText")
                i.set(qn("xml:space"), "preserve")
                i.text = value
                r._element.append(i)
            else:
                c = OxmlElement("w:fldChar")
                c.set(qn("w:fldCharType"), what)
                r._element.append(c)

    def figure(self, path, text, width_cm=15.6):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(4), Pt(0)
        p.add_run().add_picture(str(path), width=Cm(width_cm))
        self._place(p._element)
        # alternative text
        for pr in p._element.iter(qn("wp:docPr")):
            pr.set("descr", text)
        return self.caption("Figure", text, keep_next=False)

    def table(self, title, header, body, widths, size=9, shade=None, bold_first=False, center=()):
        self.caption("Table", title, keep_next=True)
        table = self.doc.add_table(rows=1, cols=len(header))
        scale = TOTAL_CM / sum(widths)
        widths = [w * scale for w in widths]
        self._format(table, widths)
        for i, h in enumerate(header):
            c = table.rows[0].cells[i]
            self._cell(c, f"**{h}**", size, center=True)
            self._shade(c, HEAD_FILL)
        tr = table.rows[0]._tr.get_or_add_trPr()
        head = OxmlElement("w:tblHeader")
        tr.append(head)
        for ri, row in enumerate(body):
            cells = table.add_row().cells
            for i, v in enumerate(row):
                text = str(v)
                if bold_first and i == 0 and "**" not in text:
                    text = f"**{text}**"
                self._cell(cells[i], text, size, center=i in center)
                if shade:
                    fill = shade(ri, i, v)
                    if fill:
                        self._shade(cells[i], fill)
        for i, w in enumerate(widths):
            for r in table.rows:
                r.cells[i].width = Cm(w)
        self._no_split(table)
        if len(body) <= 6:                               # short tables stay on one page
            for r in table.rows[:-1]:
                for c in r.cells:
                    for p in c.paragraphs:
                        p.paragraph_format.keep_with_next = True
        self._place(table._element)
        self.gap()

    def gap(self, pts=4):
        p = self.doc.add_paragraph()
        p.paragraph_format.space_after, p.paragraph_format.space_before = Pt(0), Pt(0)
        p.paragraph_format.line_spacing = Pt(pts + 2)
        self._place(p._element)

    # ---- internals ----
    def _cell(self, cell, text, size, center=False):
        lines = text.split("\n")
        for k, line in enumerate(lines):
            p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
            p.paragraph_format.space_after, p.paragraph_format.space_before = Pt(1), Pt(1)
            p.paragraph_format.line_spacing = 1.0
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
            self.runs(p, line, size)

    @staticmethod
    def _shade(cell, fill):
        pr = cell._element.get_or_add_tcPr()
        for old in pr.findall(qn("w:shd")):
            pr.remove(old)
        s = OxmlElement("w:shd")
        s.set(qn("w:val"), "clear")
        s.set(qn("w:color"), "auto")
        s.set(qn("w:fill"), fill)
        pr.append(s)

    @staticmethod
    def _format(table, widths):
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        pr = table._element.tblPr
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            b = OxmlElement(f"w:{edge}")
            b.set(qn("w:val"), "single")
            b.set(qn("w:sz"), "4")
            b.set(qn("w:space"), "0")
            b.set(qn("w:color"), "808080")
            borders.append(b)
        pr.append(borders)
        mar = OxmlElement("w:tblCellMar")
        for side in ("left", "right"):
            m = OxmlElement(f"w:{side}")
            m.set(qn("w:w"), "70")
            m.set(qn("w:type"), "dxa")
            mar.append(m)
        pr.append(mar)
        grid = table._element.tblGrid
        for col, w in zip(grid.findall(qn("w:gridCol")), widths):
            col.set(qn("w:w"), str(int(w * 567)))

    @staticmethod
    def _no_split(table):
        for row in table.rows:
            pr = row._tr.get_or_add_trPr()
            pr.append(OxmlElement("w:cantSplit"))


def delete(element):
    element.getparent().remove(element)


def set_text(paragraph, text):
    """Replaces the text of a template paragraph, keeping the format of its first run."""
    first = paragraph.runs[0]
    for r in paragraph.runs[1:]:
        delete(r._element)
    first.text = text


def clone_row(table, row_index):
    new = copy.deepcopy(table.rows[row_index]._tr)
    table._tbl.append(new)
    return table.rows[-1]
