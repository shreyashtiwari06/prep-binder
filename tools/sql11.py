from common import *  # run from the tools/ folder
import os

def tbl(d, x, y, headers, rows, colw, title=None, hl=None, bold_cols=()):
    rh = 16
    if title: txt(d, x+sum(colw)/2, y+rh*(len(rows)+1)+6, title, 7.8, NAVY, font="DVB")
    cx = x
    for j, h in enumerate(headers):
        d.add(Rect(cx, y+rh*len(rows), colw[j], rh, fillColor=NAVY if j not in bold_cols else ACC, strokeColor=colors.white))
        txt(d, cx+colw[j]/2, y+rh*len(rows)+5, h, 7, colors.white, font="DVB"); cx += colw[j]
    for i, r in enumerate(rows):
        cx = x; yy = y+rh*(len(rows)-1-i)
        f = (hl or {}).get(i, colors.white if i % 2 == 0 else LIGHT)
        for j, c in enumerate(r):
            d.add(Rect(cx, yy, colw[j], rh, fillColor=f, strokeColor=LINE))
            txt(d, cx+colw[j]/2, yy+5, str(c), 7, ACC if j in bold_cols else colors.black, font="DVB" if j in bold_cols else "DV"); cx += colw[j]

def d_group_vs_window():
    d = Drawing(DW, 170)
    rows = [["Sales", "Asha", "90"], ["Sales", "Ravi", "70"], ["Tech", "Neha", "120"], ["Tech", "Kabir", "100"], ["Tech", "Isha", "100"]]
    hl = {0: BLUEL, 1: BLUEL, 2: GREENL, 3: GREENL, 4: GREENL}
    tbl(d, 5, 20, ["dept", "name", "salary"], rows, [40, 40, 38], "employees", hl=hl)
    # group by
    arrow(d, 128, 90, 205, 122, GREY, w=1, head=5); txt(d, 158, 128, "GROUP BY dept", 7, GREY, font="DVB")
    tbl(d, 210, 100, ["dept", "AVG(salary)"], [["Sales", "80"], ["Tech", "106.7"]], [40, 58], "rows collapse: 2 rows", hl={0: BLUEL, 1: GREENL})
    arrow(d, 128, 50, 205, 38, GREY, w=1, head=5); txt(d, 158, 24, "OVER (PARTITION", 7, GREY, font="DVB"); txt(d, 158, 14, "BY dept)", 7, GREY, font="DVB")
    tbl(d, 210, 5, ["dept", "name", "salary", "dept_avg"], [["Sales", "Asha", "90", "80"], ["Sales", "Ravi", "70", "80"], ["Tech", "Neha", "120", "106.7"]], [40, 38, 36, 44],
        None, hl={0: BLUEL, 1: BLUEL, 2: GREENL}, bold_cols=(3,))
    txt(d, 210+79, 75, "rows kept: all 5 (first 3 shown)", 7.8, NAVY, font="DVB")
    txt(d, 322, 134, "GROUP BY: one row per group.", 7.4, GREY, anchor="start")
    txt(d, 322, 120, "Window: every row stays, and gets", 7.4, GREY, anchor="start")
    txt(d, 322, 108, "a value computed over its group.", 7.4, GREY, anchor="start")
    return d

def d_ranks():
    d = Drawing(DW, 140)
    rows = [["Neha", "120", "1", "1", "1"], ["Kabir", "100", "2", "2", "2"], ["Isha", "100", "3", "2", "2"], ["Asha", "90", "4", "4", "3"], ["Ravi", "70", "5", "5", "4"]]
    hl = {1: WARM, 2: WARM}
    tbl(d, 5, 15, ["name", "salary", "ROW_NUMBER", "RANK", "DENSE_RANK"], rows, [55, 50, 80, 60, 80], "ORDER BY salary DESC", hl=hl)
    x = 5+325+12
    txt(d, x, 100, "Kabir and Isha tie at 100:", 7.6, ACC, anchor="start", font="DVB")
    txt(d, x, 86, "ROW_NUMBER: 2 and 3", 7.4, GREY, anchor="start")
    txt(d, x, 74, "(tie broken arbitrarily)", 7.2, GREY, anchor="start", font="DVI")
    txt(d, x, 60, "RANK: 2, 2, then skips to 4", 7.4, GREY, anchor="start")
    txt(d, x, 46, "DENSE_RANK: 2, 2, then 3", 7.4, GREY, anchor="start")
    txt(d, x, 32, "(no gaps)", 7.2, GREY, anchor="start", font="DVI")
    return d

