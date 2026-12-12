from common import *  # run from the tools/ folder
import os

def d_trunc():
    d = Drawing(DW, 150)
    txt(d, DW/2, 138, "DATE_TRUNC rounds a timestamp DOWN to the start of a unit", 8, NAVY, font="DVB")
    ts = "2026-12-12 14:37:52"
    dbox(d, 6, 84, 130, 34, ts, WARM, ACC, fs=7.8, tc=ACC, bold=True)
    rows = [("'hour'", "2026-12-12 14:00:00"), ("'day'", "2026-12-12 00:00:00"), ("'week'", "2026-12-07 00:00:00  (Monday)"), ("'month'", "2026-12-01 00:00:00"), ("'year'", "2026-01-01 00:00:00")]
    for i, (u, out) in enumerate(rows):
        y = 112 - i*20
        arrow(d, 136, 101, 180, y+7, GREY, w=0.8, head=3)
        txt(d, 186, y+3, u, 7.4, NAVY, anchor="start", font="DVB")
        txt(d, 236, y+3, out, 7.4, colors.black, anchor="start")
    txt(d, DW/2, 8, "GROUP BY DATE_TRUNC('month', created_at) = one row per month. MySQL has no DATE_TRUNC: use DATE_FORMAT (section 2).", 7, GREY)
    return d

def d_sarg():
    d = Drawing(DW, 150)
    half = DW/2-6
    panels = [("WHERE DATE(created_at) = '2026-12-12'", "function on the column", False,
               ["the index stores created_at values,", "not DATE(created_at) values,", "so the DB computes DATE() for every row", "→ full table scan"]),
              ("WHERE created_at >= '2026-12-12'\n  AND created_at <  '2026-12-13'", "plain range on the column", True,
               ["the index on created_at is sorted,", "so the DB jumps to the first match", "and reads until the end of the range", "→ index range scan"])]
    for k, (q, sub_, ok, lines) in enumerate(panels):
        x0 = k*(half+12)
        d.add(Rect(x0, 4, half, 140, rx=6, ry=6, fillColor=GREENL if ok else REDL, strokeColor=GREEN if ok else RED))
        d.add(Rect(x0+10, 96, half-20, 36, rx=5, ry=5, fillColor=colors.white, strokeColor=GREEN if ok else RED))
        ql = q.split("\n")
        for j, ln in enumerate(ql):
            txt(d, x0+half/2, 117-j*12 if len(ql) > 1 else 111, ln.strip(), 6.9, colors.black, font="DVM")
        txt(d, x0+half/2, 82, sub_, 7.4, GREEN if ok else RED, font="DVB")
        for i, ln in enumerate(lines):
            txt(d, x0+half/2, 64-i*13, ln, 7, GREY if i < 3 else (GREEN if ok else RED), font="DVB" if i == 3 else "DV")
    return d

