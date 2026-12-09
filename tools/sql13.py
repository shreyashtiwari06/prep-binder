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
            f = fills.get((i, j), fills.get((i, None), colors.white if i % 2 == 0 else LIGHT))
            d.add(Rect(cx, yy, colw[j], rh, fillColor=f, strokeColor=LINE))
            txt(d, cx+colw[j]/2, yy+5, str(c), 7, ACC if j in accent_cols else colors.black, font="DVB" if j in accent_cols else "DV"); cx += colw[j]

def d_pipeline():
    d = Drawing(DW, 150)
    steps = [("orders", "raw table", LIGHT, NAVY),
             ("monthly", "CTE 1: total per\ncustomer per month", BLUEL, NAVY),
             ("ranked", "CTE 2: rank customers\nwithin each month", GREENL, GREEN),
             ("final SELECT", "keep rank ≤ 3", WARM, ACC)]
    w = 100; gap = (DW-10-4*w)/3
    for i, (name, desc, f, c) in enumerate(steps):
        x = 5 + i*(w+gap)
        dbox(d, x, 62, w, 52, name, f, c, fs=8.4, tc=c, bold=True)
        lines = desc.split("\n")
        for k, ln in enumerate(lines):
            txt(d, x+w/2, 44-k*11, ln, 7, GREY)
        if i < 3: arrow(d, x+w, 88, x+w+gap, 88, c, w=1.2, head=5)
    txt(d, DW/2, 132, "WITH monthly AS (...), ranked AS (... FROM monthly) SELECT ... FROM ranked", 7.6, NAVY, font="DVB")
    txt(d, DW/2, 10, "Each CTE is a named step; later steps can read earlier ones. Read top to bottom like a pipeline.", 7.2, GREY)
    return d

def d_dedupe():
    d = Drawing(DW, 142)
    rows = [["u1", "09:00", "Delhi", "2"], ["u1", "11:30", "Noida", "1"], ["u2", "10:15", "Pune", "1"], ["u3", "08:00", "Goa", "3"], ["u3", "08:40", "Goa", "2"], ["u3", "12:05", "Mumbai", "1"]]
    fills = {(1, None): GREENL, (2, None): GREENL, (5, None): GREENL}
    grid(d, 5, 10, ["user_id", "updated_at", "city", "rn"], rows, [55, 65, 65, 40], fills, None, accent_cols=(3,))
    txt(d, DW/2, 130, "rn = ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY updated_at DESC)", 7.6, NAVY, font="DVB")
    x = 255
    txt(d, x, 92, "rn = 1 is each user's newest row (green).", 7.4, GREEN, anchor="start", font="DVB")
    txt(d, x, 76, "Step 1 (CTE): number rows per user,", 7.3, GREY, anchor="start")
    txt(d, x, 64, "newest first.", 7.3, GREY, anchor="start")
    txt(d, x, 48, "Step 2: SELECT ... WHERE rn = 1.", 7.3, GREY, anchor="start")
    txt(d, x, 30, "You can't put a window function in WHERE,", 7.3, RED, anchor="start")
    txt(d, x, 18, "which is exactly why the CTE is needed.", 7.3, RED, anchor="start")
    return d

