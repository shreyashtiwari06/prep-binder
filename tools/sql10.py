from common import *  # run from the tools/ folder
import os

def tbl(d, x, y, headers, rows, colw, title=None, hl=None):
    """Small table drawing. hl: {row_index: (fill, stroke)}"""
    rh = 17
    if title: txt(d, x+sum(colw)/2, y+rh*(len(rows)+1)+6, title, 7.8, NAVY, font="DVB")
    cx = x
    for j, h in enumerate(headers):
        d.add(Rect(cx, y+rh*len(rows), colw[j], rh, fillColor=NAVY, strokeColor=colors.white))
        txt(d, cx+colw[j]/2, y+rh*len(rows)+5.5, h, 7.2, colors.white, font="DVB"); cx += colw[j]
    for i, r in enumerate(rows):
        cx = x; yy = y+rh*(len(rows)-1-i)
        f, st = (hl or {}).get(i, (colors.white if i % 2 == 0 else LIGHT, LINE))
        for j, c in enumerate(r):
            d.add(Rect(cx, yy, colw[j], rh, fillColor=f, strokeColor=LINE))
            txt(d, cx+colw[j]/2, yy+5.5, str(c), 7.2, colors.black if c != "NULL" else GREY, font="DV" if c != "NULL" else "DVI"); cx += colw[j]

def d_case():
    d = Drawing(DW, 150)
    tbl(d, 5, 30, ["id", "amount"], [["1", "250"], ["2", "1200"], ["3", "5000"], ["4", "NULL"]], [30, 55], "orders")
    # CASE box
    bx = 140; bw = 180
    d.add(Rect(bx, 22, bw, 120, rx=6, ry=6, fillColor=WARM, strokeColor=ACC, strokeWidth=1.2))
    txt(d, bx+bw/2, 128, "CASE: checked top to bottom", 7.8, ACC, font="DVB")
    lines = [("WHEN amount >= 5000", "'large'"), ("WHEN amount >= 1000", "'medium'"), ("WHEN amount >= 0", "'small'"), ("ELSE", "'unknown'")]
    for i, (w, t) in enumerate(lines):
        y = 108-i*20
        txt(d, bx+10, y, w, 7.4, colors.black, anchor="start", font="DVM")
        txt(d, bx+bw-10, y, "→ "+t, 7.4, NAVY, anchor="end", font="DVM")
    txt(d, bx+bw/2, 30, "first match wins, the rest are skipped", 7, GREY, font="DVI")
    arrow(d, 92, 70, bx-3, 70, GREY)
    arrow(d, bx+bw+3, 70, 360, 70, GREY)
    tbl(d, 365, 30, ["id", "size"], [["1", "small"], ["2", "medium"], ["3", "large"], ["4", "unknown"]], [30, 72], "result",
        hl={3: (WARM, ACC)})
    txt(d, DW/2, 6, "NULL fails every comparison (Day 2), so row 4 falls through to ELSE. Without ELSE it would get NULL.", 7.2, GREY)
    return d

def d_pivot():
    d = Drawing(DW, 150)
    rows = [["Asha", "paid"], ["Asha", "cancelled"], ["Asha", "paid"], ["Ravi", "paid"], ["Ravi", "pending"], ["Neha", "cancelled"]]
    cols = {"paid": (GREENL, GREEN), "cancelled": (REDL, RED), "pending": (LIGHT, LINE)}
    tbl(d, 5, 20, ["customer", "status"], rows, [55, 62], "orders (one row per order)", hl={i: cols[r[1]] for i, r in enumerate(rows)})
    arrow(d, 128, 75, 178, 75, GREY)
    txt(d, 153, 84, "GROUP BY", 7, GREY, font="DVB"); txt(d, 153, 62, "customer", 7, GREY, font="DVB")
    tbl(d, 185, 48, ["customer", "orders", "paid", "cancelled"], [["Asha", "3", "2", "1"], ["Ravi", "2", "1", "0"], ["Neha", "1", "0", "1"]],
        [58, 44, 40, 58], "result (one row per customer)")
    txt(d, 185+100, 30, "orders = COUNT(*)", 7, GREY, font="DVM")
    txt(d, 185+100, 18, "paid / cancelled = SUM(CASE WHEN status = … THEN 1 ELSE 0 END)", 7, NAVY, font="DVM")
    return d

