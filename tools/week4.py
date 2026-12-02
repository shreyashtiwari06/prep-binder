from common import *  # run from the tools/ folder
import os
def q(t): return f"<i>Interview Q: “{t}”</i>"

days = [
("Day 1", "Wed, Dec 2", "", [
 ("Recall", "<b>DSA from scratch (Week 2):</b> Kadane's Algorithm (Maximum Subarray Sum).<br/><b>Week 1 look-back:</b> Single Responsibility Principle · Kafka Day 1: sync vs async communication · SQL Day 1: DELETE vs TRUNCATE vs DROP"),
 ("DSA", "3 Sum"),
 ("LLD", "<b>Abstract Factory.</b> Creating families of related objects; how it differs from Factory Method.<br/>Practice: a UI kit with Light and Dark themes (Button, Checkbox).<br/>"+q("Factory Method vs Abstract Factory: what's the difference?")),
 ("Kafka", "<b>Day 9: Consumer groups and rebalancing.</b> How partitions are shared; more consumers than partitions; what triggers a rebalance.<br/>"+q("You have 3 partitions and 5 consumers in one group. What happens?")),
 ("SQL", "<b>Day 9: UNION vs UNION ALL.</b> Removing duplicates vs keeping them; column rules; performance.<br/>Practice: 1789 Primary Department for Each Employee.<br/>"+q("Why is UNION ALL usually faster than UNION?"))]),
("Day 2", "Thu, Dec 3", "", [
 ("Recall", "<b>DSA from scratch (Week 2):</b> Next Permutation.<br/><b>Week 1 look-back:</b> Open/Closed Principle · Kafka Day 2: tight coupling and decoupling · SQL Day 2: WHERE and NULL handling"),
 ("DSA", "4 Sum"),
 ("LLD", "<b>Builder.</b> Building objects with many optional fields step by step; immutable results.<br/>Practice: a Pizza or HttpRequest builder.<br/>"+q("When would you choose Builder over a constructor?")),
 ("Kafka", "<b>Day 10: Replication.</b> Leader and followers, replication factor, ISR, high watermark, what happens when a broker dies.<br/>"+q("How does Kafka avoid losing data when a broker fails?")),
 ("SQL", "<b>Day 10: CASE WHEN and conditional aggregation.</b> Labels, buckets, and counting by condition in one query.<br/>Practice: 1934 Confirmation Rate.<br/>"+q("Count paid and unpaid orders per customer in one query."))]),
("Day 3", "Fri, Dec 4", "", [
 ("Recall", "<b>DSA from scratch (Week 2):</b> Rearrange Array Elements by Sign.<br/><b>Week 1 look-back:</b> Liskov Substitution Principle · Kafka Day 3: event-driven architecture · SQL Day 3: GROUP BY and HAVING"),
 ("DSA", "Largest Subarray with 0 Sum"),
 ("LLD", "<b>Prototype.</b> Creating new objects by copying an existing one; shallow vs deep copy.<br/>Practice: clone a document template with nested sections.<br/>"+q("What's the difference between a shallow and a deep copy?")),
 ("Kafka", "<b>Day 11: Producer acks, retries and the idempotent producer.</b> acks=0/1/all with min.insync.replicas; retries and ordering; how idempotence stops duplicates.<br/>"+q("What does acks=all actually guarantee?")),
 ("SQL", "<b>Day 11: Window functions I.</b> ROW_NUMBER, RANK, DENSE_RANK; PARTITION BY vs GROUP BY.<br/>Practice: 178 Rank Scores.<br/>"+q("What's the difference between RANK and DENSE_RANK?"))]),
("Day 4", "Sat, Dec 5", "Last day of the week",
 [("Recall", "<b>DSA from scratch (Week 2):</b> Longest Consecutive Sequence.<br/><b>Week 1 look-back:</b> Interface Segregation Principle · Kafka Day 4: what Kafka is (event log, retention, replay) · SQL Day 4: INNER vs LEFT JOIN"),
 ("DSA", "Count Subarrays with XOR K"),
 ("Revision", "<b>Weekly revision (30 min):</b> redo any of this week's problems you couldn't recall, skim the one-line insights, and ask Claude for a quiz on this week's LLD, Kafka and SQL."),
 ("LLD", "<b>Adapter</b> (first structural pattern). Making incompatible interfaces work together.<br/>Practice: adapt a third-party payment SDK to your PaymentMethod interface.<br/>"+q("Adapter vs Facade: when would you use each?")),
 ("Kafka", "<b>Day 12: Delivery semantics.</b> At-most-once, at-least-once, exactly-once; where duplicates and losses come from.<br/>"+q("How would you get exactly-once processing end to end?")),
 ("SQL", "<b>Day 12: Window functions II.</b> LAG, LEAD and running totals.<br/>Practice: 180 Consecutive Numbers.<br/>"+q("Find users who logged in on consecutive days."))]),
]

