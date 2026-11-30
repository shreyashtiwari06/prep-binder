from common import *  # run from the tools/ folder
import os

BRK = [NAVY, colors.HexColor("#2E6B8A"), colors.HexColor("#4A7C59")]

def d_layout():
    d = Drawing(DW, 190)
    txt(d, DW/2, 178, "Topic “orders”: 3 partitions, replication factor 3, on 3 brokers", 8.4, NAVY, font="DVB")
    bw = (DW-40)/3
    roles = [["L", "F", "F"], ["F", "L", "F"], ["F", "F", "L"]]  # roles[broker][partition]
    for b in range(3):
        x = 10+b*(bw+10)
        d.add(Rect(x, 20, bw, 140, rx=6, ry=6, fillColor=LIGHT, strokeColor=BRK[b], strokeWidth=1.4))
        txt(d, x+bw/2, 145, f"Broker {b+1}", 8.6, BRK[b], font="DVB")
        for p in range(3):
            r = roles[b][p]; y = 105-p*36
            if r == "L":
                dbox(d, x+12, y, bw-24, 26, f"P{p}  leader", WARM, ACC, fs=8, tc=ACC)
            else:
                dbox(d, x+12, y, bw-24, 26, f"P{p}  follower", colors.white, GREY, fs=8, tc=GREY, bold=False)
    txt(d, DW/2, 6, "Each partition has 1 leader + 2 followers, and the leaders are spread so every broker does a share of the work.", 7.4, GREY)
    return d

def d_flow():
    d = Drawing(DW, 215)
    # producer and consumer
    dbox(d, 5, 150, 80, 34, "Producer", BLUEL, NAVY, fs=8, tc=NAVY)
    dbox(d, 5, 40, 80, 34, "Consumer", GREENL, GREEN, fs=8, tc=GREEN)
    x0 = 150; cw = 20; n = 10
    rows = [("Leader (broker 1)", 10, ACC, 165), ("Follower (broker 2)", 8, GREY, 110), ("Follower (broker 3)", 7, GREY, 55)]
    for label, filled, col, y in rows:
        txt(d, x0, y+24, label, 7.4, col, anchor="start", font="DVB")
        for i in range(filled):
            f = GREEN if i < 7 else (ACC if i < filled else colors.white)
            d.add(Rect(x0+i*cw, y, cw-2, 20, rx=2, ry=2, fillColor=f, strokeColor=LINE))
            if i < filled: txt(d, x0+i*cw+(cw-2)/2, y+6.5, str(i), 7, colors.white, font="DVB")
        txt(d, x0+filled*cw+4, y+6.5, f"LEO = {filled}", 7.2, col, anchor="start", font="DVB")
    arrow(d, 85, 167, x0-2, 177, NAVY)
    txt(d, 118, 182, "write", 7, NAVY)
    # follower fetch arrows
    for y in (130, 75):
        arrow(d, x0+n*cw+70, y+5, x0+n*cw+70, 163, GREY, w=1, dash=[3, 2], head=5)
    txt(d, x0+n*cw+75, 140, "followers FETCH", 7, GREY, anchor="start")
    txt(d, x0+n*cw+75, 131, "from the leader", 7, GREY, anchor="start")
    # high watermark line
    hx = x0+7*cw-1
    d.add(Line(hx, 45, hx, 195, strokeColor=RED, strokeWidth=1.6, strokeDashArray=[4, 2]))
    txt(d, hx, 200, "High watermark = 7", 7.8, RED, font="DVB")
    txt(d, hx, 32, "consumers can read only offsets 0–6", 7.2, RED)
    arrow(d, 85, 57, x0-2, 170, GREEN, w=1, head=5)
    txt(d, 115, 100, "read", 7, GREEN)
    txt(d, 10, 10, "■ on all in-sync replicas (committed)", 7, GREEN, anchor="start")
    txt(d, 190, 10, "■ only on the leader so far (not yet committed)", 7, ACC, anchor="start")
    return d

