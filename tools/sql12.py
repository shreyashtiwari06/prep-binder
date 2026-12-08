from common import *  # run from the tools/ folder
import os

def grid(d, x, y, headers, rows, colw, fills=None, title=None, accent_cols=()):
    rh = 16; n = len(rows); fills = fills or {}
    if title: txt(d, x+sum(colw)/2, y+rh*(n+1)+6, title, 7.8, NAVY, font="DVB")
    cx = x
    for j, h in enumerate(headers):
        d.add(Rect(cx, y+rh*n, colw[j], rh, fillColor=ACC if j in accent_cols else NAVY, strokeColor=colors.white))
        txt(d, cx+colw[j]/2, y+rh*n+5, h, 7, colors.white, font="DVB"); cx += colw[j]
    for i, r in enumerate(rows):
        cx = x; yy = y+rh*(n-1-i)
        for j, c in enumerate(r):
            f = fills.get((i, j), colors.white if i % 2 == 0 else LIGHT)
            d.add(Rect(cx, yy, colw[j], rh, fillColor=f, strokeColor=LINE))
            col = GREY if c == "NULL" else (ACC if j in accent_cols else colors.black)
            txt(d, cx+colw[j]/2, yy+5, str(c), 7, col, font="DVI" if c == "NULL" else ("DVB" if j in accent_cols else "DV")); cx += colw[j]

def d_laglead():
    d = Drawing(DW, 125)
    rows = [["Mon", "100", "NULL", "120"], ["Tue", "120", "100", "90"], ["Wed", "90", "120", "150"], ["Thu", "150", "90", "NULL"]]
    fills = {(0, 1): BLUEL, (1, 2): BLUEL, (2, 1): GREENL, (1, 3): GREENL}
    grid(d, 5, 15, ["day", "amount", "LAG(amount)", "LEAD(amount)"], rows, [45, 55, 80, 80], fills, "ORDER BY day", accent_cols=(2, 3))
    x = 290
    txt(d, x, 92, "LAG looks one row back:", 7.6, NAVY, anchor="start", font="DVB")
    txt(d, x, 80, "Tue's LAG is Mon's amount (blue).", 7.3, GREY, anchor="start")
    txt(d, x, 62, "LEAD looks one row ahead:", 7.6, GREEN, anchor="start", font="DVB")
    txt(d, x, 50, "Tue's LEAD is Wed's amount (green).", 7.3, GREY, anchor="start")
    txt(d, x, 32, "First row has no previous row, last row", 7.3, GREY, anchor="start")
    txt(d, x, 20, "has no next row: both give NULL.", 7.3, GREY, anchor="start")
    return d

def d_frames():
    d = Drawing(DW, 125)
    rows = [["1", "10", "10", "10"], ["2", "20", "30", "60"], ["2", "30", "60", "60"], ["3", "40", "100", "100"]]
    fills = {(1, 3): REDL, (1, 2): GREENL}
    grid(d, 5, 15, ["day", "amount", "ROWS frame", "default (RANGE)"], rows, [40, 50, 75, 90], fills, "SUM(amount) OVER (ORDER BY day ...)", accent_cols=(2, 3))
    x = 280
    txt(d, x, 92, "Two rows share day 2.", 7.6, ACC, anchor="start", font="DVB")
    txt(d, x, 78, "ROWS: adds one row at a time", 7.3, GREY, anchor="start")
    txt(d, x, 66, "(10, 30, 60, 100).", 7.3, GREY, anchor="start")
    txt(d, x, 50, "RANGE (the default with ORDER BY):", 7.3, RED, anchor="start", font="DVB")
    txt(d, x, 38, "treats tied rows as one step, so both", 7.3, GREY, anchor="start")
    txt(d, x, 26, "day-2 rows show 60.", 7.3, GREY, anchor="start")
    return d

