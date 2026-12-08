from common import *  # run from the tools/ folder
import os
def q(t): return f"<i>Interview Q: “{t}”</i>"
def qq(t): return f"<i>“{t}”</i>"

days = [
("Day 1", "Mon, Dec 7", "", [
 ("Recall", "<b>DSA from scratch (Week 2):</b> Rearrange Array Elements by Sign.<br/><b>Week 1 look-back:</b> Liskov Substitution Principle · Kafka Day 3: event-driven architecture · SQL Day 3: GROUP BY and HAVING"),
 ("DSA", "Largest Subarray with 0 Sum"),
 ("LLD", "<b>Prototype.</b> Creating new objects by copying an existing one; shallow vs deep copy.<br/>Practice: clone a document template with nested sections.<br/>"+q("What's the difference between a shallow and a deep copy?")),
 ("Kafka", "<b>Day 11: Producer acks, retries and the idempotent producer.</b> acks=0/1/all with min.insync.replicas; retries and ordering; how idempotence stops duplicates.<br/>"+q("What does acks=all actually guarantee?")),
 ("SQL", "<b>Day 11: Window functions I.</b> ROW_NUMBER, RANK, DENSE_RANK; PARTITION BY vs GROUP BY.<br/>Practice: 178 Rank Scores.<br/>"+q("What's the difference between RANK and DENSE_RANK?"))]),
("Day 2", "Tue, Dec 8", "", [
 ("Recall", "<b>DSA from scratch (Week 2):</b> Longest Consecutive Sequence.<br/><b>Week 1 look-back:</b> Interface Segregation Principle · Kafka Day 4: what Kafka is (event log, retention, replay) · SQL Day 4: INNER JOIN vs LEFT JOIN"),
 ("DSA", "Count Subarrays with XOR K"),
 ("LLD", "<b>Adapter (first structural pattern).</b> Making incompatible interfaces work together; object vs class adapter.<br/>Practice: adapt a third-party payment SDK to your PaymentMethod interface.<br/>"+q("Adapter vs Facade: what's the difference?")),
 ("Kafka", "<b>Day 12: Delivery semantics.</b> At-most-once, at-least-once, exactly-once; where commits and acks decide which one you get.<br/>"+q("Can Kafka really give exactly-once delivery? Where does it stop?")),
 ("SQL", "<b>Day 12: Window functions II.</b> LAG, LEAD, running totals and moving averages with frames.<br/>Practice: 180 Consecutive Numbers.<br/>"+q("How would you find each day's change from the previous day?"))]),
("Day 3", "Wed, Dec 9", "", [
 ("Recall", "<b>DSA from scratch (Week 2):</b> Majority Element (Moore's Voting).<br/><b>Week 1 look-back:</b> Dependency Inversion and Dependency Injection · Kafka Day 5: messages in depth (serialization, schemas, keys) · SQL Day 5: SELF JOIN"),
 ("DSA", "Merge Overlapping Intervals"),
 ("LLD", "<b>Decorator.</b> Adding behaviour by wrapping an object instead of subclassing.<br/>Practice: coffee with add-ons, or a logging/caching wrapper around a service.<br/>"+q("Why use Decorator instead of inheritance?")),
 ("Kafka", "<b>Day 13: Retention, log compaction, ZooKeeper vs KRaft.</b> Time/size retention, compacted topics, what ZooKeeper did, why it was removed, the Raft controller quorum.<br/>"+q("When would you use a compacted topic?")),
 ("SQL", "<b>Day 13: CTEs.</b> WITH clauses for readable multi-step queries; CTE vs subquery.<br/>Practice: 185 Department Top Three Salaries.<br/>"+q("When is a CTE better than a subquery?"))]),
("Day 4", "Thu, Dec 10", "", [
 ("Recall", "<b>DSA from scratch (Week 2):</b> Print the Max-Sum Subarray (Kadane's with indices).<br/><b>Look-back moves to Week 2 topics:</b> DRY, KISS, YAGNI and Law of Demeter · Kafka Day 6: core architecture · SQL Day 6: CROSS JOIN and anti-joins"),
 ("DSA", "Merge Two Sorted Arrays Without Extra Space"),
 ("LLD", "<b>Facade.</b> One simple entry point over a complex subsystem.<br/>Practice: an OrderFacade over inventory, payment and shipping.<br/>"+q("How does a Facade help testing and coupling?")),
 ("Kafka", "<b>Day 14: Hands-on, Kafka in Docker + CLI.</b> Run a broker, create topics, produce and consume from the command line, describe consumer groups.<br/>"+q("How do you check consumer lag from the CLI?")),
 ("SQL", "<b>Day 14: Recursive CTEs.</b> Walking hierarchies (manager chains, categories) and generating series.<br/>Practice: build an org chart from an employees table (your own data).<br/>"+q("How do you stop a recursive CTE from looping forever?"))]),
("Day 5", "Fri, Dec 11", "Last day of the week", [
 ("Recall", "<b>DSA from scratch (Week 2):</b> Best Time to Buy and Sell Stock.<br/><b>Look-back (Week 2 topics):</b> Singleton pattern · Kafka Day 7: partitions in depth · SQL Day 7: subqueries"),
 ("DSA", "Find the Repeating and Missing Number"),
 ("Revision", "<b>Weekly revision (30 min):</b> redo this week's problems you couldn't recall, skim the one-line insights, and ask Claude for a quiz on this week's LLD, Kafka and SQL."),
 ("LLD", "<b>Proxy.</b> A stand-in that controls access: lazy loading, caching, access checks.<br/>Practice: a lazy-loading image proxy or a rate-limited API client.<br/>"+q("Proxy vs Decorator: they look the same, so what's different?")),
 ("Kafka", "<b>Day 15: Hands-on, producer and consumer in Python and Java.</b> Keys, acks, manual commits, a consumer group of two.<br/>"+q("Walk me through what your consumer does if processing fails.")),
 ("SQL", "<b>Day 15: Date and string functions.</b> DATE_TRUNC, EXTRACT, intervals, TO_CHAR, string matching (PostgreSQL first, MySQL notes).<br/>Practice: 1193 Monthly Transactions I.<br/>"+q("How do you group rows by month in PostgreSQL vs MySQL?"))]),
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

s = [Paragraph("Interview Prep · Week 5", title),
     Paragraph("Dec 7 – Dec 13  ·  DSA (A2Z arrays) · LLD (structural patterns) · Kafka Days 11–15 · SQL Days 11–15 · API concepts", sub), Spacer(1, 8),
     box("<b>Picking up where we stopped:</b> last week only Days 1 and 2 got done, so this week starts <b>Monday Dec 7</b> with last Saturday's Day 3 topics (Largest Subarray with 0 Sum, Prototype, Kafka 11, SQL 11) and runs <b>Monday to Friday</b>. The API sessions are split across <b>Saturday and Sunday</b>, and from this weekend Shreyash adds <b>1 hour of networking</b> on each weekend day.", bg=WARM, bar=ACC), Spacer(1, 6),
     table([["Block", "Time"],
            ["Recall: <b>1 Week 2 DSA problem from scratch</b> (20 min) + a quick look back at one older LLD, Kafka and SQL topic, in order (10 min)", "30 min"],
            ["DSA: <b>1 new A2Z problem</b> (2 if they're easy)", "45 min"],
            ["LLD topic", "25 min"],
            ["Kafka: one topic in depth", "30 min"],
            ["SQL: 1 concept + 1 problem", "10 min"]], [W-35*mm, 35*mm]), Spacer(1, 4),
     Paragraph("<i>About 2 hrs 20 min a day. Friday adds 30 min of weekly revision. The look-back finishes Week 1 (LSP, ISP, DIP) by Wednesday, then moves on to Week 2 topics on Thursday, so older weeks keep getting revised.</i>", small), Spacer(1, 6),
     box("<b>This week's focus:</b> prefix-sum and interval problems in A2Z arrays; finish creational patterns (Prototype) and start structural ones (Adapter, Decorator, Facade, Proxy); Kafka moves from theory to hands-on (delivery semantics, retention and KRaft, then Docker and code); SQL window functions, CTEs, recursive CTEs and date functions. Kafka and SQL Day 11 notes are already on the site; later days appear when you ask for them.", bg=LIGHT, bar=NAVY), Spacer(1, 10)]
for d in days: s.append(card(d))

def wkcard(head, rows):
    hdr = Table([[Paragraph(head, ParagraphStyle("dh2", fontName="DVB", fontSize=12, leading=15, textColor=colors.white))]], colWidths=[W])
    hdr.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ACC), ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    wt = Table([[Paragraph(k, lab), Paragraph(v, body)] for k, v in rows], colWidths=[36*mm, W-36*mm])
    wt.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE), ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("BACKGROUND", (0, 0), (0, -1), LIGHT)]))
    return [hdr, wt, Spacer(1, 9)]