def d_isr():
    d = Drawing(DW, 120)
    steps = [("Healthy", "ISR = {1, 2, 3}", GREENL, GREEN),
             ("Broker 3 slow", "no catch-up for 30 s", WARM, ACC),
             ("Shrink", "ISR = {1, 2}", REDL, RED),
             ("Catches up", "back at leader's LEO", WARM, ACC),
             ("Expand", "ISR = {1, 2, 3}", GREENL, GREEN)]
    bw = (DW-20)/len(steps)
    for i, (a, b, f, s) in enumerate(steps):
        x = 10+i*bw; dbox(d, x, 50, bw-12, 40, a+"\n"+b, f, s, fs=7.6, tc=s)
        if i < len(steps)-1: arrow(d, x+bw-12, 70, x+bw, 70, GREY, w=1, head=4)
    txt(d, DW/2, 25, "The leader checks each follower. Not caught up for replica.lag.time.max.ms (30 s) → removed from the ISR.", 7.4, GREY)
    txt(d, DW/2, 12, "The follower keeps replicating in the background and rejoins once it has caught up.", 7.4, GREY)
    return d

def d_failover():
    d = Drawing(DW, 150)
    steps = [("Broker 1 dies", "it led P0", REDL, RED),
             ("Controller sees", "missed heartbeats", LIGHT, NAVY),
             ("New leader", "chosen from ISR: 2", WARM, ACC),
             ("Metadata updated", "ISR = {2, 3}", LIGHT, NAVY),
             ("Clients follow", "refresh, then retry", GREENL, GREEN)]
    bw = (DW-20)/len(steps)
    for i, (a, b, f, s) in enumerate(steps):
        x = 10+i*bw; dbox(d, x, 75, bw-12, 42, a+"\n"+b, f, s, fs=7.4, tc=s)
        if i < len(steps)-1: arrow(d, x+bw-12, 96, x+bw, 96, GREY, w=1, head=4)
    txt(d, DW/2, 135, "Partition P0, replicas on brokers 1 (leader), 2, 3", 8.2, NAVY, font="DVB")
    txt(d, DW/2, 50, "Usually takes seconds. No committed message is lost, because broker 2 was in sync.", 7.6, GREEN, font="DVB")
    txt(d, DW/2, 34, "When broker 1 comes back, it rejoins as a follower, truncates any un-committed tail, catches up,", 7.2, GREY)
    txt(d, DW/2, 22, "and later gets leadership back through preferred leader election.", 7.2, GREY)
    return d

