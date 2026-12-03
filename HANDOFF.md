# Prep Binder: handoff for a new Claude chat

Paste this whole file into a new chat (or say "read HANDOFF.md from my repo") so Claude can continue exactly where we stopped.

## 1. Who we are and the goal
- Two friends preparing for backend interviews, about **3 years of experience** each.
- **Shreyash**: Python (learning FastAPI). **Friend**: Java (learning Spring Boot). Both in India; Hinglish is fine for WhatsApp messages.
- Both are **first-time learners of Kafka** and use these notes as their **only** Kafka source, so Kafka notes must be complete and in depth.
- We study on weekdays, post updates in a WhatsApp group, and keep weekends light.

## 2. Daily structure (weekdays, ~2 hrs 20 min) — updated Dec 2, 2026
| Block | Time |
|---|---|
| Recall: **one older DSA problem solved from scratch** (20-min timer, no peeking; picks go through Week 2 problems) + a 10-min **look-back at one Week 1 topic each for LLD, Kafka and SQL, in order** (not yesterday's topics) | 30 min |
| DSA: Striver A2Z sheet, **1 new problem a day, 2 only if they're easy** (watch Striver video, then solve) | 45 min |
| LLD topic (sudoCODE videos + extra topics) | 25 min |
| Kafka: **one topic per day, in depth** | 30 min |
| SQL: one concept + one LeetCode SQL 50 problem | 10 min |

- **Rule for every weekly plan (set Dec 2, 2026):** recall never repeats yesterday. It rolls forward through older material in order, so earlier weeks keep getting revised: DSA from-scratch picks go through Week 2 problems, then Week 3's, and so on; the LLD/Kafka/SQL look-back goes through Week 1 topics, then Week 2's, then Week 3's. Continue from where the last plan stopped.
- **Mystery Pattern problems were dropped on Dec 2** (too many problems meant DSA was getting skipped).
- Last study day of the week: 1 new DSA problem + **30 min weekly revision** (redo problems we couldn't recall, skim one-line insights, quiz on the week's LLD/Kafka/SQL).
- After every DSA problem we write a one-line insight.
- Weekends: backlog only if needed; **API concepts ~45 min**.

## 3. Where we are (as of Wed, Dec 2, 2026)
- Week 3 stopped after Day 3 (Wed Nov 25): fever and office work, then travel. Wed Dec 2 didn't happen either, so **Week 4 runs Thu Dec 3 – Sat Dec 5** (3 study days), with both Weekend 2 API sessions on Sun Dec 6. Plan PDF: `pdfs/Interview_Prep_Week4_Dec3-6.pdf` (`tools/week4.py`).
- Week 4: Thu DSA 9 3 Sum / LLD Abstract Factory / Kafka 9 / SQL 9 · Fri 4 Sum / Builder / Kafka 10 / SQL 10 · Sat Largest Subarray 0 Sum + weekly revision / Prototype / Kafka 11 / SQL 11.
- **Moved to the start of Week 5 (placed on Mon Dec 7 in data.json):** DSA 12 Count Subarrays with XOR K, LLD 12 Adapter, Kafka 12 delivery semantics, SQL 12 window functions II. Recall picks used in Week 4: Kadane's, Next Permutation, Rearrange by Sign (Week 2 DSA); SRP, OCP, LSP / Kafka 1–3 / SQL 1–3 (Week 1 look-back). Week 5 recall continues with Longest Consecutive Sequence and ISP / Kafka 4 / SQL 4.
- **Kafka**: Days 1–11 PDFs on site (`tools/kd10.py`, `kd11.py`). Next PDF: Day 12 delivery semantics (Mon Dec 7). Kafka end date moved to Dec 17 (site counter `KAFKA_END`).
- **SQL**: Days 1–11 PDFs on site (`tools/sql10.py`, `sql11.py`). Next PDF: Day 12 window functions II (LC 180).
- **DSA (A2Z arrays)** next after Week 4: Count Subarrays with XOR K, Merge Overlapping Intervals, Merge Two Sorted Arrays Without Extra Space, Repeating and Missing, Count Inversions, Reverse Pairs, Max Product Subarray, then Binary Search step. Recall-from-scratch picks (Week 2 problems): Kadane's, Next Permutation, Rearrange by Sign used in Week 4; next: Longest Consecutive Sequence, Majority Element, Print Max-Sum Subarray, Best Time to Buy and Sell Stock, Leaders in an Array. Week 1 look-back: Week 4 covered SRP–LSP, Kafka Days 1–3, SQL Days 1–3; next is ISP / Kafka 4 / SQL 4, then DIP / Kafka 5 / SQL 5, then Week 3 topics (DRY/KISS, Kafka 6, SQL 6, ...).
- **LLD** after Adapter: Decorator, Facade, Proxy, Composite, ...
- **API weekends**: never started yet. Sun Dec 6 = both Weekend 2 topics (API design 45 min + request handling 45 min). Then next weekends: DB + ORM, then security, then the project.
- **Site**: the week strip shows Sat/Sun only when that week has tasks on them.
- **Pending, not urgent**: upgrade Kafka Days 1–5 (add self-check quizzes to Days 1–3; add retention configs + `kafka-consumer-groups --reset-offsets` command + mistakes + quiz to Day 4; add `compression.type`, `max.request.size`, `message.max.bytes` + mistakes + quiz to Day 5).

## 4. Roadmaps still ahead
**Kafka (finish by Dec 17, 30 min/day):** 9 Consumer groups & rebalancing · 10 Replication (leader/follower, ISR, controller picks new leader) · 11 Producer acks, retries, idempotent producer · 12 Delivery semantics · 13 Retention, log compaction, ZooKeeper vs KRaft (in detail: what ZooKeeper did, why removed, Raft controller quorum, metadata log, migration) · 14 Hands-on: Kafka in Docker + CLI · 15 Hands-on: producer/consumer in Python and Java · 16 Retries, dead letter queues, poison messages · 17 Idempotent consumers and duplicates · 18 Performance and scaling (why Kafka is fast, partition count, consumer lag) · 19 Outbox pattern and CDC · 20 Kafka in system design + mock interview. (Dropped: Kafka Streams, Connect, Schema Registry in depth.)

**SQL (10 min/day, ~6 weeks total):** 11 Window functions I (ROW_NUMBER/RANK/DENSE_RANK, LC 178) · 12 Window functions II (LAG/LEAD, running totals, LC 180) · then CTEs, recursive CTEs, date/string functions, views, indexes (clustered vs non-clustered, composite, when they hurt), EXPLAIN, normalization 1NF–BCNF, transactions/ACID, isolation levels and anomalies, locking and deadlocks, optimistic vs pessimistic locking, SQL vs NoSQL, partitioning/sharding, hard patterns (Nth highest per group, consecutive records, top-N per group). Focus on **PostgreSQL**, note MySQL differences.

**LLD:** structural patterns (Decorator, Facade, Proxy, Composite, Bridge, Flyweight) → behavioral (Strategy, Observer, Command, State, Template Method, Chain of Responsibility, Iterator, Mediator, Memento, Visitor) → concurrency and thread safety → clean code and testing → machine coding (Parking Lot, LRU Cache, Elevator, Vending Machine, Splitwise, BookMyShow, Rate Limiter, Notification Service, Logger, Cache with TTL, Pub-Sub, Job Scheduler, LLM API Gateway).

**API concepts (weekends):** Weekend 2 (Nov 28–29) Sat API design (naming, versioning, pagination, filtering), Sun validation, error handling, DTOs, request flow in FastAPI/Spring Boot · Weekend 3 DB + ORM (entities, migrations, transactions, N+1, connection pooling) · Weekend 4 security (auth vs authz, sessions vs JWT, hashing, CORS, rate limiting, idempotency keys). After that: project.

**Project (after ~1 month of Kafka + API):** event-driven Order & Payment system: Order Service (Spring Boot, friend) + Payment Service (FastAPI, Shreyash) + Notification Service, PostgreSQL, Kafka, idempotent consumers, retries + DLQ, Outbox pattern, tests, Docker Compose, README with architecture diagram.

## 5. Notes format we like
- PDFs made with Python **ReportLab**, A4, navy/orange style, DejaVu fonts (see `tools/common.py`; examples `tools/kd8.py`, `tools/sql8.py`, `tools/week3.py`). No emoji inside PDFs.
- **Kafka notes (fuller format):** goal box → concept step by step with diagrams → under-the-hood details → **config settings table** → commands and **Python + Java code** → common mistakes table → interview questions labeled **Very common / Common / Good to know** with likely follow-ups → situation-based scenarios (problem → solution → trade-off) → **self-check quiz** → recap → next-day recall.
- **SQL notes:** visual diagrams of tables/results, PostgreSQL focus, edge cases, one LeetCode practice with a **hint, not the solution**, labeled interview questions, 1–2 scenarios, recap.
- Never repeat earlier content; build on previous days. Check diagrams for overlapping text before sharing.

## 6. How the website works
- Site: Vercel (static), repo **shreyashtiwari06/prep-binder**. Vercel redeploys automatically on every commit to `main`.
- `index.html` (plain HTML/CSS/JS, views: Home with daily motivation, Day by day with week strip, All notes) reads `data.json`. PDFs live in `pdfs/`.
- `data.json` item format:
```json
{ "track": "Kafka", "day": 9, "title": "Consumer groups and rebalancing", "date": "2026-11-26",
  "pdf": "pdfs/Kafka_Day9_Consumer_Groups.pdf", "points": ["optional bullet lines"],
  "links": [{ "label": "Striver: 3 Sum", "url": "https://youtu.be/..." }] }
```
  `track` is one of DSA, LLD, Kafka, SQL, Schedule. DSA/LLD items also have `"when": "Week 3, Mon Nov 23"`. Weekly plan PDFs use track `Schedule` with `day` = week number.
- Video links: we send direct YouTube links; until then use YouTube search links (`https://www.youtube.com/results?search_query=take+U+forward+striver+<problem>`). Claude can't open YouTube or takeuforward.org itself.
- To update the site, Claude uses `tools/push.py` with a GitHub token that **we paste at the start of the chat** (fine-grained token, only this repo, Contents: Read and write, 90 days). **Never store the token in the repo.**
- **New account (from 30 Nov 2026):** `tools/push.py` doesn't work there, because the GitHub API is blocked in that environment unless GitHub is connected in claude.ai. Instead, clone the repo, commit, and `git push` over HTTPS with the token passed as an `http.extraHeader` Basic auth header (never written to a file).

## 7. How we like Claude to behave
- Warm, honest, concise. Say plainly when something isn't possible or isn't sure (e.g. can't verify a video link) instead of guessing.
- Ask **one** clear question when something is ambiguous (e.g. which day's notes we mean), and confirm before big changes to the plan.
- Keep plans realistic for people with full-time jobs; prefer adjusting over overloading.
- When we share updates, summarise what went well, the backlog, and one pattern to improve, without lecturing.
- Give WhatsApp-ready messages in code blocks when asked (English or Hinglish).
- For each new day: make the Kafka/SQL PDFs, upload them, and attach them to the right **date** in `data.json`.