s = [Paragraph("SQL Day 11", title),
     Paragraph("Window Functions I  ·  OVER and PARTITION BY  ·  ROW_NUMBER vs RANK vs DENSE_RANK  ·  Top-N per Group  ·  De-duplication", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> learn window functions, which compute something across a group of rows <b>without collapsing them</b> the way GROUP BY does (Day 3). "
         "Today covers ranking; Day 12 adds LAG, LEAD and running totals. These come up a lot in interviews: “second-highest salary”, “top 3 per department”, “remove duplicates”.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [KeepTogether([Paragraph("1. GROUP BY vs a window function", h1n),
       frame(d_group_vs_window()), Paragraph("Figure 1: The same department average, computed two ways.", cap), Spacer(1, 4),
       code("-- GROUP BY: one row per department\nSELECT dept, AVG(salary) FROM employees GROUP BY dept;\n\n-- Window: every employee, plus their department's average\nSELECT dept, name, salary,\n       AVG(salary) OVER (PARTITION BY dept) AS dept_avg\nFROM employees;")])]

s += [Paragraph("2. The OVER clause", h1),
      code("function() OVER (\n    PARTITION BY col      -- optional: split rows into groups (like GROUP BY, but rows stay)\n    ORDER BY col          -- order inside each group (needed for ranking)\n)"), Spacer(1, 3),
      table([["Part", "What it does", "If you leave it out"],
             [M("PARTITION BY"), "Restarts the calculation for each group", "The whole result is one group"],
             [M("ORDER BY"), "Order used for ranking (and, on Day 12, running totals)", "Ranking functions have nothing to rank by; use it with them"]],
            [30*mm, (W-30*mm)/2, (W-30*mm)/2]), Spacer(1, 3),
      Paragraph("The ORDER BY inside OVER only decides the ranking. It doesn't sort the final output; add a normal ORDER BY at the end for that.", small)]

s += [KeepTogether([Paragraph("3. ROW_NUMBER, RANK and DENSE_RANK", h1n),
       frame(d_ranks()), Paragraph("Figure 2: The three ranking functions only differ when there are ties.", cap)]), Spacer(1, 4),
      table([["Function", "Ties", "Typical use"],
             [M("ROW_NUMBER()"), "Different numbers; the order among ties is arbitrary", "Pick exactly one row per group (latest order, de-duplication)"],
             [M("RANK()"), "Same number, then a gap (1, 2, 2, 4)", "Competition-style ranking"],
             [M("DENSE_RANK()"), "Same number, no gap (1, 2, 2, 3)", "“Nth highest distinct value”, top N salaries with ties included"]],
            [32*mm, (W-32*mm)/2, (W-32*mm)/2])]

s += [Paragraph("4. You can't filter on a window function in WHERE", h1),
      Paragraph("Window functions are calculated <b>after</b> WHERE, GROUP BY and HAVING, just before the final ORDER BY and LIMIT (Day 3's logical order). "
                "So WHERE can't see them yet. Compute the rank in a subquery or CTE, then filter outside:", body), Spacer(1, 3),
      code("-- Top 2 earners in each department\nWITH ranked AS (\n    SELECT dept, name, salary,\n           DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) AS rnk\n    FROM employees\n)\nSELECT dept, name, salary\nFROM ranked\nWHERE rnk <= 2          -- works here, because rnk is now an ordinary column\nORDER BY dept, rnk;"), Spacer(1, 3),
      Paragraph("Writing WHERE DENSE_RANK() OVER (...) <= 2 directly is an error in both PostgreSQL and MySQL. (Some databases have a QUALIFY clause for this; PostgreSQL and MySQL don't.)", small)]

s += [Paragraph("5. Two patterns worth memorising", h1),
      Paragraph("<b>Latest row per group</b> (each customer's most recent order):", body),
      code("SELECT * FROM (\n    SELECT o.*, ROW_NUMBER() OVER (PARTITION BY customer_id\n                                   ORDER BY created_at DESC, id DESC) AS rn\n    FROM orders o\n) t\nWHERE rn = 1;"), Spacer(1, 3),
      KeepTogether([Paragraph("<b>Remove duplicates, keeping one</b> (PostgreSQL):", body),
      code("DELETE FROM users\nWHERE id IN (\n    SELECT id FROM (\n        SELECT id, ROW_NUMBER() OVER (PARTITION BY email ORDER BY id) AS rn\n        FROM users\n    ) t\n    WHERE rn > 1\n);")]), Spacer(1, 3),
      Paragraph("Note the <b>tie-breaker</b> (id DESC, ORDER BY id): without it, ROW_NUMBER may pick a different row each time you run the query.", small)]