def card(d):
    name, date, tag, rows = d
    extra = f"   <font size='9' color='#F6C89F'>{tag}</font>" if tag else ""
    hdr = Table([[Paragraph(f"{name}  <font color='#F6C89F'>|</font>  {date}{extra}", ParagraphStyle("dh", fontName="DVB", fontSize=12, leading=15, textColor=colors.white))]], colWidths=[W])
    hdr.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    t = Table([[Paragraph(k, lab), Paragraph(v, body)] for k, v in rows], colWidths=[22*mm, W-22*mm])
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE), ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("BACKGROUND", (0, 0), (0, -1), LIGHT)]
    for i, (k, _) in enumerate(rows):
        if k == "Revision": st.append(("BACKGROUND", (1, i), (1, i), WARM))
    t.setStyle(TableStyle(st)); return KeepTogether([hdr, t, Spacer(1, 9)])

s = [Paragraph("Interview Prep · Week 4", title),
     Paragraph("Dec 2 – Dec 6  ·  DSA (A2Z arrays) · LLD (creational patterns + Adapter) · Kafka Days 9–12 · SQL Days 9–12 · API concepts", sub), Spacer(1, 8),
     box("<b>Fresh start:</b> Week 3 stopped after Day 3, so this week picks up from Week 3's Day 4 topics. Week 4 runs <b>Wednesday to Saturday</b> (4 study days), with both Weekend 2 API sessions on Sunday.", bg=WARM, bar=ACC), Spacer(1, 6),
     table([["Block", "Time"],
            ["Recall: <b>1 Week 2 DSA problem from scratch</b> (20 min) + a quick look back at one <b>Week 1</b> LLD, Kafka and SQL topic (10 min)", "30 min"],
            ["DSA: <b>1 new A2Z problem</b> (2 if they're easy)", "45 min"],
            ["LLD topic", "25 min"],
            ["Kafka: one topic in depth", "30 min"],
            ["SQL: 1 concept + 1 problem", "10 min"]], [W-35*mm, 35*mm]), Spacer(1, 4),
     Paragraph("<i>About 2 hrs 20 min a day. Saturday adds 30 min of weekly revision. Mystery Pattern problems are dropped, so DSA stays focused: one new problem done properly, plus one old problem rebuilt from memory. The look-back goes through Week 1 in order (Day 1 on Wednesday, Day 2 on Thursday, and so on) instead of repeating yesterday.</i>", small), Spacer(1, 6),
     box("<b>This week's focus:</b> finish the A2Z sum and prefix-sum problems (3 Sum, 4 Sum, 0-sum subarray, XOR K); close out the creational patterns and start structural ones with Adapter; Kafka moves from consumer groups and replication to producer guarantees and delivery semantics; SQL starts window functions. Notes PDFs for Kafka and SQL are on the site for Days 9 and 10 already; Days 11 and 12 appear when you ask for them.", bg=LIGHT, bar=NAVY), Spacer(1, 10)]
for d in days: s.append(card(d))

wk = [("Part 1: API design (45 min)", "Resource naming, nested resources, versioning, pagination (offset vs cursor), filtering and sorting.<br/>"+q("When would you use cursor-based pagination over offset?")),
      ("Part 2: Request handling (45 min)", "Validation (Pydantic / Bean Validation), consistent error responses, DTOs vs entities, how a request flows through FastAPI and Spring Boot.<br/>"+q("Why shouldn't you return database entities directly from an API?")),
      ("Note", "These are the Weekend 2 API topics we hadn't started. Take a break between the two parts. If the week left any backlog, clear that first and move Part 2 to next weekend.")]
hdr = Table([[Paragraph("Sun, Dec 6  ·  API Concepts (Weekend 2 topics, about 1.5 hrs)", ParagraphStyle("dh2", fontName="DVB", fontSize=12, leading=15, textColor=colors.white))]], colWidths=[W])
hdr.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ACC), ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
wt = Table([[Paragraph(k, lab), Paragraph(v, body)] for k, v in wk], colWidths=[36*mm, W-36*mm])
wt.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE), ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("BACKGROUND", (0, 0), (0, -1), LIGHT)]))
s.append(KeepTogether([hdr, wt, Spacer(1, 8),
    box("<b>Recall-from-scratch rule:</b> set a 20-minute timer, write the solution without looking at old code or the video, then compare. If you get stuck, note where, and that problem goes on Saturday's revision list.", bg=WARM, bar=ACC)]))

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Interview_Prep_Week4_Dec2-6.pdf")
build(out, "Interview Prep · Week 4 (Dec 2 – Dec 6)", s)
print(preview(out, "/tmp/w4"))