s = [Paragraph("SQL Day 12", title),
     Paragraph("Window Functions II  ·  LAG and LEAD  ·  Running Totals  ·  Frames (ROWS vs RANGE)  ·  Moving Averages  ·  FIRST_VALUE / LAST_VALUE", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> Day 11 used windows to <b>rank</b> rows. Today a row looks at its <b>neighbours</b> (the previous or next row) and at a <b>range of rows</b> around it. "
         "That covers day-over-day change, running totals, moving averages and “consecutive” questions, which are very common in interviews and real reporting.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [KeepTogether([Paragraph("1. LAG and LEAD", h1n),
       frame(d_laglead()), Paragraph("Figure 1: LAG and LEAD fetch a value from another row without a self-join.", cap), Spacer(1, 4),
       code("LAG(column, offset, default)  OVER (PARTITION BY ... ORDER BY ...)\nLEAD(column, offset, default) OVER (PARTITION BY ... ORDER BY ...)\n-- offset defaults to 1; default replaces the NULL at the edges")]), Spacer(1, 4),
      Paragraph("<b>Day-over-day change</b>, per store:", body),
      code("SELECT store_id, day, amount,\n       amount - LAG(amount) OVER w AS change,\n       ROUND(100.0 * (amount - LAG(amount) OVER w)\n             / NULLIF(LAG(amount) OVER w, 0), 1) AS pct_change\nFROM daily_sales\nWINDOW w AS (PARTITION BY store_id ORDER BY day);"), Spacer(1, 3),
      Paragraph("Two edge cases: the first row of each store has no previous row, so change is NULL (often what you want). "
                "<b>NULLIF(..., 0)</b> stops a division-by-zero error when the previous day was 0. "
                "The <b>WINDOW w AS (...)</b> clause names a window once and reuses it; both PostgreSQL and MySQL 8 support it.", small)]

s += [Paragraph("2. Running totals", h1),
      Paragraph("An aggregate with <b>ORDER BY</b> inside OVER becomes cumulative: each row gets the total from the start of its partition up to itself.", body), Spacer(1, 3),
      code("SELECT customer_id, order_date, amount,\n       SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_date, order_id\n                         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total\nFROM orders;"), Spacer(1, 3),
      table([["You write", "You get"],
             [M("SUM(amount) OVER ()"), "Grand total on every row"],
             [M("SUM(amount) OVER (PARTITION BY customer_id)"), "Each customer's total on each of their rows"],
             [M("SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_date)"), "Each customer's running total"]],
            [W*0.62, W*0.38])]

s += [KeepTogether([Paragraph("3. Frames: which rows the window covers", h1n),
       Paragraph("A <b>frame</b> limits the rows that SUM, AVG, MIN, MAX, FIRST_VALUE and LAST_VALUE look at. Ranking functions and LAG/LEAD ignore frames.", body), Spacer(1, 3),
       code("ROWS  BETWEEN <start> AND <end>\n-- start/end: UNBOUNDED PRECEDING | n PRECEDING | CURRENT ROW\n--            n FOLLOWING | UNBOUNDED FOLLOWING")]), Spacer(1, 3),
      table([["Frame", "Covers"],
             [M("ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW"), "Start of partition to this row (running total)"],
             [M("ROWS BETWEEN 2 PRECEDING AND CURRENT ROW"), "This row and the 2 before it (3-row moving window)"],
             [M("ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING"), "Previous, current and next row (centred window)"],
             [M("ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING"), "The whole partition"]],
            [W*0.62, W*0.38]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>The default-frame trap.</b> If you write ORDER BY and no frame, the default is <b>RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW</b>. "
                "RANGE treats rows with the same ORDER BY value as one step, so tied rows get the same running total:", body), Spacer(1, 3),
       frame(d_frames()), Paragraph("Figure 2: Same data, different frames. Write ROWS explicitly, or add a unique tie-breaker to ORDER BY.", cap)])]

