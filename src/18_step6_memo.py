"""Step 6: the one-page memo (pitch-book "industry section" style), as PDF and Markdown, plus a number trace.

Every number in the memo text is filled in from src/step6_facts.py (Step 2-5 outputs and the sourced outside
benchmarks). After writing, the script lists every number in the memo text and checks it against the facts;
anything it can't match is printed for a human to review (years, counts of draws, etc.).
Run after src/17_step6_final_charts.py. Needs reportlab.
Writes outputs/final/memo_one_page.pdf, outputs/final/memo_one_page.md, outputs/final/memo_number_trace.csv.
"""
import sys, re, pathlib, csv
import matplotlib
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from step6_facts import load

F, names, P, A = load(ROOT)
OUT = ROOT / "outputs" / "final"

# Fonts: DejaVu ships with matplotlib and has the ₹ sign
fd = pathlib.Path(matplotlib.get_data_path()) / "fonts" / "ttf"
pdfmetrics.registerFont(TTFont("DV", str(fd / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVB", str(fd / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DVI", str(fd / "DejaVuSans-Oblique.ttf")))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")

NAVY, ORANGE, INK, MUTED, RULE, TINT = (colors.HexColor(h) for h in ["#14213d", "#f47230", "#1f1f1f", "#6b6b6b", "#d0d0d0", "#f4f5f8"])


def ind(x, d=0):
    """Indian digit grouping: 178319 -> 1,78,319."""
    s = f"{x:.{d}f}"; whole, _, frac = s.partition(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]; parts = []
        while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        whole = ",".join(parts + [tail])
    return whole + ("." + frac if frac else "")


c1 = lambda k: f"{F[k]:.1f}"      # crore to 1 decimal
p0 = lambda k: f"{F[k]:.0f}"      # whole per cent

# ------------------------------------------------------------------ text (one place, used by PDF and Markdown)
SECTION = "INDUSTRY OVERVIEW  |  SMALL-TICKET DIGITAL LENDING, INDIA"
DATE = "December 2026"
HEADLINE = (f"A ₹1,000 monthly EMI fits {c1('TAM_1000')} crore Indian households; "
            f"{c1('SAM_1000')} crore are within a digital lender's reach")
SUB = ("Who can afford a ₹X EMI? A bottom-up sizing from 2,61,953 household budgets in MoSPI's "
       "Household Consumption Expenditure Survey 2023-24")

KPIS = [
    (f"{c1('TAM_1000')} cr", "TAM at ₹1,000",
     f"{p0('TAM_pct_1000')}% of households have the free cash for it (95% range {c1('TAM_lo_1000')}–{c1('TAM_hi_1000')} cr)"),
    (f"{c1('SAM_1000')} cr", "SAM at ₹1,000",
     f"Already pay online and earn. {c1('SAM_1000_stress')}–{c1('SAM_1000_upper')} cr across assumption scenarios"),
    (f"{F['SOM_high_1000']:.2f} cr", "SOM ceiling",
     f"One large lender's borrower base = {p0('SOM_high_pct_SAM_1000')}% of the ₹1,000 SAM"),
    (f"₹{F['pool_peak_emi']:,}", "Sweet spot",
     f"SAM × EMI × 12 peaks at ₹{F['pool_peak_rs_crore']/1e5:.2f} lakh crore a year"),
]

sam_tam_1000 = 100 * F["SAM_1000"] / F["TAM_1000"]
F.put("SAM_over_TAM_1000_pct", sam_tam_1000, "SAM_1000 ÷ TAM_1000 (price table)")
TAKEAWAYS = [
    ("Large but price-sensitive.",
     f"TAM falls from {c1('TAM_1000')} crore households at ₹1,000 to "
     f"{c1('TAM_2000')} crore at ₹2,000 and {c1('TAM_5000')} crore at ₹5,000."),
    ("Digital reach is the binding filter.",
     f"Only {sam_tam_1000:.0f}% of households that can afford ₹1,000 already pay online and have an earning activity. "
     f"Under the generous essentials list SAM stalls at about {c1('SAM_1000_upper')} crore at any EMI up to ₹2,000: "
     "money stops being the constraint."),
    ("Two segments are the core market.",
     f"Urban salaried (S5) and rural farm and business families (S4) are {p0('S4S5_share_SAM_1000_pct')}% of the ₹1,000 SAM. "
     f"The next frontier is rural labour families (S3): {p0('S3_TAM_pct_1000')}% can afford ₹1,000, "
     f"but only {p0('S3_SAM_pct_1000')}% also pay online and earn."),
    ("Price at ₹1,000–2,500.",
     f"Yearly repayment capacity is flat between ₹2,000 and ₹3,000 (₹{F['POOL_2000']/1e5:.2f}–{F['POOL_2500']/1e5:.2f} lakh crore) "
     f"and peaks at ₹{F['pool_peak_emi']:,}. ₹1,000 matches the FY25 average fintech personal loan "
     f"(₹{ind(F['face_fy25_avg_ticket_rs'])}) repaid over about a year (illustrative)."),
    ("Above ₹3,000 the market is mostly one segment.",
     f"S6 ('light essentials, big purchases') is {p0('S6_share_SAM_5000_pct')}% of the ₹5,000 SAM, and "
     f"{p0('S6_big_durables_pct')}% of S6 bought a large durable that year, so part of its room is money already spent."),
    ("A lender's share is small even at scale.",
     f"A large lender's {F['moneyview_monetized_users_m']:.2f} million cumulative borrowers is {p0('SOM_high_pct_SAM_1000')}% "
     f"of the ₹1,000 SAM. Active books are smaller still: Kissht's {F['kissht_active_customers_m']:.2f} million active customers are "
     f"{p0('kissht_active_to_base_pct')}% of its {F['kissht_customer_base_m']:.2f} million customer base."),
]
RISKS = [
    "Spending, not income: HCES has no income or savings question, so free cash is a cautious proxy for room to repay.",
    f"The essentials list and buffer move the answer most: the ₹1,000 TAM runs {c1('TAM_1000_stress')}–{c1('TAM_1000_upper')} crore across "
    f"scenarios, while sampling error is ±{F['TAM_1000_halfwidth_pct']:.1f}% (TAM) and ±{F['SAM_1000_halfwidth_pct']:.1f}% (SAM).",
    "SOM caps are lender counts of people over time (one borrower is treated as one household), so they are ceilings.",
    "SAM filters (online payment, earning activity) are our tabulation of survey answers, not yet checked against a MoSPI table.",
]
METHOD = ("Method. Free cash = a household's monthly spending minus its own spending on essentials (food, fuel, rent paid, education, "
          "health, travel, phone and services, toiletries, consumer taxes, clothing). TAM = households whose free cash ≥ the EMI. "
          "SAM = TAM that bought or paid online in the last year and has an earning activity. SOM = the smaller of SAM and a real lender's "
          f"borrower count. Survey-weighted to {F['all_hh_cr']:.2f} crore households; reproduces MoSPI's published average spending within 0.2%. "
          "95% ranges: 1,000 cluster-bootstrap re-draws of survey villages and blocks. Segments: weighted k-prototypes (6 segments).")
SOURCES = ("Sources: MoSPI HCES 2023-24 unit-level data and press notes (27 Dec 2024, 30 Jan 2025); Moneyview Ltd KPI resolution for RHP "
           "(20 Sep 2026; 11.90 million monetized users, Jun 2026); OnEMI Technology Solutions (Kissht) Abridged Prospectus, RHP dated "
           "25 Apr 2026 (2.87 million active customers and 11.17 million customer base, Dec 2025); FACE, FinTech Personal Loans FY25 "
           "(CRIF High Mark data); RBI Master Direction on Microfinance Loans, 2022 (50% repayment cap, used by analogy in the stress case).")

# Price table (central + scenarios side by side)
TABLE_HEAD = ["EMI a\nmonth", "TAM", "SAM\ncentral", "SAM\nstress", "SAM\nupper", "SOM %\nof SAM", "Pool, ₹ '000\ncr a year"]
grid = A[(A.segment == "All") & (A.level == "SAM")]
def g(bk, cp, emi): return grid[(grid.basket == bk) & (grid.cap == cp) & (grid.emi == emi)].households.iloc[0] / 1e7
TABLE = []
for _, r in P.iterrows():
    e = int(r.emi_rs)
    TABLE.append([f"₹{e:,}", f"{r.TAM_crore_hh:.1f}", f"{r.SAM_crore_hh:.1f}", f"{g('broad','50pct',e):.1f}", f"{g('main','100pct',e):.1f}",
                  f"{r.SOM_high_pct_of_SAM:.0f}%", f"{r.SAM_annual_emi_capacity_rs_crore/1e3:.0f}"])
    for nm, v in [("stress", g('broad', '50pct', e)), ("upper", g('main', '100pct', e))]:
        F.put(f"SAM_{e}_{nm}_tbl", v, f"outputs/step5_funnel_all_scenarios.csv | SAM, All, emi={e}, {nm}")
    F.put(f"POOL_{e}_thousand_cr", r.SAM_annual_emi_capacity_rs_crore / 1e3, f"price table emi_rs={e}: pool ÷ 1,000")

# ------------------------------------------------------------------ PDF
W, H = landscape(A4); M = 26
pdf = canvas.Canvas(str(OUT / "memo_one_page.pdf"), pagesize=(W, H))
pdf.setTitle("Who can afford a ₹X monthly EMI? Industry overview"); pdf.setAuthor("Portfolio project")

def para(text, x, ytop, w, size=7.2, lead=None, font="DV", color=INK, align=0):
    st = ParagraphStyle("p", fontName=font, fontSize=size, leading=lead or size * 1.28, textColor=color, alignment=align)
    p = Paragraph(text, st); _, h = p.wrap(w, 1000); p.drawOn(pdf, x, ytop - h); return h

def heading(text, x, y, w):
    pdf.setFont("DVB", 8.2); pdf.setFillColor(NAVY); pdf.drawString(x, y - 7, text)
    pdf.setStrokeColor(ORANGE); pdf.setLineWidth(1.2); pdf.line(x, y - 10, x + w, y - 10)
    return 14

def image(name, x, ytop, w):
    ir = ImageReader(str(OUT / name)); iw, ih = ir.getSize(); h = w * ih / iw
    pdf.drawImage(ir, x, ytop - h, w, h, mask="auto"); return h

# Header band
pdf.setFillColor(NAVY); pdf.rect(0, H - 22, W, 22, stroke=0, fill=1)
pdf.setFillColor(colors.white); pdf.setFont("DVB", 7.5); pdf.drawString(M, H - 14.5, SECTION)
pdf.setFont("DV", 7.5); pdf.drawRightString(W - M, H - 14.5, DATE)
y = H - 30
y -= para(HEADLINE, M, y, W - 2 * M, size=15, lead=18, font="DVB", color=NAVY) + 3
y -= para(SUB, M, y, W - 2 * M, size=8.5, color=MUTED) + 7

# KPI tiles
tw = (W - 2 * M - 3 * 10) / 4; th = 50
for i, (big, lab, note) in enumerate(KPIS):
    x = M + i * (tw + 10)
    pdf.setFillColor(TINT); pdf.rect(x, y - th, tw, th, stroke=0, fill=1)
    pdf.setFillColor(ORANGE); pdf.rect(x, y - th, 3, th, stroke=0, fill=1)
    pdf.setFillColor(NAVY); pdf.setFont("DVB", 17); pdf.drawString(x + 10, y - 21, big)
    pdf.setFont("DVB", 7.5); pdf.setFillColor(INK); pdf.drawString(x + 10 + pdfmetrics.stringWidth(big, "DVB", 17) + 6, y - 20, lab.upper())
    para(note, x + 10, y - 27, tw - 16, size=6.9, color=MUTED)
y -= th + 12

# Three columns
cw = [262, 262, W - 2 * M - 262 * 2 - 2 * 12]; cx = [M, M + 262 + 12, M + 2 * (262 + 12)]
top = y
# Column 1: demand curve, segments
yy = top; yy -= heading("Who can afford each EMI (crore households)", cx[0], yy, cw[0]) + 2
yy -= image("final_chart1_demand_curve_memo.png", cx[0], yy, cw[0]) + 8
yy -= heading(f"Where the ₹1,000 SAM sits: {p0('S4S5_share_SAM_1000_pct')}% in two segments", cx[0], yy, cw[0]) + 2
yy -= image("final_chart3_sam_by_segment_memo.png", cx[0], yy, cw[0])
col1_bottom = yy
# Column 2: price table, scenarios chart
yy = top; yy -= heading("EMI price-sensitivity table (crore households)", cx[1], yy, cw[1]) + 3
cell = ParagraphStyle("c", fontName="DVB", fontSize=5.9, leading=7, textColor=colors.white, alignment=1)
data = [[Paragraph(h.replace("\n", "<br/>"), cell) for h in TABLE_HEAD]] + TABLE
t = Table(data, colWidths=[36, 32, 36, 34, 34, 36, 54])
sty = [("FONT", (0, 1), (-1, -1), "DV", 6.8), ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
       ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
       ("LINEBELOW", (0, 1), (-1, -1), 0.3, RULE), ("BACKGROUND", (2, 1), (2, -1), colors.HexColor("#fde7dc"))]
for i, r in enumerate(TABLE, 1):
    if r[0] in ("₹1,000", "₹2,000"):
        sty += [("FONT", (0, i), (-1, i), "DVB", 6.8)]
t.setStyle(TableStyle(sty)); tw_, th_ = t.wrap(cw[1], 400); t.drawOn(pdf, cx[1], yy - th_); yy -= th_ + 2
yy -= para("Central: broad essentials list, EMI ≤ free cash. Stress: EMI ≤ 50% of free cash. Upper: narrow list (food, fuel, rent, "
           f"education, health). SOM: one large lender ({F['SOM_high_1000']:.2f} cr). Pool = SAM × EMI × 12, central case; not a loan book.",
           cx[1], yy, cw[1], size=5.9, color=MUTED) + 7
yy -= heading("Assumptions matter far more than sampling error (SAM)", cx[1], yy, cw[1]) + 2
yy -= image("final_chart2_scenarios_memo.png", cx[1], yy, cw[1])
col2_bottom = yy
# Column 3: takeaways and risks
yy = top; yy -= heading("Key takeaways", cx[2], yy, cw[2]) + 2
for b, txt in TAKEAWAYS:
    yy -= para(f"<b>{b}</b> {txt}", cx[2], yy, cw[2], size=7.2, lead=8.8) + 3.6
yy -= 3; yy -= heading("Risks and caveats", cx[2], yy, cw[2]) + 2
for txt in RISKS:
    yy -= para(f"• {txt}", cx[2], yy, cw[2], size=6.8, lead=8.2, color=INK) + 2.4
col3_bottom = yy

# Footer
fy = min(col1_bottom, col2_bottom, col3_bottom) - 6
pdf.setStrokeColor(RULE); pdf.setLineWidth(0.5); pdf.line(M, fy, W - M, fy)
fy -= 3; fy -= para(METHOD, M, fy, W - 2 * M, size=5.6, color=MUTED) + 1.5
fy -= para(SOURCES, M, fy, W - 2 * M, size=5.6, color=MUTED)
pdf.showPage(); pdf.save()
print(f"memo PDF written; lowest point of content {fy:.0f} pt above page bottom (must be > 0)")

# ------------------------------------------------------------------ Markdown version (same text)
md = [f"*{SECTION.title()} · {DATE}*", "", f"# {HEADLINE}", "", f"_{SUB}_", "",
      "| " + " | ".join(lab for _, lab, _ in KPIS) + " |", "|" + "---|" * len(KPIS),
      "| " + " | ".join(f"**{big}**: {note}" for big, _, note in KPIS) + " |", "",
      "![Who can afford each EMI](final_chart1_demand_curve.png)", "", "## Key takeaways", ""]
md += [f"- **{b}** {txt}" for b, txt in TAKEAWAYS]
md += ["", "## EMI price-sensitivity table (crore households)", "",
       "| " + " | ".join(h.replace("\n", " ") for h in TABLE_HEAD) + " |", "|" + "---|" * len(TABLE_HEAD)]
md += ["| " + " | ".join(r) + " |" for r in TABLE]
md += ["", "Central: broad essentials list, EMI ≤ free cash. Stress: EMI ≤ 50% of free cash. Upper: narrow list. "
       f"SOM: one large lender ({F['SOM_high_1000']:.2f} crore). Pool = SAM × EMI × 12, central case; not a loan book.", "",
       "![Scenarios](final_chart2_scenarios.png)", "", "![SAM by segment](final_chart3_sam_by_segment.png)", "",
       "![Repayment pool](final_chart4_repayment_pool.png)", "", "## Risks and caveats", ""]
md += [f"- {r}" for r in RISKS]
md += ["", METHOD, "", SOURCES, ""]
(OUT / "memo_one_page.md").write_text("\n".join(md), encoding="utf-8")
print("memo Markdown written")

# ------------------------------------------------------------------ number trace + automatic "no invented numbers" scan
with open(OUT / "memo_number_trace.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["fact", "value", "source"])
    for k in F: w.writerow([k, F[k], F.src[k]])

def renderings(v):
    out = set()
    for d in (0, 1, 2):
        for x in (v, v / 1e3, v / 1e5):
            out |= {f"{x:.{d}f}", f"{x:,.{d}f}", ind(x, d)}
    return out
known = set()
for v in F.values():
    if isinstance(v, (int, float)): known |= renderings(float(v))
# Numbers that are labels, not results: EMI levels, years, survey facts carried from docs/04 (validation within 0.2%)
labels = {"500", "750", "1,000", "1,500", "2,000", "2,500", "3,000", "4,000", "5,000", "2023", "24", "2024", "2025", "2026", "2022",
          "27", "30", "25", "20", "12", "6", "50", "100", "0.2", "2,61,953", "1", "2", "3", "4", "5", "S1", "S2", "S3", "S4", "S5", "S6",
          "FY25", "11.90", "2.87", "11.17", "1.19"}
text = " ".join([HEADLINE, SUB] + [" ".join(k) for k in KPIS] + [" ".join(t) for t in TAKEAWAYS] + RISKS + [METHOD, SOURCES]
                + [" ".join(r) for r in TABLE])
tokens = re.findall(r"\d+(?:,\d+)*(?:\.\d+)?", text)
unmatched = sorted({t for t in tokens if t not in known and t not in labels})
print("numbers in memo:", len(tokens), "| not matched to a fact or label:", unmatched if unmatched else "none")
