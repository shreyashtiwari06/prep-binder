from common import *

TEAL = colors.HexColor("#117A65"); TEALL = colors.HexColor("#E8F6F3")
codest = ParagraphStyle("c2", fontName="DVM", fontSize=7.5, leading=10.4, textColor=colors.HexColor("#1b1b1b"))

def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>").replace("  ", "&nbsp;&nbsp;")

def step(n, head, tag):
    t = Table([[Paragraph(f'<font color="white"><b>{("STEP " + str(n)) if isinstance(n, int) else n}</b></font>', ParagraphStyle("sn", parent=body, alignment=1, fontSize=10)),
                Paragraph(f'<b>{head}</b><br/><font size="8.6" color="#5A6472">{tag}</font>', ParagraphStyle("sh", parent=body, fontSize=13, leading=17, textColor=PURP))]],
              colWidths=[22*mm, W-22*mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), PURP), ("BACKGROUND", (1, 0), (1, 0), PURPL), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return t

def think(q):
    t = Table([[Paragraph('<font color="white"><b>THINK<br/>FIRST</b></font>', ParagraphStyle("tf", parent=small, alignment=1, textColor=colors.white, fontSize=8)),
                Paragraph(q + ' <font color="#5A6472"><i>Pause and answer before reading on.</i></font>', body)]], colWidths=[18*mm, W-18*mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), ACC), ("BACKGROUND", (1, 0), (1, 0), WARM), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t

def verdict(good, html):
    return box(("<b>What we gained:</b> " if good else "<b>Why it breaks down:</b> ") + html, bg=GREENL if good else REDL, bar=GREEN if good else RED)

def twocode(java, py, hj="Java", hp="Python"):
    hs = ParagraphStyle("hc", parent=small, fontName="DVB", textColor=colors.white)
    t = Table([[Paragraph(hj, hs), Paragraph(hp, hs)], [Paragraph(esc(java), codest), Paragraph(esc(py), codest)]], colWidths=[W/2, W/2])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#B0661A")), ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#2E6DA4")),
                           ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F7F7F9")), ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("INNERGRID", (0, 0), (-1, -1), 0.6, LINE),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t