s += [Paragraph("4. Moving averages, and missing days", h1),
      code("-- 7-day moving average of daily revenue\nSELECT day, revenue,\n       ROUND(AVG(revenue) OVER (ORDER BY day\n                 ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS avg_7d\nFROM daily_revenue;"), Spacer(1, 3),
      table([["Edge case", "What happens", "Fix"],
             ["The first 6 days", "Fewer than 7 rows exist, so the average uses what's there", "Show NULL until 7 rows: CASE WHEN COUNT(*) OVER (same frame) = 7 THEN ... END"],
             ["Missing dates", "ROWS counts <b>rows</b>, not days: a gap makes the window stretch over more than 7 days", "Fill dates first (Day 14: generate_series), or use RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW"],
             ["NULL values", "AVG skips NULLs, so the average is over fewer days", "COALESCE(revenue, 0) if a missing value really means 0"]],
            [28*mm, (W-28*mm)*0.45, (W-28*mm)*0.55]), Spacer(1, 3),
      Paragraph("RANGE with an INTERVAL works on PostgreSQL 11+ and MySQL 8 (written INTERVAL 6 DAY PRECEDING in MySQL).", small)]

s += [Paragraph("5. FIRST_VALUE, LAST_VALUE and NTH_VALUE", h1),
      code("SELECT name, dept, salary,\n       FIRST_VALUE(name) OVER w AS top_earner,\n       LAST_VALUE(name)  OVER w AS lowest_earner\nFROM employees\nWINDOW w AS (PARTITION BY dept ORDER BY salary DESC\n             ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING);"), Spacer(1, 3),
      box("<b>Classic bug:</b> LAST_VALUE without the full frame returns the <b>current row</b>, because the default frame stops at CURRENT ROW. "
          "Either add the full frame as above, or use FIRST_VALUE with the order reversed. NTH_VALUE(name, 2) has the same frame rule.", bg=WARM, bar=ACC)]

s += [Paragraph("6. Pattern: consecutive runs (gaps and islands)", h1),
      Paragraph("“Users who logged in on 3 or more consecutive days” is a favourite. The trick: for consecutive dates, <b>date minus its row number</b> stays the same, so it labels each run.", body), Spacer(1, 3),
      code("WITH d AS (\n    SELECT DISTINCT user_id, login_date FROM logins\n), g AS (\n    SELECT user_id, login_date,\n           login_date - ROW_NUMBER() OVER (PARTITION BY user_id\n                                           ORDER BY login_date)::int AS grp\n    FROM d\n)\nSELECT user_id, MIN(login_date) AS run_start, COUNT(*) AS days\nFROM g\nGROUP BY user_id, grp\nHAVING COUNT(*) >= 3;"), Spacer(1, 3),
      Paragraph("PostgreSQL: date minus an integer gives a date. In MySQL write DATE_SUB(login_date, INTERVAL rn DAY). The DISTINCT matters: two logins on one day would break the run.", small)]

s += [Paragraph("7. PostgreSQL and MySQL notes", h1),
      table([["Point", "Detail"],
             ["Version", "MySQL 8.0+ for all of this (same as Day 11)."],
             ["Default frame", "Same rule in both: with ORDER BY, RANGE ... CURRENT ROW; without ORDER BY, the whole partition."],
             ["IGNORE NULLS", "LAG(x) IGNORE NULLS (skip NULLs to find the last real value) isn't supported in PostgreSQL or MySQL; use a subquery or a running COUNT trick instead."],
             ["Performance", "Each different OVER (...) can mean another sort. Reuse one named WINDOW where you can; an index on (partition column, order column) helps."]],
            [30*mm, W-30*mm])]

s += [KeepTogether([Paragraph("8. Today's practice: LeetCode 180 – Consecutive Numbers", h1n),
      box("<b>Task:</b> a Logs table has id and num. Find every number that appears at least three times in a row (by id). Return each such number once.<br/>"
          "<b>Hint:</b> a row needs to see the rows just before it, so think about section 1 and its offset argument. "
          "Watch two edge cases: the same number can form several runs (so you'll need to return it only once), and don't assume ids have no gaps unless the problem says so. "
          "For a second solution, try the gaps-and-islands trick from section 6.", bg=WARM, bar=ACC)])]

