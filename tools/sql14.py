from common import *  # run from the tools/ folder
import os

def d_iterations():
    d = Drawing(DW, 160)
    txt(d, DW/2, 148, "How WITH RECURSIVE runs: the anchor once, then the recursive part again and again on the rows just produced", 7.6, NAVY, font="DVB")
    boxes = [("Anchor", "SELECT the CEO\n(manager_id IS NULL)", "1 row", WARM, ACC),
             ("Round 1", "join employees whose\nmanager is in round 0", "3 rows", BLUEL, NAVY),
             ("Round 2", "join employees whose\nmanager is in round 1", "4 rows", BLUEL, NAVY),
             ("Round 3", "no one reports to\nround-2 people", "0 rows: STOP", GREENL, GREEN)]
    w = 104; g = (DW-4*w)/3
    for i, (h, body_, n, f, c) in enumerate(boxes):
        x = i*(w+g)
        dbox(d, x, 66, w, 58, h+"\n"+body_, f, c, fs=7.1, tc=c)
        txt(d, x+w/2, 52, n, 7.4, c, font="DVB")
        if i < 3: arrow(d, x+w, 95, x+w+g, 95, GREY, w=1, head=4)
    txt(d, DW/2, 28, "Result = UNION ALL of every round. The query ends when a round returns no rows,", 7.2, GREY)
    txt(d, DW/2, 16, "so the recursive part MUST eventually return nothing (or you need a depth limit).", 7.2, RED, font="DVB")
    return d

def d_tree():
    d = Drawing(DW, 150)
    nodes = {1: ("Asha (CEO)", 290, 118), 2: ("Ravi (CTO)", 145, 74), 3: ("Meera (CFO)", 290, 74), 4: ("Kabir (HR)", 420, 74),
             5: ("Neha", 98, 28), 6: ("Arjun", 192, 28), 7: ("Isha", 290, 28), 8: ("Dev", 420, 28)}
    edges = [(1, 2), (1, 3), (1, 4), (2, 5), (2, 6), (3, 7), (4, 8)]
    for a, b in edges:
        d.add(Line(nodes[a][1], nodes[a][2], nodes[b][1], nodes[b][2]+24, strokeColor=GREY, strokeWidth=0.8))
    lvl = {1: 0, 2: 1, 3: 1, 4: 1, 5: 2, 6: 2, 7: 2, 8: 2}
    col = {0: (WARM, ACC), 1: (BLUEL, NAVY), 2: (GREENL, GREEN)}
    for k, (n, x, y) in nodes.items():
        f, c = col[lvl[k]]
        dbox(d, x-44, y, 88, 24, f"{n}  [{k}]", f, c, fs=7, tc=c)
    txt(d, 8, 122, "level 0", 7, ACC, anchor="start", font="DVB")
    txt(d, 8, 78, "level 1", 7, NAVY, anchor="start", font="DVB")
    txt(d, 8, 32, "level 2", 7, GREEN, anchor="start", font="DVB")
    txt(d, 270, 8, "employees(id, name, manager_id): each row points to its manager. [n] = id", 7, GREY)
    return d