s = [Paragraph("Kafka Day 10", title),
     Paragraph("Replication  ·  Leader and Followers  ·  In-Sync Replicas (ISR)  ·  High Watermark  ·  Leader Election", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> understand how Kafka keeps data safe when a broker dies: copies of each partition (replicas), "
         "which copies count as up to date (the ISR), what “committed” really means, and how the controller picks a new leader. "
         "On Day 6 we used <b>replication factor 1</b>, so losing a broker meant losing its partitions. Today fixes that. Allow about 30 minutes.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [Paragraph("1. Why replicate?", h1),
      Paragraph("A partition lives on a broker's disk. Disks fail, machines restart, and data centres lose power. With one copy, "
                "a broker failure makes its partitions unavailable, and a dead disk loses them for good. "
                "<b>Replication</b> keeps several copies of every partition on different brokers, so the cluster keeps working and keeps the data when one broker fails.", body), Spacer(1, 4),
      table([["Term", "Meaning"],
             ["<b>Replication factor (RF)</b>", "How many copies each partition has, set per topic. RF 3 = 1 leader + 2 followers. RF can't exceed the number of brokers."],
             ["<b>Replica</b>", "One copy of a partition on one broker."],
             ["<b>Leader</b>", "The one replica that handles all writes, and by default all reads, for that partition."],
             ["<b>Follower</b>", "A replica that copies the leader. It doesn't serve writes; it's a standby ready to become leader."]],
            [40*mm, W-40*mm])]

s += [KeepTogether([Paragraph("2. How replicas are placed", h1n), frame(d_layout()),
                    Paragraph("Figure 1: Leaders are spread across brokers so no single broker does all the work.", cap)]), Spacer(1, 4),
      Paragraph("Kafka never puts two replicas of the same partition on the same broker, because that copy would die together with the leader. "
                "If you set <b>broker.rack</b> (for example, one rack or availability zone per broker), Kafka also spreads replicas across racks, "
                "so losing a whole zone still leaves copies elsewhere. This is called <b>rack awareness</b>.", body)]

s += [KeepTogether([Paragraph("3. How followers copy the leader", h1n),
                    Paragraph("Followers <b>pull</b> data: each follower sends fetch requests to the leader, exactly like a consumer does, and appends what it receives to its own log. "
                              "The leader tracks how far each follower has fetched. Every replica has its own <b>log-end offset (LEO)</b>: the offset its next message will get.", body), Spacer(1, 4),
                    frame(d_flow()),
                    Paragraph("Figure 2: The leader has 10 messages; followers have 8 and 7. Only offsets 0–6 are on every in-sync replica.", cap)]), Spacer(1, 4),
      table([["Term", "Meaning"],
             ["<b>Log-end offset (LEO)</b>", "Per replica: the next offset it will write. Followers' LEOs trail the leader's."],
             ["<b>High watermark (HW)</b>", "The offset up to which <b>all in-sync replicas</b> have the data. Messages below it are <b>committed</b>."],
             ["<b>Committed message</b>", "Copied to every in-sync replica. It survives a leader failure, because any new leader from the ISR already has it."]],
            [40*mm, W-40*mm]), Spacer(1, 4),
      box("<b>Key rule:</b> consumers only see messages <b>below the high watermark</b>. If consumers could read offset 8 and the leader then died, "
          "a new leader without offset 8 would “un-write” something consumers had already processed. Hiding un-committed messages prevents that.", bg=WARM, bar=ACC)]

s += [KeepTogether([Paragraph("4. In-sync replicas (ISR)", h1n),
                    Paragraph("The <b>ISR</b> is the set of replicas that are fully caught up with the leader, including the leader itself. "
                              "Only ISR members can be trusted to have every committed message, so only they are normally allowed to become leader.", body), Spacer(1, 4),
                    frame(d_isr()), Paragraph("Figure 3: A slow follower leaves the ISR and later rejoins.", cap)]), Spacer(1, 4),
      Paragraph("A follower drops out of the ISR when it hasn't caught up to the leader's LEO within <b>replica.lag.time.max.ms</b> (30 s by default), "
                "usually because its broker is down, overloaded, has a slow disk, or a network problem. Note that this is time-based, not count-based: "
                "a follower that's a few messages behind but keeps up is fine.", body), Spacer(1, 4),
      table([["Situation", "Effect"],
             ["ISR = {1, 2, 3}", "Healthy. Any replica can take over without losing committed data."],
             ["ISR = {1, 2}", "<b>Under-replicated</b>: fewer copies than RF. Still working, but one more failure leaves a single copy."],
             ["ISR = {1}", "Only the leader has the data. If it dies now, there's no safe replacement."]],
            [32*mm, W-32*mm]), Spacer(1, 4),
      Paragraph("<b>min.insync.replicas</b> (topic or broker setting) is the minimum ISR size Kafka requires to accept writes from producers using "
                "<b>acks=all</b>. With RF 3 and min.insync.replicas=2, writes continue with one broker down, and are rejected with a "
                "<b>NotEnoughReplicas</b> error when two are down, instead of silently keeping a single copy. Producer acks are tomorrow's topic (Day 11); for today, remember RF 3 + min.insync.replicas 2 as the standard safe setup.", body)]

s += [KeepTogether([Paragraph("5. When a leader dies: leader election", h1n),
                    Paragraph("One process in the cluster is the <b>controller</b>. It watches broker liveness and, when a leader's broker fails, picks a new leader for each affected partition. "
                              "In modern Kafka (KRaft mode) the controller is part of a small controller quorum; older clusters used ZooKeeper for this. We'll go deep on KRaft vs ZooKeeper on Day 13.", body), Spacer(1, 4),
                    frame(d_failover()), Paragraph("Figure 4: Failover for one partition.", cap)]), Spacer(1, 4),
      table([["Detail", "What happens"],
             ["<b>Who can become leader</b>", "A live replica from the ISR. The controller usually takes the first one in the partition's replica list."],
             ["<b>Clients</b>", "Producers and consumers get a “not leader” error, refresh metadata, and continue with the new leader. Client retries hide this from your code."],
             ["<b>Leader epoch</b>", "Every new leader gets a higher epoch number. A returning old leader uses it to find and cut off messages that were never committed, so replicas agree again."],
             ["<b>Preferred leader</b>", "The first replica in the list. With auto.leader.rebalance.enable (default true), Kafka moves leadership back to it later, so leaders stay evenly spread."]],
            [36*mm, W-36*mm])]

s += [KeepTogether([Paragraph("6. Unclean leader election: availability vs durability", h1n),
      Paragraph("What if every ISR member is dead and only an out-of-sync follower is alive? Kafka has to choose:", body), Spacer(1, 3),
      table([["Value of unclean.leader.election.enable", "Result", "Trade-off"],
             [M("false")+" (default)", "Partition stays offline until an ISR member returns", "No data loss, but no availability"],
             [M("true"), "The out-of-sync follower becomes leader right away", "Available again, but messages it never copied are lost for good, and consumers may have already read some of them"]],
            [46*mm, (W-46*mm)/2, (W-46*mm)/2])]), Spacer(1, 3),
      Paragraph("Keep the default for anything important (orders, payments). Enabling it is only reasonable for data you can afford to lose, like some metrics or logs.", small)]

s += [Paragraph("7. Configuration settings", h1),
      table([["Setting", "Where", "Default", "Meaning"],
             [M("replication.factor"), "topic (at creation)", "1 (broker default)", "Copies per partition. Use 3 in production."],
             [M("min.insync.replicas"), "topic / broker", "1", "Minimum ISR size for acks=all writes. Use 2 with RF 3."],
             [M("replica.lag.time.max.ms"), "broker", "30000 (30 s)", "Follower not caught up this long → removed from the ISR"],
             [M("unclean.leader.election.enable"), "topic / broker", "false", "Allow an out-of-sync replica to become leader"],
             [M("auto.leader.rebalance.enable"), "broker", "true", "Move leadership back to preferred leaders over time"],
             [M("broker.rack"), "broker", "not set", "Rack or zone name; spreads replicas across racks"],
             [M("offsets.topic.replication.factor"), "broker", "3", "RF of __consumer_offsets (Day 8). Needs at least 3 brokers."]],
            [64*mm, 22*mm, 26*mm, W-112*mm])]

s += [Paragraph("8. Commands", h1),
      code("# Create a replicated topic\nkafka-topics.sh --bootstrap-server localhost:9092 --create --topic orders \\\n  --partitions 3 --replication-factor 3 --config min.insync.replicas=2\n\n"
           "# See leaders, replicas and the ISR\nkafka-topics.sh --bootstrap-server localhost:9092 --describe --topic orders\n\n"
           "Topic: orders  Partition: 0  Leader: 1  Replicas: 1,2,3  Isr: 1,2,3\nTopic: orders  Partition: 1  Leader: 2  Replicas: 2,3,1  Isr: 2,3,1\n"
           "Topic: orders  Partition: 2  Leader: 3  Replicas: 3,1,2  Isr: 3,1   <- broker 2 is behind\n\n"
           "# Health checks across the cluster\nkafka-topics.sh --bootstrap-server localhost:9092 --describe --under-replicated-partitions\n"
           "kafka-topics.sh --bootstrap-server localhost:9092 --describe --under-min-isr-partitions\n"
           "kafka-topics.sh --bootstrap-server localhost:9092 --describe --unavailable-partitions\n\n"
           "# Move leadership back to preferred leaders now\nkafka-leader-election.sh --bootstrap-server localhost:9092 \\\n  --election-type preferred --all-topic-partitions"), Spacer(1, 3),
      Paragraph("Compare with Day 6, where every partition showed a single replica. The ISR list is the first thing to check when a broker misbehaves. "
                "To raise the RF of an existing topic, you don't use kafka-topics; you use kafka-reassign-partitions with a plan listing the new replicas.", small)]

s += [Paragraph("9. Code: create a replicated topic", h1),
      Paragraph("<b>Python</b> (confluent-kafka AdminClient)", h3),
      code("from confluent_kafka.admin import AdminClient, NewTopic\n\nadmin = AdminClient({\"bootstrap.servers\": \"localhost:9092\"})\ntopic = NewTopic(\"orders\", num_partitions=3, replication_factor=3,\n                 config={\"min.insync.replicas\": \"2\"})\nfor name, fut in admin.create_topics([topic]).items():\n    fut.result()                       # raises if creation failed\n    print(\"created\", name)\n\n"
           "# Inspect leaders and ISR\nmd = admin.list_topics(\"orders\").topics[\"orders\"]\nfor p in md.partitions.values():\n    print(p.id, \"leader\", p.leader, \"replicas\", p.replicas, \"isr\", p.isrs)"),
      Paragraph("<b>Java</b> (AdminClient)", h3),
      code("try (Admin admin = Admin.create(Map.of(\"bootstrap.servers\", \"localhost:9092\"))) {\n    NewTopic topic = new NewTopic(\"orders\", 3, (short) 3)\n        .configs(Map.of(\"min.insync.replicas\", \"2\"));\n    admin.createTopics(List.of(topic)).all().get();\n\n"
           "    TopicDescription d = admin.describeTopics(List.of(\"orders\"))\n        .allTopicNames().get().get(\"orders\");\n    for (TopicPartitionInfo p : d.partitions())\n        System.out.println(p.partition() + \" leader=\" + p.leader().id() + \" isr=\" + p.isr());\n}"), Spacer(1, 3),
      Paragraph("In Spring Boot you'd usually declare the topic as a bean with TopicBuilder.name(\"orders\").partitions(3).replicas(3).config(\"min.insync.replicas\", \"2\").build().", small)]

s += [Paragraph("10. Common mistakes", h1),
      table([["Mistake", "What goes wrong", "Better"],
             ["Replication factor 1 in production", "One broker failure makes partitions unavailable; a dead disk loses them", "RF 3 for anything important"],
             ["RF 3 with min.insync.replicas=1", "acks=all can succeed with only the leader holding the data; then it dies", "min.insync.replicas=2"],
             ["min.insync.replicas = RF (3 of 3)", "Any single broker down stops all writes", "Keep it at RF − 1"],
             ["Thinking followers spread read load", "By default all reads go to the leader; followers are standbys", "Spread leaders across brokers; add partitions to scale"],
             ["Turning on unclean leader election to “fix” an outage", "Silent loss of committed data", "Restore ISR members; accept the downtime for critical data"],
             ["Ignoring under-replicated partitions", "You find out when the next failure loses data", "Alert on under-replicated and under-min-ISR partitions"]],
            [40*mm, (W-40*mm)/2, (W-40*mm)/2])]

Q = [("What is replication in Kafka, and what does the replication factor mean?",
      "Each partition is copied to several brokers. The replication factor is the number of copies: with RF 3 there's one leader that handles reads and writes, and two followers that copy it. If the leader's broker fails, a follower takes over, so the partition stays available and committed data isn't lost.",
      "Very common", None),
     ("What is the ISR?",
      "The in-sync replicas: the leader plus the followers that are fully caught up with it. A follower that hasn't caught up within replica.lag.time.max.ms (30 s) is removed from the ISR and rejoins once it catches up. Only ISR members are eligible to become leader in a clean election, because only they are guaranteed to have every committed message.",
      "Very common", "“What's min.insync.replicas?” (The minimum ISR size needed to accept acks=all writes; with RF 3, set it to 2.)"),
     ("What happens when a broker that leads some partitions goes down?",
      "The controller detects the failure, picks a new leader for each affected partition from its ISR, and updates the cluster metadata. Producers and consumers get a not-leader error, refresh metadata, and continue with the new leader. Committed messages aren't lost because the new leader was in sync. The old broker later rejoins as a follower.",
      "Very common", None),
     ("What is the high watermark, and why can't consumers read beyond it?",
      "It's the offset up to which all in-sync replicas have the data; messages below it are committed. Consumers can only read below it, so they never see a message that could disappear if the leader failed before followers copied it.",
      "Common", None),
     ("What is unclean leader election?",
      "Letting an out-of-sync replica become leader when no ISR member is alive. It restores availability but loses any messages that replica never received. It's disabled by default; you'd only enable it for data where availability matters more than completeness.",
      "Common", None),
     ("Do consumers read from followers?",
      "By default, no: all reads and writes go to the leader. Since Kafka 2.4, consumers can fetch from the nearest follower in the same rack (client.rack on the consumer, replica.selector.class on the broker), mainly to cut cross-zone network cost, but they still only see data below the high watermark.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("11. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("Your orders topic has RF 3 and min.insync.replicas=2. During maintenance, two brokers are restarted at the same time, and the order service starts failing with NotEnoughReplicas errors. What happened, and what should change?",
      "With two of three brokers down, each partition's ISR shrank to one, which is below min.insync.replicas=2, so Kafka rejected acks=all writes instead of storing a single copy. That's the setting doing its job. The fix is operational: restart brokers one at a time and wait until under-replicated partitions are back to zero before the next one. Lowering min.insync.replicas to 1 would keep writes flowing but risks losing orders if the last broker dies.", None),
     ("Monitoring shows one broker's partitions repeatedly dropping out of the ISR and rejoining, and producer latency spikes each time. How would you investigate?",
      "The follower isn't keeping up within replica.lag.time.max.ms. Check that broker's disk I/O, network, GC pauses, and whether it holds too many leaders or partitions. Fix the root cause (hardware, rebalancing load with partition reassignment or preferred leader election). Raising replica.lag.time.max.ms hides the flapping but means a really dead follower is noticed later, and acks=all writes wait on slow replicas longer.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("12. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

quiz = [("A topic has RF 3. How many broker failures can a partition survive without losing committed data?", "Two, as long as the surviving replica was in the ISR."),
        ("Leader LEO 120; followers at 120 and 115, both in the ISR. What's the high watermark?", "115. Consumers can read up to offset 114."),
        ("A follower has been behind for 40 s. Is it in the ISR?", "No. It exceeded replica.lag.time.max.ms (30 s)."),
        ("RF 3, min.insync.replicas=2, ISR = {1}. What happens to an acks=all write?", "Rejected with NotEnoughReplicas."),
        ("All ISR members are down, unclean election is off. What happens to the partition?", "It's offline until an ISR member comes back."),
        ("Who chooses the new leader?", "The controller, from the ISR.")]
s += [KeepTogether([Paragraph("13. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself. If you miss two or more, reread sections 3, 4 and 5.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.55, W*0.45])])]

s += [KeepTogether([Paragraph("14. Recap", h1n),
    table([["Remember", "In one line"],
           ["Replication factor", "Copies per partition; 3 in production, each on a different broker"],
           ["Leader / follower", "Leader serves reads and writes; followers fetch from it and stand by"],
           ["LEO / high watermark", "Each replica's end / offset all ISR members have; consumers read below the HW"],
           ["Committed message", "On every in-sync replica; survives a leader failure"],
           ["ISR", "Caught-up replicas; out after 30 s behind (replica.lag.time.max.ms)"],
           ["min.insync.replicas", "Minimum ISR for acks=all writes; 2 with RF 3"],
           ["Leader election", "Controller picks a new leader from the ISR; clients refresh metadata"],
           ["Unclean election", "Off by default; availability at the cost of data loss"],
           ["Health checks", "--under-replicated-partitions, --under-min-isr-partitions"]], [40*mm, W-40*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> draw a partition with a leader and two followers, mark each LEO and the high watermark, and explain what happens step by step when the leader's broker dies.<br/>"
        "<b>Next: Kafka Day 11</b>: producer acks, retries and the idempotent producer, where min.insync.replicas and the ISR come together with acks=all.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(__file__), "..", "pdfs", "Kafka_Day10_Replication.pdf")
build(out, "Kafka Day 10 · Replication", s)
print(preview(out, "/tmp/k10"))