s.append(KeepTogether(wkcard("Sat, Dec 12  ·  API design (45 min) + Networking (1 hr)", [
    ("Topics", "Resource naming, nested resources, HTTP methods and status codes, versioning, pagination (offset vs cursor), filtering and sorting."),
    ("Practice", "Design the endpoints for the Order and Payment project: list, create, cancel an order; paginate a customer's orders."),
    ("Interview Q", qq("When would you use cursor-based pagination over offset?")),
    ("Networking", "<b>Shreyash, 1 hr: TCP/IP foundations.</b> OSI vs TCP/IP layers and what lives where; TCP vs UDP; the 3-way handshake and connection teardown (TIME_WAIT); retransmission, flow control (window) and congestion control at a high level.<br/>Practice: capture a curl request with tcpdump and point out SYN, SYN-ACK, ACK and FIN.<br/>"+q("What happens when you type a URL in the browser?"))])))
s.append(KeepTogether(wkcard("Sun, Dec 13  ·  Request handling (45 min) + Networking (1 hr)", [
    ("Topics", "Validation (Pydantic / Bean Validation), consistent error responses, DTOs vs entities, how a request flows through FastAPI and Spring Boot."),
    ("Practice", "Write the request/response DTOs and the error format for \"create order\" in both FastAPI and Spring Boot."),
    ("Interview Q", qq("Why shouldn't you return database entities directly from an API?")),
    ("Networking", "<b>Shreyash, 1 hr: IP addressing and routing basics.</b> IPv4 subnetting and CIDR; ARP; default gateway; how a router picks a route (longest prefix match, administrative distance, metric); static vs dynamic routing.<br/>Practice: subnet 10.0.0.0/22 into four networks; read ip route on a Linux box.<br/>"+q("How does a packet get from your laptop to a server in another network?"))]) + [
    box("<b>Recall-from-scratch rule:</b> set a 20-minute timer, write the solution without looking at old code or the video, then compare. If you get stuck, note where, and that problem goes on Friday's revision list.", bg=WARM, bar=ACC)]))

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Interview_Prep_Week5_Dec7-13.pdf")
build(out, "Interview Prep · Week 5 (Dec 7 – Dec 13)", s)
print(preview(out, "/tmp/w5"))