s = [Paragraph("SQL Day 13", title),
     Paragraph("CTEs (WITH clauses)  ·  Multi-step queries  ·  CTE vs Subquery vs View vs Temp Table  ·  Materialization  ·  Common Patterns", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> write multi-step queries that read top to bottom instead of nesting subqueries three levels deep. "
         "A <b>CTE</b> (Common Table Expression) is a named, temporary result you define with WITH and use in the main query. "
         "It's also the standard way to filter on a window function (Days 11–12), and the base for recursive CTEs tomorrow.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [Paragraph("1. Syntax", h1n),
      code("WITH big_orders AS (\n    SELECT customer_id, amount\n    FROM orders\n    WHERE amount > 5000\n)\nSELECT customer_id, COUNT(*) AS big_order_count\nFROM big_orders\nGROUP BY customer_id;"), Spacer(1, 3),
      Paragraph("Several CTEs are separated by commas, with <b>one</b> WITH at the start. A CTE can read any CTE defined <b>before</b> it. "
                "It exists only for this one statement; the next query can't see it.", body)]

s += [KeepTogether([Paragraph("2. Multi-step example: top 3 customers each month", h1),
       frame(d_pipeline()), Paragraph("Figure 1: Each CTE is one step. The final SELECT reads the last step.", cap), Spacer(1, 3),
       code("WITH monthly AS (\n    SELECT customer_id,\n           DATE_TRUNC('month', order_date) AS month,\n           SUM(amount) AS total\n    FROM orders\n    GROUP BY customer_id, DATE_TRUNC('month', order_date)\n),\n"
            "ranked AS (\n    SELECT *, DENSE_RANK() OVER (PARTITION BY month ORDER BY total DESC) AS rnk\n    FROM monthly\n)\nSELECT month, customer_id, total\nFROM ranked\nWHERE rnk <= 3\nORDER BY month, rnk;")]), Spacer(1, 3),
      Paragraph("MySQL: replace DATE_TRUNC('month', order_date) with DATE_FORMAT(order_date, '%Y-%m-01'). Day 15 covers date functions properly.", small)]

s += [Paragraph("3. CTE vs subquery vs view vs temp table", h1),
      table([["", "Lives for", "Reusable", "Best for"],
             ["<b>Subquery</b>", "Inside one query", "No (repeat it to reuse)", "A small one-off filter or value"],
             ["<b>CTE</b>", "One statement", "Yes, within that statement", "Readable multi-step logic; filtering on window functions; recursion"],
             ["<b>View</b>", "Until dropped (stored definition)", "Yes, across queries", "A shared, named query many reports use"],
             ["<b>Temp table</b>", "The session or transaction", "Yes, across statements", "A big intermediate result reused many times; can be indexed"]],
            [24*mm, 34*mm, 38*mm, W-96*mm]), Spacer(1, 4),
      Paragraph("A CTE is <b>not faster</b> by itself; it's about readability. Performance depends on how the database runs it (next section).", body)]

s += [KeepTogether([Paragraph("4. Does the CTE run once or get merged in?", h1n),
       table([["Database", "What happens"],
              ["PostgreSQL 12+", "A CTE used <b>once</b> (and without side effects) is <b>inlined</b> into the main query, so the planner can push filters into it. A CTE used two or more times is computed once (materialized)."],
              ["PostgreSQL 11 and older", "Every CTE was materialized: an “optimization fence”. Old blog posts saying “CTEs are slow” come from this."],
              ["MySQL 8", "The optimizer either merges the CTE into the outer query or materializes it once into a temporary table, similar to derived tables."]],
             [38*mm, W-38*mm]), Spacer(1, 3),
       code("-- PostgreSQL 12+: you can force the choice\nWITH heavy AS MATERIALIZED (SELECT ...)      -- compute once\nWITH light AS NOT MATERIALIZED (SELECT ...)  -- always inline")]), Spacer(1, 3),
      Paragraph("When to force MATERIALIZED: an expensive CTE that would otherwise be computed again for each reference, or to stop the planner choosing a bad plan. Check with EXPLAIN either way.", small)]

s += [KeepTogether([Paragraph("5. Pattern: keep only the latest row per group", h1n),
       frame(d_dedupe()), Paragraph("Figure 2: Number the rows in a CTE, then filter. This is the most common real-world CTE.", cap), Spacer(1, 3),
       code("WITH numbered AS (\n    SELECT *, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY updated_at DESC) AS rn\n    FROM user_addresses\n)\nSELECT user_id, city, updated_at\nFROM numbered\nWHERE rn = 1;")]), Spacer(1, 3),
      Paragraph("Use ROW_NUMBER for exactly one row per group, even with ties. Use RANK or DENSE_RANK if tied rows should all be kept. "
                "PostgreSQL also has <b>DISTINCT ON (user_id) ... ORDER BY user_id, updated_at DESC</b> as a shortcut.", small)]

s += [Paragraph("6. More patterns", h1),
      Paragraph("<b>Compare rows with an aggregate:</b> employees earning above their department's average.", body),
      code("WITH dept_avg AS (\n    SELECT dept_id, AVG(salary) AS avg_salary\n    FROM employees\n    GROUP BY dept_id\n)\nSELECT e.name, e.salary, d.avg_salary\nFROM employees e\nJOIN dept_avg d ON d.dept_id = e.dept_id\nWHERE e.salary > d.avg_salary;"), Spacer(1, 3),
      Paragraph("<b>Use one CTE twice:</b> this month vs last month in one query.", body),
      code("WITH monthly AS (\n    SELECT DATE_TRUNC('month', order_date) AS month, SUM(amount) AS revenue\n    FROM orders GROUP BY 1\n)\nSELECT cur.month, cur.revenue, prev.revenue AS prev_revenue\nFROM monthly cur\nLEFT JOIN monthly prev ON prev.month = cur.month - INTERVAL '1 month';"), Spacer(1, 3),
      Paragraph("<b>PostgreSQL only: data-modifying CTEs.</b> Move rows in one statement, atomically:", body),
      code("WITH moved AS (\n    DELETE FROM orders WHERE order_date < '2025-01-01'\n    RETURNING *\n)\nINSERT INTO orders_archive SELECT * FROM moved;"), Spacer(1, 3),
      Paragraph("MySQL doesn't support DELETE or UPDATE inside WITH like this.", small)]

s += [Paragraph("7. Edge cases", h1),
      table([["Edge case", "What happens", "What to do"],
             ["ORDER BY inside a CTE", "Not guaranteed to survive into the final result", "Put ORDER BY in the final SELECT"],
             ["Two CTEs with the same name", "Error", "Unique names; descriptive ones (monthly, ranked)"],
             ["Column names", "Taken from the CTE's SELECT; expressions need aliases", "Alias every computed column, or WITH t(col1, col2) AS (...)"],
             ["Expecting it to exist in the next query", "It's gone after the statement", "Use a view or temp table to reuse across queries"],
             ["MySQL version", "CTEs need MySQL 8.0+", "Check SELECT VERSION() on old servers"]],
            [40*mm, (W-40*mm)/2, (W-40*mm)/2])]

s += [KeepTogether([Paragraph("8. Today's practice: LeetCode 185 – Department Top Three Salaries", h1n),
      box("<b>Task:</b> list employees whose salary is in the top three <b>unique</b> salaries of their department, with department name, employee name and salary.<br/>"
          "<b>Hint:</b> it's sections 2 and 5 together: rank inside a CTE, then filter outside it. Think carefully about which ranking function matches “top three unique salaries”: "
          "if two people share the highest salary, does the next salary count as 2nd or 3rd? You'll also need a join to get the department name.", bg=WARM, bar=ACC)])]

Q = [("What is a CTE and why use one?",
      "A named temporary result defined with WITH that exists for one statement. It breaks a complex query into readable steps, lets you reuse a result more than once in the same query, lets you filter on window functions (which can't go in WHERE), and supports recursion.",
      "Very common", "“Is a CTE faster than a subquery?” (Not by itself; in PostgreSQL 12+ a single-use CTE is inlined like a subquery. It's mainly for readability.)"),
     ("How do you get the latest record per user?",
      "In a CTE, add ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY updated_at DESC), then select WHERE rn = 1. In PostgreSQL, DISTINCT ON (user_id) with the matching ORDER BY also works.",
      "Very common", None),
     ("CTE vs temp table: when would you choose each?",
      "A CTE for logic inside one statement, for readability. A temp table when a large intermediate result is reused across several statements, or needs an index, or when you want to inspect it while debugging.",
      "Common", None),
     ("Why can't you use a window function in WHERE?",
      "WHERE runs before window functions are calculated (FROM → WHERE → GROUP BY → HAVING → window functions → SELECT → ORDER BY). So you compute the window value in a CTE or subquery and filter in the outer query.",
      "Common", None),
     ("What does MATERIALIZED do in PostgreSQL?",
      "It forces the CTE to be computed once and stored for the query, instead of being inlined. Useful for an expensive CTE referenced several times; NOT MATERIALIZED forces inlining.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("9. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("A monthly report query is 120 lines with subqueries nested four deep. Nobody wants to touch it, and last month someone changed one subquery and broke the totals. How would you improve it?",
      "Rewrite it as a chain of CTEs, one per business step (filter orders, total per customer, rank, final shape), each with a clear name, so each step can be run and checked on its own. Compare the output with the old query on a few months of data before switching. Trade-off: on old PostgreSQL (before 12) CTEs were always materialized, so check EXPLAIN in case a filter no longer gets pushed down.", None),
     ("The users table has duplicate rows for the same email from an old bug. You need to keep the newest row per email and delete the rest, safely.",
      "Use a CTE with ROW_NUMBER() OVER (PARTITION BY LOWER(email) ORDER BY created_at DESC, id DESC); first SELECT the rows with rn > 1 to check them, then delete those ids inside a transaction (in PostgreSQL the DELETE can use the CTE directly). Then add a UNIQUE index on LOWER(email) so it can't happen again. Trade-off: check whether other tables reference the duplicate ids before deleting.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("10. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

s += [KeepTogether([Paragraph("11. Recap", h1n),
    table([["Remember", "In one line"],
           ["CTE", "WITH name AS (...) : a named step that lives for one statement"],
           ["Chaining", "One WITH, comma-separated CTEs; later ones can read earlier ones"],
           ["Window filter", "Rank or number rows in a CTE, filter outside it"],
           ["Latest per group", "ROW_NUMBER ... ORDER BY time DESC, then WHERE rn = 1"],
           ["Performance", "Readability, not speed; PostgreSQL 12+ inlines single-use CTEs"],
           ["MATERIALIZED", "PostgreSQL: force compute-once (or NOT MATERIALIZED to inline)"],
           ["vs temp table", "Temp table for reuse across statements or when you need an index"],
           ["MySQL", "8.0+; no DELETE/UPDATE inside WITH"]], [42*mm, W-42*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> from memory, write the “latest address per user” query with a CTE.<br/>"
        "<b>Next: SQL Day 14</b>: recursive CTEs for hierarchies and generating series.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day13_CTEs.pdf")
build(out, "SQL Day 13 · CTEs", s)
print(preview(out, "/tmp/s13"))
