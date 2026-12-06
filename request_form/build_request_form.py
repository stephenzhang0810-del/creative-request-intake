"""Builds the demo Excel request form for creative-request-intake. Fake data only."""
import sys
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

out = sys.argv[1]
wb = Workbook()
ws = wb.active
ws.title = "Request"
HDR = PatternFill("solid", fgColor="1F3A5F"); HF = Font(bold=True, color="FFFFFF")
INPUT = PatternFill("solid", fgColor="FFF7D6"); RED = PatternFill("solid", fgColor="F8D7DA")
GREEN = PatternFill("solid", fgColor="D4EDDA"); AMBER = PatternFill("solid", fgColor="FFE8B3")
thin = Side(style="thin", color="BBBBBB"); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
for col, w in zip("ABCDEFG", [30, 26, 12, 14, 22, 22, 34]):
    ws.column_dimensions[col].width = w

ws["A1"] = "Ad Mat Request Form (demo: Acme Snack Co.)"; ws["A1"].font = Font(bold=True, size=14)
ws["A2"] = "Status"; ws["A2"].font = Font(bold=True, size=12)
ws["A3"] = "Don't put logins or passwords in this file."; ws["A3"].font = Font(italic=True, color="9C0006")

fields = [  # row, label, demo value, required
    (5, "Requester name", "Luc Tremblay", True),
    (6, "Requester email", "luc.tremblay@acme.example", True),
    (7, "Retailer", "Pinecrest Foods", True),
    (8, "Campaign", "Valentine's", True),
    (9, "Languages (EN / FR / Bilingual)", "Bilingual", True),
    (10, "Size (W x H)", "3 x 4 in", True),
    (11, "Bleed (Y/N)", "Y", True),
    (12, "Max products for this size", 2, True),
    (13, "Template", "New template", True),
    (14, "Template name (if reused)", None, False),
    (15, "Date submitted", date(2026, 1, 2), True),
    (16, "Creative due", date(2026, 1, 26), True),
    (17, "Flyer start", date(2026, 2, 8), True),
    (18, "Flyer end", date(2026, 2, 14), True),
    (19, "Upload format / notes", "Upload to the Pinecrest Foods supplier portal as a print-ready PDF", True),
    (20, "Customer confirmed final (Y/N)", "Y", True),
]
for r, lab, val, req in fields:
    ws.cell(r, 1, lab + (" *" if req else "")).font = Font(bold=req)
    c = ws.cell(r, 2, val)
    c.fill, c.border = INPUT, BOX
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
    if isinstance(val, date):
        c.number_format = "yyyy-mm-dd"
    if req:
        ws.conditional_formatting.add(f"B{r}", FormulaRule(formula=[f'ISBLANK(B{r})'], fill=RED))
# template name required only when a template is reused
ws.conditional_formatting.add("B14", FormulaRule(formula=['AND(LEFT(B13,8)="Approved",ISBLANK(B14))'], fill=RED))

# dropdowns that still accept typed values (error alert off), like the work form
def dd(cells, items):
    v = DataValidation(type="list", formula1='"' + ",".join(items) + '"', allow_blank=True, showErrorMessage=False)
    ws.add_data_validation(v); v.add(cells)
dd("B7", ["Northwind Market", "Harbor Grocers", "Pinecrest Foods"])
dd("B9", ["EN", "FR", "Bilingual"])
dd("B11", ["Y", "N"]); dd("B20", ["Y", "N"])
dd("B13", ["Approved template reused", "New template"])

ws["G15"] = "Lead time (days)"; ws["G15"].font = Font(bold=True)
ws["G16"] = '=IF(OR(B15="",B16=""),"",B16-B15)'
ws["G17"] = '=IF(G16="","",IF(G16<21,"Under 3 weeks: flag to agency","OK"))'
ws.conditional_formatting.add("G17", FormulaRule(formula=['LEFT(G17,5)="Under"'], fill=RED))

# products
P1, P2 = 24, 31
ws.cell(22, 1, "Products").font = Font(bold=True, size=12)
for i, h in enumerate(["Product", "SKU", "Price", "Offer", "EN copy", "FR copy", "Row check"], start=1):
    c = ws.cell(23, i, h); c.fill, c.font = HDR, HF
demo = [("Brand C soda 6 pack", "BEV-3006", "$3.99", "", "", "Un toast a deux"),
        ("Brand A Classic chips 200 g", "SNK-2001", "$3.49", "", "", "Pour la soiree")]