s = [Paragraph("SQL Day 15", title),
     Paragraph("Date and String Functions  ·  DATE_TRUNC / EXTRACT  ·  Intervals  ·  Time zones  ·  Index-friendly date filters  ·  Text matching  ·  PostgreSQL first, MySQL notes", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> almost every real report groups by day or month, filters a date range, or cleans up text (emails, names, codes). "
         "Today covers the functions you'll use most, the differences between PostgreSQL and MySQL, and two traps interviewers love: "
         "date filters that silently skip the index, and NULLs in string concatenation.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [Paragraph("1. Date and time types", h1n),
      table([["Type", "PostgreSQL", "MySQL", "Use for"],
             ["Date only", "DATE", "DATE", "Birthdays, business dates"],
             ["Date + time, no zone", "TIMESTAMP", "DATETIME", "Local times that never cross zones (rare)"],
             ["Date + time, a moment in time", "TIMESTAMPTZ", "TIMESTAMP (stored as UTC, range ends 2038)", "<b>Events: created_at, paid_at</b>"],
             ["A length of time", "INTERVAL", "(no type; use INTERVAL in expressions)", "“7 days”, “2 hours”"]],
            [34*mm, 30*mm, 50*mm, W-114*mm]), Spacer(1, 3),
      box("<b>Rule of thumb:</b> store moments as UTC (TIMESTAMPTZ in PostgreSQL), and convert to the user's zone (Asia/Kolkata) only when you display or group by local day. "
          "A day in India starts 5½ hours before a day in UTC, so grouping UTC timestamps by day puts late-evening orders on the wrong date.", bg=WARM, bar=ACC)]

s += [Paragraph("2. The everyday date functions", h1),
      table([["Task", "PostgreSQL", "MySQL"],
             ["Now / today", M("NOW(), CURRENT_DATE"), M("NOW(), CURDATE()")],
             ["Start of month (for grouping)", M("DATE_TRUNC('month', ts)"), M("DATE_FORMAT(ts, '%Y-%m-01')")],
             ["Year / month / hour as a number", M("EXTRACT(MONTH FROM ts)"), M("EXTRACT(MONTH FROM ts)") + " or " + M("MONTH(ts)")],
             ["Day of week", M("EXTRACT(DOW FROM ts)") + " (0 = Sunday)", M("DAYOFWEEK(ts)") + " (1 = Sunday)"],
             ["Add / subtract", M("ts + INTERVAL '7 days'"), M("ts + INTERVAL 7 DAY")],
             ["Days between two dates", M("d2 - d1") + " (an integer)", M("DATEDIFF(d2, d1)")],
             ["Age / difference as text", M("AGE(d2, d1)"), M("TIMESTAMPDIFF(MONTH, d1, d2)")],
             ["Format for display", M("TO_CHAR(ts, 'YYYY-MM')"), M("DATE_FORMAT(ts, '%Y-%m')")],
             ["Convert time zone", M("ts AT TIME ZONE 'Asia/Kolkata'"), M("CONVERT_TZ(ts, '+00:00', '+05:30')")]],
            [44*mm, (W-44*mm)/2, (W-44*mm)/2]), Spacer(1, 4),
      KeepTogether([frame(d_trunc()), Paragraph("Figure 1: DATE_TRUNC is how you turn timestamps into buckets for GROUP BY.", cap)]), Spacer(1, 4),
      Paragraph("<b>Example: revenue per month in Indian time</b>", h3),
      code("-- PostgreSQL\nSELECT DATE_TRUNC('month', created_at AT TIME ZONE 'Asia/Kolkata') AS month,\n       SUM(amount) AS revenue\nFROM orders\nGROUP BY 1\nORDER BY 1;\n\n"
           "-- MySQL\nSELECT DATE_FORMAT(CONVERT_TZ(created_at, '+00:00', '+05:30'), '%Y-%m') AS month,\n       SUM(amount) AS revenue\nFROM orders\nGROUP BY month\nORDER BY month;")]

s += [KeepTogether([Paragraph("3. Filter dates the index-friendly way", h1n),
       Paragraph("Wrapping the column in a function means the database can't use an index on that column (the query isn't “sargable”). Compare a <b>range on the raw column</b> instead:", body), Spacer(1, 4),
       frame(d_sarg()), Paragraph("Figure 2: Same result, very different speed on a big table.", cap)]), Spacer(1, 3),
      table([["Instead of", "Write"],
             [M("WHERE DATE(created_at) = '2026-12-12'"), M("WHERE created_at >= '2026-12-12' AND created_at < '2026-12-13'")],
             [M("WHERE EXTRACT(YEAR FROM created_at) = 2026"), M("WHERE created_at >= '2026-01-01' AND created_at < '2027-01-01'")],
             [M("WHERE created_at BETWEEN '2026-12-01' AND '2026-12-31'"), "Same half-open range: BETWEEN on a timestamp misses everything after 00:00 on the 31st"]],
            [W*0.47, W*0.53]), Spacer(1, 3),
      Paragraph("Always use a <b>half-open range</b> (>= start AND &lt; next start). It works for dates and timestamps and never double-counts the boundary.", small)]

s += [Paragraph("4. String functions you'll actually use", h1),
      table([["Task", "PostgreSQL", "MySQL"],
             ["Case", M("LOWER(s), UPPER(s)"), "same"],
             ["Trim spaces", M("TRIM(s), LTRIM, RTRIM"), "same"],
             ["Length in characters", M("LENGTH(s)") + " or " + M("CHAR_LENGTH(s)"), M("CHAR_LENGTH(s)") + " (LENGTH counts bytes!)"],
             ["Part of a string", M("SUBSTRING(s FROM 1 FOR 3)"), M("SUBSTRING(s, 1, 3)")],
             ["Position of a substring", M("POSITION('@' IN s)"), M("LOCATE('@', s)") + " / " + M("INSTR(s, '@')")],
             ["Split and take a part", M("SPLIT_PART(email, '@', 2)"), M("SUBSTRING_INDEX(email, '@', -1)")],
             ["Join strings", M("a || ' ' || b") + ", " + M("CONCAT(a, ' ', b)"), M("CONCAT(a, ' ', b)")],
             ["Join with a separator", M("CONCAT_WS(', ', a, b, c)"), "same"],
             ["Replace", M("REPLACE(s, '-', '')"), "same"],
             ["Pad", M("LPAD(id::text, 6, '0')"), M("LPAD(id, 6, '0')")],
             ["Aggregate into one string", M("STRING_AGG(name, ', ' ORDER BY name)"), M("GROUP_CONCAT(name ORDER BY name SEPARATOR ', ')")]],
            [40*mm, (W-40*mm)/2, (W-40*mm)/2])]

s += [KeepTogether([Paragraph("5. Pattern matching", h1n),
      table([["Need", "PostgreSQL", "MySQL"],
             ["Starts with", M("name LIKE 'Ra%'"), "same"],
             ["Case-insensitive", M("name ILIKE 'ra%'"), M("LIKE") + " is already case-insensitive with the default collation"],
             ["Exactly one character", M("code LIKE 'A_1'"), "same"],
             ["Regular expression", M("email ~ '^[^@]+@[^@]+\\.[a-z]+$'") + " (" + M("~*") + " ignores case)", M("email REGEXP '^[^@]+@[^@]+\\\\.[a-z]+$'")]],
            [34*mm, (W-34*mm)/2, (W-34*mm)/2])]), Spacer(1, 3),
      Paragraph("A pattern that <b>starts</b> with a wildcard (LIKE '%gmail.com') can't use a normal index. For “ends with” searches, store a reversed or extracted column (e.g. email_domain) and index that. "
                "PostgreSQL also offers trigram indexes (pg_trgm) for fast '%text%' search.", small)]

s += [KeepTogether([Paragraph("6. NULL traps in strings and dates", h1n),
      table([["Expression", "PostgreSQL", "MySQL"],
             [M("'Ravi' || NULL"), "NULL", "(|| means OR by default)"],
             [M("CONCAT('Ravi', NULL)"), "'Ravi' (NULLs ignored)", "<b>NULL</b> (any NULL argument → NULL)"],
             [M("CONCAT_WS(' ', 'Ravi', NULL, 'K')"), "'Ravi K'", "'Ravi K' (skips NULLs in both)"],
             [M("LENGTH(NULL)"), "NULL", "NULL"],
             [M("NULL + INTERVAL '1 day'"), "NULL", "NULL"]],
            [58*mm, (W-58*mm)/2, (W-58*mm)/2]), Spacer(1, 3),
      Paragraph("For full names where the middle name may be NULL, use <b>CONCAT_WS(' ', first, middle, last)</b>: it behaves the same in both databases. Otherwise wrap columns in COALESCE(col, '').", small)])]

s += [KeepTogether([Paragraph("7. Practice: LeetCode 1193 – Monthly Transactions I", h1n),
      box("<b>Task:</b> for each month and country, report the number of transactions, the number approved, the total amount, and the approved amount.<br/>"
          "<b>Hint:</b> section 2 gives you the month (it's a DATE column; the expected format is YYYY-MM). For the approved columns, remember conditional aggregation from SQL Day 10 "
          "(SUM with CASE WHEN). Watch the edge case: country can be NULL, and that NULL group must still appear.", bg=WARM, bar=ACC)])]

Q = [("How do you get monthly totals from a timestamp column?",
      "Group by the month bucket: DATE_TRUNC('month', created_at) in PostgreSQL, or DATE_FORMAT(created_at, '%Y-%m') in MySQL, then aggregate. If the business works in Indian time, convert from UTC first, or late-evening orders land in the wrong day or month.",
      "Very common", "“How do you include months with no orders?” (Generate the months and LEFT JOIN, SQL Day 14.)"),
     ("Why is WHERE DATE(created_at) = '2026-12-12' slow, and how do you fix it?",
      "Applying a function to the column stops the database from using the index on created_at, so it scans every row. Use a half-open range on the raw column: created_at >= '2026-12-12' AND created_at < '2026-12-13'. (Or, if you really need the function, an expression index on it.)",
      "Very common", None),
     ("TIMESTAMP vs TIMESTAMPTZ (or DATETIME vs TIMESTAMP in MySQL)?",
      "TIMESTAMPTZ (MySQL TIMESTAMP) represents an exact moment, stored as UTC and converted for each session's time zone. TIMESTAMP (MySQL DATETIME) is a wall-clock value with no zone. For events, use the zone-aware type and keep the server in UTC.",
      "Common", None),
     ("How do you find the email domain with the most users?",
      "Extract the part after the @ (SPLIT_PART(email, '@', 2) in PostgreSQL, SUBSTRING_INDEX(email, '@', -1) in MySQL), lower-case it, GROUP BY it and ORDER BY COUNT(*) DESC LIMIT 1.",
      "Common", None),
     ("What's the difference between CONCAT and || with NULLs?",
      "In PostgreSQL, || returns NULL if any part is NULL, while CONCAT ignores NULLs. In MySQL, CONCAT returns NULL if any argument is NULL, and || is a logical OR by default. CONCAT_WS skips NULLs in both, so it's the safe choice for names.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("The daily sales report shows fewer orders on the 1st of every month than the payment gateway's report, and more on the last day of the previous month. Nothing is lost overall.",
      "Orders are stored in UTC and grouped by UTC day, but the gateway reports in Indian time. Orders between 00:00 and 05:30 IST belong to the next Indian day but fall on the previous UTC day. Convert to Asia/Kolkata before truncating to the day. Trade-off: per-zone reports need the conversion in every query, so a view or a stored local_date column helps.", None),
     ("A support search “find customer by email” takes 4 seconds. The query is WHERE LOWER(email) = LOWER(:input), and there's an index on email.",
      "LOWER(email) can't use the plain index on email. Either store emails already lower-cased (normalise on write, as in the signup scenario) and compare directly, or add an expression index on LOWER(email) (PostgreSQL; a functional index in MySQL 8). Trade-off: normalising on write is simplest but needs a one-time clean-up of existing rows.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("9. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

s += [KeepTogether([Paragraph("10. Recap", h1n),
    table([["Remember", "In one line"],
           ["Store", "Moments in UTC (TIMESTAMPTZ); convert to local only to display or group"],
           ["Buckets", "DATE_TRUNC (PG) / DATE_FORMAT (MySQL) for per-day or per-month"],
           ["Parts", "EXTRACT(YEAR | MONTH | DOW FROM ts)"],
           ["Arithmetic", "ts + INTERVAL '7 days' (PG) / INTERVAL 7 DAY (MySQL); DATEDIFF / d2 − d1"],
           ["Filters", "Half-open ranges on the raw column; no functions on indexed columns"],
           ["Strings", "LOWER/TRIM to normalise; SPLIT_PART / SUBSTRING_INDEX to extract"],
           ["Aggregating text", "STRING_AGG (PG) / GROUP_CONCAT (MySQL)"],
           ["NULL trap", "MySQL CONCAT with any NULL → NULL; CONCAT_WS is safe"]], [42*mm, W-42*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> write monthly revenue in Indian time, for both PostgreSQL and MySQL, from memory.<br/>"
        "<b>Next in SQL:</b> indexes in depth (how B-trees work, composite indexes and column order, reading EXPLAIN).", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day15_Date_and_String_Functions.pdf")
build(out, "SQL Day 15 · Date and String Functions", s)
print(preview(out, "/tmp/s15"))