s += [Paragraph("6. PostgreSQL and MySQL notes", h1),
      table([["Point", "Detail"],
             ["MySQL version", "Window functions need <b>MySQL 8.0+</b>. On 5.7 you'd need user variables or correlated subqueries."],
             ["Reserved words", "<b>rank</b> is a reserved word in MySQL 8, so an alias named rank needs backticks (`rank`). PostgreSQL accepts it, but quoting it is safer everywhere."],
             ["Other useful ones", M("NTILE(4)") + " splits rows into 4 buckets (quartiles); " + M("SUM/AVG/COUNT … OVER") + " works the same way as ranking."]],
            [32*mm, W-32*mm])]

s += [KeepTogether([Paragraph("7. Today's practice: LeetCode 178 – Rank Scores", h1n),
      box("<b>Task:</b> rank scores from highest to lowest. Ties get the same rank, and the next rank is the next consecutive number (no gaps). Return score and rank, ordered by score descending.<br/>"
          "<b>Hint:</b> the phrase “no gaps after a tie” tells you which of the three functions to use (section 3). There's no grouping here, so think about whether you need PARTITION BY at all. "
          "On MySQL, watch the column name the answer expects (section 6).", bg=WARM, bar=ACC)])]

Q = [("What's the difference between ROW_NUMBER, RANK and DENSE_RANK?",
      "They only differ on ties. ROW_NUMBER gives every row a different number, breaking ties arbitrarily. RANK gives tied rows the same number and then skips ahead (1, 2, 2, 4). DENSE_RANK gives tied rows the same number with no gap (1, 2, 2, 3). Use ROW_NUMBER to pick exactly one row, DENSE_RANK for “Nth highest distinct value”.",
      "Very common", "“Find the second-highest salary.” (DENSE_RANK() OVER (ORDER BY salary DESC) in a subquery, then rnk = 2; return NULL if there isn't one.)"),
     ("How is a window function different from GROUP BY?",
      "GROUP BY collapses each group into one row. A window function keeps every row and adds a value computed over its partition, so you can show each employee next to their department average or rank them within their department.",
      "Very common", None),
     ("How do you get the top 3 records per group?",
      "Rank inside each group with ROW_NUMBER or DENSE_RANK() OVER (PARTITION BY group ORDER BY value DESC) in a CTE or subquery, then filter rank <= 3 outside. Use DENSE_RANK if ties should all be included, ROW_NUMBER if you want exactly 3.",
      "Very common", None),
     ("Why can't you use a window function in WHERE?",
      "Window functions are evaluated after WHERE, GROUP BY and HAVING, so their values don't exist yet when WHERE runs. You compute them in a subquery or CTE and filter in the outer query.",
      "Common", None),
     ("How would you delete duplicate rows but keep one?",
      "Number the rows within each duplicate group with ROW_NUMBER() OVER (PARTITION BY the columns that define a duplicate ORDER BY id), then delete rows where the number is greater than 1. The ORDER BY decides which copy survives.",
      "Common", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("A report shows each customer's latest order using ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC). Some customers place two orders on the same day, and the report sometimes shows a different one each run. Why, and how do you fix it?",
      "order_date ties, so ROW_NUMBER is free to number the tied rows in any order. Add a tie-breaker that's unique, like ORDER BY order_date DESC, order_id DESC, or use a timestamp instead of a date. The result then stays the same on every run.", None),
     ("Product asks for “the top 3 salaries in each department”. Two people in Tech earn the same third-highest salary. Which ranking function do you use?",
      "Clarify first. If they mean the top 3 salary values, use DENSE_RANK and keep rnk <= 3, which includes both tied people (and may return more than 3 rows). If they need exactly 3 people, use ROW_NUMBER with a tie-breaker. The trade-off is completeness against a fixed row count.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("9. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

s += [KeepTogether([Paragraph("10. Recap", h1n),
    table([["Remember", "In one line"],
           ["Window function", "Calculates over a group of rows but keeps every row"],
           ["OVER (PARTITION BY … ORDER BY …)", "Groups to restart in; order to rank by"],
           ["ROW_NUMBER", "Unique numbers; add a tie-breaker so results are stable"],
           ["RANK / DENSE_RANK", "Ties share a number; RANK leaves gaps, DENSE_RANK doesn't"],
           ["Filtering", "Not in WHERE: rank in a CTE or subquery, filter outside"],
           ["Patterns", "Top N per group, latest row per group, de-duplication"],
           ["MySQL", "8.0+ only; `rank` is a reserved word"]], [56*mm, W-56*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> from memory, write a query for the top 2 salaries per department, and explain which ranking function you chose and why.<br/>"
        "<b>Next: SQL Day 12</b>: window functions II (LAG, LEAD and running totals).", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day11_Window_Functions_I.pdf")
build(out, "SQL Day 11 · Window Functions I", s)
print(preview(out, "/tmp/s11"))