s = [Paragraph("SQL Day 14", title),
     Paragraph("Recursive CTEs  ·  Hierarchies (org charts, categories)  ·  Generating series  ·  Stopping and cycles  ·  PostgreSQL and MySQL", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> query data that points to itself, like an employee's manager, a category's parent or a comment's reply, to any depth. "
         "A normal JOIN goes one level; a <b>recursive CTE</b> keeps joining until there's nothing left. "
         "You'll also use it to generate a list of dates, which fixes the “missing days” problem from Day 12. Builds on Day 13 (CTEs).", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [Paragraph("1. The shape of a recursive CTE", h1n),
      code("WITH RECURSIVE cte_name AS (\n    -- 1) anchor: the starting rows, runs once\n    SELECT ...\n\n    UNION ALL\n\n    -- 2) recursive part: refers to cte_name, runs on the rows from the previous round\n    SELECT ...\n    FROM some_table\n    JOIN cte_name ON ...\n)\nSELECT * FROM cte_name;"), Spacer(1, 4),
      KeepTogether([frame(d_iterations()), Paragraph("Figure 1: Each round only sees the rows produced by the round before it.", cap)])]

s += [KeepTogether([Paragraph("2. Example: the whole org chart with levels", h1),
       frame(d_tree()), Paragraph("Figure 2: The sample data.", cap)]), Spacer(1, 3),
      KeepTogether([
       code("WITH RECURSIVE org AS (\n    SELECT id, name, manager_id, 0 AS level,\n           CAST(name AS VARCHAR(1000)) AS path\n    FROM employees\n    WHERE manager_id IS NULL                      -- anchor: the CEO\n\n    UNION ALL\n\n"
            "    SELECT e.id, e.name, e.manager_id, o.level + 1,\n           CAST(CONCAT(o.path, ' > ', e.name) AS VARCHAR(1000))\n    FROM employees e\n    JOIN org o ON e.manager_id = o.id            -- children of last round\n)\nSELECT level, name, path\nFROM org\nORDER BY path;")]), Spacer(1, 3),
      table([["level", "name", "path"],
             ["0", "Asha (CEO)", "Asha (CEO)"], ["1", "Kabir (HR)", "Asha (CEO) > Kabir (HR)"], ["2", "Dev", "Asha (CEO) > Kabir (HR) > Dev"],
             ["1", "Meera (CFO)", "Asha (CEO) > Meera (CFO)"], ["2", "Isha", "Asha (CEO) > Meera (CFO) > Isha"], ["1", "Ravi (CTO)", "Asha (CEO) > Ravi (CTO)"], ["…", "…", "…"]],
            [16*mm, 34*mm, W-50*mm]), Spacer(1, 3),
      Paragraph("Ordering by path gives an indented, tree-like listing. The <b>CAST</b> matters: the column's type is fixed by the anchor, so without it the path can be cut short (MySQL truncates or errors; PostgreSQL may complain about type mismatch).", small)]

s += [Paragraph("3. Two more hierarchy questions", h1),
      Paragraph("<b>Everyone under Ravi</b> (the subtree): start the anchor at Ravi instead of the CEO.", body),
      code("WITH RECURSIVE team AS (\n    SELECT id, name FROM employees WHERE id = 2      -- Ravi\n    UNION ALL\n    SELECT e.id, e.name\n    FROM employees e JOIN team t ON e.manager_id = t.id\n)\nSELECT name FROM team WHERE id <> 2;                -- Neha, Arjun"), Spacer(1, 3),
      Paragraph("<b>Isha's chain of managers</b> (walk up instead of down): join on the other column.", body),
      code("WITH RECURSIVE chain AS (\n    SELECT id, name, manager_id FROM employees WHERE id = 7   -- Isha\n    UNION ALL\n    SELECT m.id, m.name, m.manager_id\n    FROM employees m JOIN chain c ON m.id = c.manager_id\n)\nSELECT name FROM chain;                             -- Isha, Meera, Asha"), Spacer(1, 3),
      Paragraph("Same pattern works for product categories (parent_id), threaded comments (reply_to), folder trees, and bill-of-materials (parts made of parts).", small)]

s += [Paragraph("4. Generating a series of dates", h1),
      Paragraph("Day 12's 7-day moving average went wrong when days were missing. Generate every date first, then LEFT JOIN the real data to it.", body), Spacer(1, 3),
      code("-- portable (PostgreSQL and MySQL 8)\nWITH RECURSIVE days AS (\n    SELECT DATE '2026-12-01' AS day\n    UNION ALL\n    SELECT day + INTERVAL '1 day' FROM days        -- MySQL: day + INTERVAL 1 DAY\n    WHERE day < DATE '2026-12-31'\n)\n"
           "SELECT d.day, COALESCE(SUM(o.amount), 0) AS revenue\nFROM days d\nLEFT JOIN orders o ON o.order_date = d.day\nGROUP BY d.day\nORDER BY d.day;"), Spacer(1, 3),
      Paragraph("In PostgreSQL you'd normally just write <b>generate_series(DATE '2026-12-01', DATE '2026-12-31', INTERVAL '1 day')</b>. "
                "Know the recursive version anyway: MySQL has no generate_series, and interviewers like it.", small)]

s += [KeepTogether([Paragraph("5. Making sure it stops", h1n),
      table([["Risk", "What happens", "Protection"],
             ["No end condition", "Generating dates with no WHERE runs forever", "Always have a WHERE in the recursive part that eventually fails"],
             ["A cycle in the data", "A reports to B, B reports to A: the hierarchy never ends", "Track visited ids and stop when you see one again (below)"],
             ["Very deep data", "Thousands of rounds, slow and memory-hungry", "Add a level counter and WHERE level < 20"],
             ["MySQL limit", "Stops with an error after cte_max_recursion_depth (default 1000) rounds", "Raise it only if you're sure: SET SESSION cte_max_recursion_depth = 5000"],
             ["PostgreSQL", "No default limit: a bad query runs until you cancel it", "Your own level limit or cycle check"]],
            [30*mm, (W-30*mm)/2, (W-30*mm)/2])]), Spacer(1, 4),
      code("-- PostgreSQL: carry the visited ids in an array and refuse to revisit\nWITH RECURSIVE org AS (\n    SELECT id, manager_id, ARRAY[id] AS visited\n    FROM employees WHERE manager_id IS NULL\n    UNION ALL\n"
           "    SELECT e.id, e.manager_id, o.visited || e.id\n    FROM employees e JOIN org o ON e.manager_id = o.id\n    WHERE NOT e.id = ANY(o.visited)                 -- stop on a cycle\n)\nSELECT * FROM org;"), Spacer(1, 3),
      Paragraph("PostgreSQL 14+ also has a built-in <b>CYCLE id SET is_cycle USING path</b> clause. In MySQL, carry a comma-separated path string and check it with FIND_IN_SET. "
                "<b>UNION</b> instead of UNION ALL removes duplicate rows each round, which stops some cycles, but it's slower and doesn't help when rows differ (e.g. by level).", small)]

s += [Paragraph("6. PostgreSQL vs MySQL", h1),
      table([["Point", "PostgreSQL", "MySQL 8"],
             ["Keyword", "WITH RECURSIVE", "WITH RECURSIVE"],
             ["Date + 1 day", "day + INTERVAL '1 day' (or day + 1)", "day + INTERVAL 1 DAY"],
             ["Date series shortcut", "generate_series()", "None: use a recursive CTE"],
             ["Depth limit", "None by default", "cte_max_recursion_depth = 1000"],
             ["Cycle helpers", "Arrays, ANY(), CYCLE clause (14+)", "Path string + FIND_IN_SET"],
             ["Column types", "Must match between anchor and recursive part", "Fixed by the anchor; CAST to avoid truncation"]],
            [34*mm, (W-34*mm)/2, (W-34*mm)/2])]

s += [KeepTogether([Paragraph("7. Today's practice: build the org chart yourself", h1n),
      box("<b>Setup:</b> create employees(id, name, manager_id) with the 8 people in Figure 2 (Asha has manager_id NULL).<br/>"
          "<b>Tasks:</b> (a) list everyone with their level, (b) list everyone under Ravi, (c) show Isha's chain up to the CEO, "
          "(d) count how many people are under each manager at any depth (not just direct reports).<br/>"
          "<b>Hint for (d):</b> make each row carry its <i>top-of-chain starting manager</i>: start the anchor from every employee, not just the CEO, walk down, then GROUP BY the starting id. "
          "Then add a cycle (set Asha's manager to Dev) and see what happens with and without the visited-ids check.", bg=WARM, bar=ACC)])]

Q = [("What is a recursive CTE and how does it work?",
      "A CTE that refers to itself. It has an anchor query that runs once and a recursive query, joined with UNION ALL, that runs repeatedly on the rows produced by the previous round. It stops when a round returns no rows. It's used for hierarchies (org charts, categories, threaded comments) and for generating series.",
      "Very common", "“How do you stop it running forever?” (A WHERE that eventually fails, a level limit, or a visited-ids cycle check.)"),
     ("Find all employees under a given manager, at any depth.",
      "Anchor on that manager's id, then repeatedly join employees whose manager_id is in the previous round's ids. Exclude the manager themself in the final SELECT if needed. Add a level column if the depth matters.",
      "Very common", None),
     ("How would you fill missing dates in a daily report?",
      "Generate every date in the range (generate_series in PostgreSQL, a recursive CTE in MySQL), LEFT JOIN the actual data to it, and COALESCE the missing values to 0. Then aggregates and moving averages see every day.",
      "Common", None),
     ("UNION vs UNION ALL in a recursive CTE?",
      "UNION ALL keeps every row and is the normal choice. UNION removes duplicates each round, which can stop simple cycles but costs a sort or hash every round and doesn't help if the repeated rows differ in some column.",
      "Good to know", None),
     ("When would you not use a recursive CTE for a hierarchy?",
      "When the tree is huge and read constantly: then models like a closure table (every ancestor–descendant pair stored), materialized path (‘/1/2/6/’) or nested sets make reads fast at the cost of more work on writes.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("A category-tree API (electronics > phones > Android > budget) suddenly times out and the DB CPU is at 100%. The query is a recursive CTE over categories. What do you suspect and how do you fix it?",
      "Most likely bad data created a cycle (a category made its own ancestor's child), so the CTE never stops; PostgreSQL has no default limit. Cancel the query, find the cycle with a visited-ids check, fix the data, and add both a cycle check and a depth limit to the query. Also prevent it at write time: when changing a parent, reject it if the new parent is in the category's own subtree. Trade-off: the check costs a query on writes, which are rare for categories.", None),
     ("Finance wants a monthly revenue report for the last 12 months, including months with zero sales. Today's GROUP BY simply skips those months.",
      "Generate the 12 month-start dates (generate_series or a recursive CTE), LEFT JOIN the monthly totals to them, and COALESCE to 0. Trade-off: a calendar table (one row per date, built once) is even simpler and reusable across reports, at the cost of maintaining it.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("9. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

s += [KeepTogether([Paragraph("10. Recap", h1n),
    table([["Remember", "In one line"],
           ["Shape", "WITH RECURSIVE: anchor UNION ALL recursive part that joins the CTE"],
           ["Rounds", "Each round sees only the previous round's rows; stops when a round is empty"],
           ["Down the tree", "JOIN employees e ON e.manager_id = cte.id"],
           ["Up the tree", "JOIN employees m ON m.id = cte.manager_id"],
           ["Date series", "Recursive CTE (or generate_series in PostgreSQL) + LEFT JOIN + COALESCE"],
           ["Stopping", "End condition, level limit, visited-ids cycle check"],
           ["MySQL", "Depth limit 1000 by default; CAST string columns in the anchor"],
           ["Big hot trees", "Consider closure table or materialized path"]], [42*mm, W-42*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> from memory, write the recursive CTE that lists everyone under a manager with their level.<br/>"
        "<b>Next: SQL Day 15</b>: date and string functions (DATE_TRUNC, EXTRACT, intervals, string matching).", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day14_Recursive_CTEs.pdf")
build(out, "SQL Day 14 · Recursive CTEs", s)
print(preview(out, "/tmp/s14"))