s = [Paragraph("SQL Day 10", title),
     Paragraph("CASE WHEN  ·  Searched vs Simple CASE  ·  CASE in ORDER BY and GROUP BY  ·  Conditional Aggregation  ·  Pivoting Rows into Columns", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> learn SQL's if/else, and its most useful trick: counting or summing only the rows that match a condition, inside one GROUP BY. "
         "This “conditional aggregation” shows up in a lot of LeetCode and interview questions (rates, percentages, per-status counts).", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [KeepTogether([Paragraph("1. CASE WHEN: if/else for every row", h1n),
       Paragraph("CASE returns a value for each row based on conditions. It's an <b>expression</b>, so it can go anywhere a column or value can.", body), Spacer(1, 4),
       code("SELECT id, amount,\n       CASE\n           WHEN amount >= 5000 THEN 'large'\n           WHEN amount >= 1000 THEN 'medium'\n           WHEN amount >= 0    THEN 'small'\n           ELSE 'unknown'                      -- optional; without it you get NULL\n       END AS size\nFROM orders;"), Spacer(1, 4),
       frame(d_case()), Paragraph("Figure 1: Each row goes through the WHEN branches in order.", cap)]), Spacer(1, 4),
      table([["Rule", "What it means"],
             ["<b>First match wins</b>", "Branches are checked top to bottom and the first TRUE one is used. Put the most specific condition first: if ≥ 1000 came before ≥ 5000, nothing would ever be 'large'."],
             ["<b>ELSE is optional</b>", "No branch matches and no ELSE → the result is NULL."],
             ["<b>One result type</b>", "All branches must return compatible types. In PostgreSQL, mixing 'text' and 0 is an error; MySQL silently converts."],
             ["<b>NULL never matches =</b>", "WHEN col = NULL is never true. Use WHEN col IS NULL (Day 2)."]], [36*mm, W-36*mm])]

s += [Paragraph("2. Searched CASE vs simple CASE", h1),
      table([["", "Searched CASE", "Simple CASE"],
             ["<b>Form</b>", M("CASE WHEN status = 'paid' THEN …"), M("CASE status WHEN 'paid' THEN …")],
             ["<b>Conditions</b>", "Any condition: ranges, AND/OR, IS NULL, other columns", "Only equality against one expression"],
             ["<b>Use when</b>", "Most of the time", "Mapping codes to labels, e.g. 'P' → 'Paid'"]],
            [26*mm, (W-26*mm)/2, (W-26*mm)/2]), Spacer(1, 3),
      Paragraph("A simple CASE can't match NULL either, because it compares with =. Use a searched CASE for NULL checks.", small)]

s += [Paragraph("3. Where else CASE is useful", h1),
      code("-- Custom sort order: urgent tickets first, then by date\nSELECT * FROM tickets\nORDER BY CASE priority WHEN 'urgent' THEN 1 WHEN 'high' THEN 2 ELSE 3 END,\n         created_at;\n\n"
           "-- Group by a derived bucket\nSELECT CASE WHEN age < 25 THEN 'under 25' WHEN age < 40 THEN '25-39' ELSE '40+' END AS band,\n       COUNT(*) AS users\nFROM users\nGROUP BY band;              -- PostgreSQL and MySQL allow the alias here\n\n"
           "-- Conditional update in one statement\nUPDATE products\nSET price = CASE WHEN category = 'books' THEN price * 0.9 ELSE price * 0.95 END;"), Spacer(1, 3),
      Paragraph("Standard SQL doesn't allow a SELECT alias in GROUP BY, so some databases (for example SQL Server) need the whole CASE repeated there, or a subquery.", small)]

s += [KeepTogether([Paragraph("4. Conditional aggregation: the key pattern", h1n),
       Paragraph("Put a CASE <b>inside</b> an aggregate. The CASE turns each row into 1 or 0 (or a value or NULL), and the aggregate adds them up per group. "
                 "One pass over the table gives several counts side by side.", body), Spacer(1, 4),
       code("SELECT customer,\n       COUNT(*)                                              AS orders,\n       SUM(CASE WHEN status = 'paid'      THEN 1 ELSE 0 END) AS paid,\n       SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,\n       SUM(CASE WHEN status = 'paid' THEN amount ELSE 0 END) AS paid_amount\nFROM orders\nGROUP BY customer;")]), Spacer(1, 4),
      KeepTogether([frame(d_pivot()), Paragraph("Figure 2: Rows become columns. This is called pivoting.", cap)]), Spacer(1, 4),
      table([["Pattern", "What it gives", "Watch out"],
             [M("SUM(CASE … THEN 1 ELSE 0 END)"), "Count of matching rows", "Safe and clear"],
             [M("COUNT(CASE … THEN 1 END)"), "Count of matching rows (COUNT skips NULLs)", "Never add ELSE 0: COUNT counts 0 too, so you'd count every row"],
             [M("AVG(CASE … THEN 1.0 ELSE 0 END)"), "Rate: share of rows that match (0 to 1)", "Use 1.0, not 1, to avoid integer results in some databases"],
             [M("SUM(CASE … THEN amount ELSE 0 END)"), "Total of a column for matching rows only", "ELSE 0 so the sum is 0, not NULL, when nothing matches"]],
            [72*mm, (W-72*mm)/2, (W-72*mm)/2]), Spacer(1, 4),
      box("<b>Why not WHERE?</b> WHERE status = 'paid' removes the other rows, so you could only get one count per query. "
          "Conditional aggregation keeps every row and splits them into several columns, which is how you get totals and per-status counts in the same result.", bg=WARM, bar=ACC)]

s += [Paragraph("5. PostgreSQL and MySQL shortcuts", h1),
      table([["Database", "Shortcut", "Same as"],
             ["PostgreSQL", M("COUNT(*) FILTER (WHERE status = 'paid')"), M("COUNT(CASE WHEN status = 'paid' THEN 1 END)")],
             ["PostgreSQL", M("SUM(amount) FILTER (WHERE status = 'paid')"), M("SUM(CASE WHEN … THEN amount END)")],
             ["MySQL", M("SUM(status = 'paid')"), "A comparison is 1 or 0 in MySQL, so SUM counts matches"],
             ["MySQL", M("IF(cond, a, b)"), "A two-branch CASE"]],
            [26*mm, (W-26*mm)/2, (W-26*mm)/2]), Spacer(1, 3),
      Paragraph("FILTER is the cleanest form in PostgreSQL. In interviews, CASE inside the aggregate works on every database, so lead with it and mention FILTER as a bonus.", small)]

s += [Paragraph("6. Rates and percentages without surprises", h1),
      code("-- Share of orders that were cancelled, per customer, as a percentage\nSELECT customer,\n       ROUND(100.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2)\n         AS cancel_pct\nFROM orders\nGROUP BY customer;"), Spacer(1, 4),
      table([["Trap", "What happens", "Fix"],
             ["Integer division", "In PostgreSQL, 1 / 3 = 0, so every rate shows 0", "Multiply by 100.0 or cast with ::numeric first"],
             ["Dividing by zero", "A group with no rows in the denominator errors (PostgreSQL) or gives NULL (MySQL)", "NULLIF(denominator, 0), then COALESCE the result if you need 0"],
             ["Customers with no orders", "An INNER JOIN drops them; with a LEFT JOIN, COUNT(*) counts their empty row as 1", "LEFT JOIN from the full list, COUNT(o.id) instead of COUNT(*), COALESCE for missing rates"]],
            [32*mm, (W-32*mm)/2, (W-32*mm)/2])]

s += [KeepTogether([Paragraph("7. Today's practice: LeetCode 1934 – Confirmation Rate", h1n),
      box("<b>Task:</b> for every user in Signups, find the confirmation rate: confirmed messages divided by total confirmation requests, rounded to 2 decimals. Users with no requests get 0.<br/>"
          "<b>Hint:</b> start from Signups so every user appears, and LEFT JOIN Confirmations (section 6's last trap). The rate is an average of a CASE that gives 1 for 'confirmed' and 0 otherwise (section 4). "
          "Then ask yourself: what does that average become for a user with no requests at all, and how do you turn it into 0?", bg=WARM, bar=ACC)])]

Q = [("How do you count rows that meet different conditions in one query?",
      "Use conditional aggregation: put a CASE inside SUM or COUNT, for example SUM(CASE WHEN status = 'paid' THEN 1 ELSE 0 END), one per condition, with a GROUP BY. That gives several counts side by side in a single pass, instead of separate queries. In PostgreSQL, COUNT(*) FILTER (WHERE …) does the same more readably.",
      "Very common", "“How would you calculate a percentage?” (Divide the conditional count by COUNT(*), multiply by 100.0 to avoid integer division, and ROUND.)"),
     ("What's the difference between a searched CASE and a simple CASE?",
      "A searched CASE has a full condition in each WHEN (ranges, AND/OR, IS NULL), while a simple CASE compares one expression for equality against values. Searched CASE is more flexible; simple CASE is shorter for mapping codes to labels. Neither form of WHEN x = NULL matches NULLs.",
      "Common", None),
     ("What does CASE return if no condition matches and there's no ELSE?",
      "NULL. That matters inside aggregates: SUM and AVG ignore NULLs, and COUNT doesn't count them, so you choose ELSE 0 or no ELSE depending on what you want.",
      "Common", None),
     ("What's wrong with COUNT(CASE WHEN status = 'paid' THEN 1 ELSE 0 END)?",
      "COUNT counts every non-NULL value, and 0 isn't NULL, so it counts all rows. Either drop the ELSE so non-matching rows give NULL, or use SUM instead of COUNT.",
      "Common", None),
     ("How would you pivot rows into columns in SQL?",
      "With conditional aggregation: GROUP BY the row key and add one SUM/MAX(CASE WHEN category = X THEN value END) column per category. Some databases have a PIVOT keyword (SQL Server, Oracle), and PostgreSQL has crosstab in an extension, but conditional aggregation works everywhere.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("A dashboard shows each seller's “cancelled orders,” but the number always equals their total orders. The query uses COUNT(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END). Fix it.",
      "COUNT counts the 0s too, so every row is counted. Change it to SUM(CASE … THEN 1 ELSE 0 END), or keep COUNT and remove ELSE 0, or in PostgreSQL use COUNT(*) FILTER (WHERE status = 'cancelled'). All three are correct; SUM with ELSE 0 is the most readable and also returns 0 instead of NULL for sellers with no cancellations.", None),
     ("Product wants one report with signups, activated users and activation rate per month. Someone wrote three separate queries and joins them by month. How would you simplify it?",
      "One GROUP BY month over the users table: COUNT(*) for signups, SUM(CASE WHEN activated THEN 1 ELSE 0 END) for activations, and ROUND(100.0 * that / COUNT(*), 1) for the rate. It's one scan instead of three, and months can't go missing from a bad join. The trade-off is a longer SELECT, which comments or FILTER (in PostgreSQL) keep readable.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("9. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

s += [KeepTogether([Paragraph("10. Recap", h1n),
    table([["Remember", "In one line"],
           ["CASE WHEN", "Row-by-row if/else; first match wins; no ELSE → NULL"],
           ["Searched vs simple", "Any condition vs equality on one expression"],
           ["NULL", "WHEN col = NULL never matches; use IS NULL"],
           ["Where it goes", "SELECT, ORDER BY (custom sort), GROUP BY (buckets), UPDATE SET"],
           ["Conditional aggregation", "SUM(CASE … THEN 1 ELSE 0 END) per condition, one pass"],
           ["COUNT trap", "COUNT(CASE … ELSE 0 END) counts every row"],
           ["Rates", "AVG(CASE … 1.0 ELSE 0) or 100.0 * count / COUNT(*); watch integer division"],
           ["Shortcuts", "PostgreSQL FILTER (WHERE …); MySQL SUM(cond)"]], [40*mm, W-40*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> write a query that shows, per customer, total orders, paid orders and the paid percentage, from memory, and explain the COUNT … ELSE 0 trap.<br/>"
        "<b>Next: SQL Day 11</b>: window functions I (ROW_NUMBER, RANK, DENSE_RANK).", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day10_CASE_WHEN_Conditional_Aggregation.pdf")
build(out, "SQL Day 10 · CASE WHEN and Conditional Aggregation", s)
print(preview(out, "/tmp/s10"))