for r in range(P1, P2 + 1):
    for cidx in range(1, 7):
        cell = ws.cell(r, cidx); cell.fill, cell.border = INPUT, BOX
    ws.cell(r, 7, (
        f'=IF(A{r}="","",IF(AND(C{r}="",D{r}=""),"Needs a price or an offer",'
        f'IF(AND(OR($B$9="EN",$B$9="Bilingual"),E{r}=""),"EN copy missing",'
        f'IF(AND(OR($B$9="FR",$B$9="Bilingual"),F{r}=""),"FR copy missing","OK"))))'))
for i, row in enumerate(demo):
    for cidx, v in enumerate(row, start=1):
        ws.cell(P1 + i, cidx, v or None)
ws.conditional_formatting.add(f"G{P1}:G{P2}", FormulaRule(formula=[f'AND(G{P1}<>"",G{P1}<>"OK")'], fill=RED))
ws.conditional_formatting.add(f"G{P1}:G{P2}", FormulaRule(formula=[f'G{P1}="OK"'], fill=GREEN))
ws.cell(P2 + 1, 6, "Products vs limit").font = Font(bold=True)
ws.cell(P2 + 1, 7, f'=IF(COUNTA(A{P1}:A{P2})>B12,"Over limit: "&COUNTA(A{P1}:A{P2})&" listed, max "&B12,COUNTA(A{P1}:A{P2})&" of "&B12)')

# approvals auto-fill
AR = 35
ws.cell(AR - 1, 1, "Approvals (fill themselves)").font = Font(bold=True, size=12)
for i, h in enumerate(["Approver", "Who", "Status"], start=1):
    c = ws.cell(AR, i, h); c.fill, c.font = HDR, HF
approvals = [("Sales (requester)", "=B6"),
             ("Legal", "legal@acme.example"),
             ("Translation", '=IF(OR(B9="FR",B9="Bilingual"),"translation@acme.example","N/A")'),
             ("Brand", '=IF(LEFT(B13,8)="Approved",IF(OR(B14="",B14=B8),"CHECK: name the template","N/A"),"brand@acme.example")')]
for i, (k, f) in enumerate(approvals, start=AR + 1):
    ws.cell(i, 1, k); ws.cell(i, 2, f); s = ws.cell(i, 3, "Pending"); s.fill = INPUT
v = DataValidation(type="list", formula1='"Pending,Approved,Changes requested"', allow_blank=True)
ws.add_data_validation(v); v.add(f"C{AR + 1}:C{AR + 4}")

# status bar: count everything still wrong
req_rows = [r for r, _, _, req in fields if req]
blank_count = "+".join(f'(B{r}="")' for r in req_rows)
issues = (f'({blank_count})'
          f'+(AND(LEFT(B13,8)="Approved",B14=""))'
          f'+COUNTIF(G{P1}:G{P2},"*missing*")+COUNTIF(G{P1}:G{P2},"Needs*")'
          f'+(COUNTA(A{P1}:A{P2})>B12)+(COUNTA(A{P1}:A{P2})=0)')
ws["B2"] = (f'=IF({issues}>0,"NOT READY ("&({issues})&" to fix)",'
            f'IF(B20="Y","READY TO SEND","Complete, not confirmed final"))')
ws["B2"].font = Font(bold=True, size=12)
ws.merge_cells("B2:E2")
ws.conditional_formatting.add("B2", FormulaRule(formula=['LEFT(B2,3)="NOT"'], fill=RED))
ws.conditional_formatting.add("B2", FormulaRule(formula=['B2="READY TO SEND"'], fill=GREEN))
ws.conditional_formatting.add("B2", FormulaRule(formula=['LEFT(B2,8)="Complete"'], fill=AMBER))

# agency brief text built from the form (demo addition)
br = wb.create_sheet("Agency_Brief")
br.column_dimensions["A"].width = 26; br.column_dimensions["B"].width = 110
br["A1"] = "Agency intake text (builds itself from the Request tab)"; br["A1"].font = Font(bold=True, size=13)
br["A3"] = "Intake text"
br["B3"] = (f'=COUNTA(Request!A{P1}:A{P2})&" "&Request!B9&" ad mat for "&Request!B7&", "&Request!B8&" theme. Features "'
            f'&_xlfn.TEXTJOIN(", ",TRUE,Request!A{P1}:A{P2})&" at "&_xlfn.TEXTJOIN(", ",TRUE,Request!C{P1}:C{P2},Request!D{P1}:D{P2})'
            f'&". Flyer runs "&TEXT(Request!B17,"mmm d")&" to "&TEXT(Request!B18,"mmm d")&". Final creative due "&TEXT(Request!B16,"mmm d, yyyy")&"."')
br["B3"].alignment = Alignment(wrap_text=True)
br["A5"] = "Form status"; br["B5"] = "=Request!B2"
br["A6"] = "Note"; br["B6"] = "Only send this to the agency once the status says READY TO SEND."
wb.save(out)
print("saved", out)