Q = [("What do LAG and LEAD do? Give an example.",
      "They return a value from a previous (LAG) or following (LEAD) row in the window's order, without a self-join. Example: amount - LAG(amount) OVER (PARTITION BY store ORDER BY day) gives each day's change from the day before. The first row gets NULL unless you pass a default.",
      "Very common", "“How would you do it without window functions?” (A self-join on the previous date, or a correlated subquery; slower and messier.)"),
     ("How do you calculate a running total?",
      "SUM(amount) OVER (PARTITION BY customer ORDER BY date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW). PARTITION BY restarts it per customer. Writing ROWS explicitly, or ordering by a unique column, stops tied dates from getting the same total.",
      "Very common", None),
     ("What's the difference between ROWS and RANGE?",
      "ROWS counts physical rows. RANGE works on values of the ORDER BY column, so rows with the same value are treated as one step, and RANGE with an INTERVAL covers a span of dates rather than a number of rows. The default frame with ORDER BY is RANGE, which surprises people when there are ties.",
      "Common", None),
     ("Why does LAST_VALUE return the current row?",
      "Because the default frame ends at CURRENT ROW, so the last row of the frame is the current one. Use ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING, or FIRST_VALUE with the order reversed.",
      "Common", None),
     ("Find users who logged in on 3 consecutive days.",
      "Either compare each login with LAG(login_date, 1) and LAG(login_date, 2) per user, or use gaps and islands: login_date minus ROW_NUMBER() is constant within a run, so group by it and keep groups with COUNT(*) >= 3. De-duplicate same-day logins first.",
      "Common", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("9. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("A finance dashboard shows a running total of payments per day. On days with several payments at the same timestamp, the chart jumps in one big step and the intermediate values are missing. What's going on?",
      "The query uses SUM(amount) OVER (ORDER BY paid_at) with the default RANGE frame, so payments with the same paid_at are treated as one step and all get the same total. Add ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW and a tie-breaker like payment_id in the ORDER BY. If the dashboard only needs one point per timestamp, the RANGE behaviour is actually fine: decide which the business wants.", None),
     ("A 7-day moving average of signups looks too smooth in a month with an outage, when several days have no rows at all. Why?",
      "ROWS BETWEEN 6 PRECEDING AND CURRENT ROW counts rows, so missing days make the window reach further back than 7 days. Generate the full date list and LEFT JOIN signups to it with COALESCE(count, 0), or use RANGE BETWEEN INTERVAL '6 days' PRECEDING. Trade-off: zero-filling treats outage days as real zero-signup days, which may need a note on the chart.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("10. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

s += [KeepTogether([Paragraph("11. Recap", h1n),
    table([["Remember", "In one line"],
           ["LAG / LEAD", "Value from the previous / next row; NULL at the edges unless you give a default"],
           ["Running total", "SUM(...) OVER (PARTITION BY ... ORDER BY ... ROWS ...)"],
           ["Frames", "ROWS BETWEEN start AND end; only aggregates and FIRST/LAST/NTH_VALUE use them"],
           ["Default frame trap", "With ORDER BY it's RANGE: tied rows share a running total"],
           ["Moving average", "ROWS BETWEEN 6 PRECEDING AND CURRENT ROW; watch missing dates"],
           ["LAST_VALUE", "Needs the full frame, or use FIRST_VALUE reversed"],
           ["Gaps and islands", "date minus ROW_NUMBER labels each consecutive run"],
           ["Edge cases", "NULLIF for division by zero; DISTINCT same-day rows; tie-breakers"]], [42*mm, W-42*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> from memory, write a query that shows each day's sales and the change from the previous day, per store.<br/>"
        "<b>Next: SQL Day 13</b>: CTEs (WITH clauses) for readable multi-step queries.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day12_Window_Functions_II.pdf")
build(out, "SQL Day 12 · Window Functions II", s)
print(preview(out, "/tmp/s12"))
