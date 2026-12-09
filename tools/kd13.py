from common import *  # run from the tools/ folder
import os

def d_segments():
    d = Drawing(DW, 150)
    txt(d, DW/2, 138, "One partition on disk = a series of segment files", 8.4, NAVY, font="DVB")
    segs = [("00000000.log", "offsets 0-999", REDL, RED, "oldest: deleted"),
            ("00001000.log", "offsets 1000-1999", REDL, RED, "past retention: deleted"),
            ("00002000.log", "offsets 2000-2999", LIGHT, NAVY, "kept"),
            ("00003000.log", "offsets 3000-3412", GREENL, GREEN, "ACTIVE (being written)")]
    w = (DW-40)/4
    for i, (n, o, f, c, note) in enumerate(segs):
        x = 5 + i*(w+10)
        dbox(d, x, 60, w, 50, n+"\n"+o, f, c, fs=7.4, tc=c)
        txt(d, x+w/2, 46, note, 7, c, font="DVB" if i in (0, 1, 3) else "DV")
        if i < 3: arrow(d, x+w, 85, x+w+10, 85, GREY, w=0.9, head=4)
    txt(d, DW/2, 24, "Retention removes whole closed segments, never single messages. The active segment is never deleted.", 7.3, GREY)
    txt(d, DW/2, 12, "Each .log file has a matching .index (offset → position) and .timeindex (time → offset).", 7.3, GREY)
    return d

def d_compaction():
    d = Drawing(DW, 175)
    rows_before = [("0", "u1", "Delhi"), ("1", "u2", "Pune"), ("2", "u1", "Noida"), ("3", "u3", "Goa"), ("4", "u2", "null"), ("5", "u1", "Gurgaon")]
    rows_after = [("3", "u3", "Goa"), ("4", "u2", "null"), ("5", "u1", "Gurgaon")]
    def col(x0, title, rows, hl):
        txt(d, x0+95, 160, title, 8.2, NAVY, font="DVB")
        cw = [45, 55, 90]; rh = 18
        heads = ["offset", "key", "value"]; cx = x0
        for j, h in enumerate(heads):
            d.add(Rect(cx, 140-rh+18-18, cw[j], rh, fillColor=NAVY, strokeColor=colors.white))
            txt(d, cx+cw[j]/2, 140-rh+18-18+6, h, 7.2, colors.white, font="DVB"); cx += cw[j]
        for i, r in enumerate(rows):
            y = 140-rh-(i+1)*rh+18-18+0
            cx = x0
            f = hl(r)
            for j, v in enumerate(r):
                d.add(Rect(cx, y+rh-rh, cw[j], rh, fillColor=f, strokeColor=LINE))
                txt(d, cx+cw[j]/2, y+6, v, 7.2, GREY if v == "null" else colors.black, font="DVI" if v == "null" else "DV"); cx += cw[j]
    col(5, "Before compaction", rows_before, lambda r: REDL if r[0] in ("0", "1", "2") else colors.white)
    arrow(d, 205, 85, 255, 85, GREEN, w=1.4, head=6)
    txt(d, 230, 95, "compact", 7.4, GREEN, font="DVB")
    col(262, "After compaction", rows_after, lambda r: GREENL)
    txt(d, 262+95, 40, "Latest value per key kept; offsets unchanged (gaps are fine).", 7, GREY)
    txt(d, 262+95, 28, "u2 = null is a tombstone: removed after delete.retention.ms.", 7, GREY)
    return d

def d_zk_kraft():
    d = Drawing(DW, 190)
    half = DW/2 - 6
    for k in range(2):
        x0 = k*(half+12)
        d.add(Rect(x0, 5, half, 178, rx=6, ry=6, fillColor=LIGHT, strokeColor=LINE))
    # ZooKeeper side
    txt(d, half/2, 169, "Before: ZooKeeper mode", 8.6, NAVY, font="DVB")
    for i in range(3):
        dbox(d, 18+i*68, 112, 58, 30, "ZooKeeper\nnode", WARM, ACC, fs=7, tc=ACC)
    txt(d, half/2, 154, "separate system: metadata lives here", 7, ACC)
    for i in range(3):
        dbox(d, 18+i*68, 40, 58, 34, ("Broker\n(controller)" if i == 0 else "Broker"), BLUEL if i else GREENL, NAVY if i else GREEN, fs=7, tc=NAVY if i else GREEN)
    arrow(d, 47, 74, 47, 112, GREY, w=0.9, head=4)
    txt(d, half/2, 22, "One broker is controller; on failover it reloads", 6.9, GREY)
    txt(d, half/2, 12, "all metadata from ZooKeeper (slow with many partitions)", 6.9, GREY)
    # KRaft side
    x0 = half+12
    txt(d, x0+half/2, 168, "Now: KRaft mode (Kafka 4.0: only option)", 8.6, NAVY, font="DVB")
    for i in range(3):
        dbox(d, x0+18+i*68, 112, 58, 30, "Controller" + ("\n(leader)" if i == 0 else ""), GREENL, GREEN, fs=7, tc=GREEN)
    txt(d, x0+half/2, 154, "Raft quorum: metadata log __cluster_metadata", 7, GREEN)
    for i in range(3):
        dbox(d, x0+18+i*68, 40, 58, 34, "Broker", BLUEL, NAVY, fs=7, tc=NAVY)
        arrow(d, x0+47+i*68, 74, x0+47+i*68, 112, GREY, w=0.9, head=4)
    txt(d, x0+half/2, 22, "Brokers fetch the metadata log; a standby", 6.9, GREY)
    txt(d, x0+half/2, 12, "controller already has it, so failover is fast", 6.9, GREY)
    return d

s = [Paragraph("Kafka Day 13", title),
     Paragraph("Retention  ·  Segments  ·  Log Compaction  ·  Tombstones  ·  ZooKeeper vs KRaft", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> Day 4 said Kafka <b>keeps</b> messages after they're read, so consumers can replay. Today: how long it keeps them, how it deletes them, "
         "how a <b>compacted</b> topic keeps only the latest value per key, and where Kafka stores its own metadata now that ZooKeeper is gone (KRaft). "
         "Builds on Day 4 (event log), Day 7 (partitions) and Day 10 (replication). Allow about 30 minutes.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [KeepTogether([Paragraph("1. How a partition is stored", h1n),
       frame(d_segments()), Paragraph("Figure 1: A partition is split into segment files. Old segments are deleted as a whole.", cap)]), Spacer(1, 4),
      Paragraph("A new segment starts (“rolls”) when the active one reaches <b>segment.bytes</b> (default 1 GB) or <b>segment.ms</b> (default 7 days). "
                "Only <b>closed</b> segments can be deleted or compacted. That's why a message can stay longer than the retention time: it waits until its whole segment is old enough.", body)]

s += [Paragraph("2. Retention: cleanup.policy=delete (the default)", h1),
      table([["Setting", "Default", "Meaning"],
             [M("retention.ms"), "604800000 (7 days)", "Delete a closed segment once its newest message is older than this"],
             [M("retention.bytes"), "-1 (no limit)", "Max size <b>per partition</b>; the oldest segments go first when it's exceeded"],
             [M("segment.bytes"), "1 GB", "Size at which the active segment rolls"],
             [M("segment.ms"), "7 days", "Time after which the active segment rolls even if small"],
             [M("log.retention.check.interval.ms"), "5 min", "How often the broker checks for segments to delete"]],
            [62*mm, 32*mm, W-94*mm]), Spacer(1, 4),
      box("<b>Retention doesn't care whether anyone read the messages.</b> If a consumer is down for longer than the retention time, its committed offset now points to deleted data. "
          "On restart it gets “offset out of range” and <b>auto.offset.reset</b> decides: earliest (start from the oldest remaining message) or latest (skip to new ones). "
          "Either way, the deleted messages are gone for that consumer.", bg=WARM, bar=ACC)]

s += [KeepTogether([Paragraph("3. Log compaction: cleanup.policy=compact", h1n),
       Paragraph("Instead of deleting by age, a compacted topic keeps <b>at least the latest value for every key</b>. Think of it as a table of current state that you can rebuild by reading the topic from the start.", body), Spacer(1, 4),
       frame(d_compaction()), Paragraph("Figure 2: Compaction removes older values of the same key. A null value (tombstone) marks a key for deletion.", cap)]), Spacer(1, 4),
      table([["Detail", "What to know"],
             ["Keys are required", "Compaction works per key; messages without a key are rejected on a compacted topic"],
             ["Tombstone", "A message with value null. Kept for <b>delete.retention.ms</b> (default 1 day) so consumers see the delete, then removed"],
             ["Clean vs dirty", "The already-compacted part is the clean tail; new messages are the dirty head. The cleaner runs when the dirty share passes <b>min.cleanable.dirty.ratio</b> (default 0.5)"],
             ["Offsets", "Never renumbered: compaction leaves gaps, and consumers handle that fine"],
             ["Not instant", "Old values can still be read until the cleaner runs; <b>min.compaction.lag.ms</b> can force a minimum wait"],
             [M("compact,delete"), "Both: keep the latest per key, but also drop everything older than retention.ms"]],
            [32*mm, W-32*mm]), Spacer(1, 4),
      Paragraph("<b>Where it's used:</b> Kafka's own <b>__consumer_offsets</b> topic (latest committed offset per group and partition); current state per entity (user profile, product price, account settings); "
                "Kafka Streams state-store changelogs; CDC topics where each key is a database row.", body)]

s += [KeepTogether([Paragraph("4. ZooKeeper vs KRaft", h1n),
       Paragraph("Kafka needs <b>metadata</b>: which brokers are alive, which topics and partitions exist, who leads each partition, the ISR, configs and ACLs. Where that lives has changed.", body), Spacer(1, 4),
       frame(d_zk_kraft()), Paragraph("Figure 3: ZooKeeper was a separate system; KRaft keeps metadata inside Kafka, replicated with the Raft protocol.", cap)]), Spacer(1, 4),
      table([["", "ZooKeeper mode", "KRaft mode"],
             ["Metadata stored in", "A separate ZooKeeper cluster", "An internal Raft log, __cluster_metadata"],
             ["Controller", "One broker, elected through ZooKeeper", "A quorum of controllers (usually 3); one is the leader"],
             ["Controller failover", "New controller reloads all metadata from ZooKeeper: slow at scale", "Standby controllers already have the log: fast"],
             ["Partition limit", "Around 200k per cluster in practice", "Designed for millions"],
             ["Systems to run", "Two (Kafka + ZooKeeper), two security setups", "One"],
             ["Status", "Deprecated; <b>removed in Kafka 4.0</b> (2025)", "Production-ready since 3.3; the only mode in 4.x"]],
            [34*mm, (W-34*mm)/2, (W-34*mm)/2]), Spacer(1, 4),
      Paragraph("<b>Quorum maths:</b> the controllers need a majority to agree. 3 controllers survive 1 failure; 5 survive 2. "
                "A node's job is set by <b>process.roles</b>: broker, controller, or both (combined mode, fine for local development, not for production).", body)]

s += [Paragraph("5. Settings summary", h1),
      table([["Setting", "Level", "Typical use"],
             [M("cleanup.policy=delete"), "Topic", "Event streams: orders, clicks, logs"],
             [M("cleanup.policy=compact"), "Topic", "Latest state per key"],
             [M("retention.ms") + " / " + M("retention.bytes"), "Topic", "How long / how much to keep"],
             [M("delete.retention.ms"), "Topic", "How long tombstones stay visible"],
             [M("log.retention.hours"), "Broker", "Default retention for topics that don't set their own (168 h)"],
             [M("process.roles"), "Node (KRaft)", "broker, controller, or broker,controller"]],
            [64*mm, 26*mm, W-90*mm])]

s += [Paragraph("6. Code", h1),
      Paragraph("<b>CLI</b>", h3),
      code("# compacted topic for the latest profile per user\nkafka-topics.sh --bootstrap-server localhost:9092 --create --topic user-profiles \\\n  --partitions 3 --replication-factor 3 --config cleanup.policy=compact\n\n"
           "# keep orders for 3 days instead of 7\nkafka-configs.sh --bootstrap-server localhost:9092 --alter --entity-type topics \\\n  --entity-name orders --add-config retention.ms=259200000\n\n"
           "# see a topic's overrides\nkafka-configs.sh --bootstrap-server localhost:9092 --describe \\\n  --entity-type topics --entity-name orders"),
      KeepTogether([Paragraph("<b>Python</b> (confluent-kafka)", h3),
      code("from confluent_kafka import Producer\nfrom confluent_kafka.admin import AdminClient, NewTopic\n\nadmin = AdminClient({\"bootstrap.servers\": \"localhost:9092\"})\n"
           "topic = NewTopic(\"user-profiles\", num_partitions=3, replication_factor=3,\n                 config={\"cleanup.policy\": \"compact\", \"delete.retention.ms\": \"86400000\"})\n"
           "for name, fut in admin.create_topics([topic]).items():\n    fut.result()                      # raises if creation failed\n\n"
           "p = Producer({\"bootstrap.servers\": \"localhost:9092\"})\np.produce(\"user-profiles\", key=\"u42\", value='{\"city\": \"Noida\"}')   # latest value\n"
           "p.produce(\"user-profiles\", key=\"u7\", value=None)                    # tombstone: delete u7\np.flush()")]),
      KeepTogether([Paragraph("<b>Java</b>", h3),
      code("try (Admin admin = Admin.create(Map.of(\"bootstrap.servers\", \"localhost:9092\"))) {\n    NewTopic topic = new NewTopic(\"user-profiles\", 3, (short) 3)\n        .configs(Map.of(\"cleanup.policy\", \"compact\", \"delete.retention.ms\", \"86400000\"));\n"
           "    admin.createTopics(List.of(topic)).all().get();\n}\n\n"
           "producer.send(new ProducerRecord<>(\"user-profiles\", \"u42\", \"{\\\"city\\\": \\\"Noida\\\"}\"));\nproducer.send(new ProducerRecord<>(\"user-profiles\", \"u7\", null));   // tombstone\nproducer.flush();")])]

s += [Paragraph("7. Common mistakes", h1),
      table([["Mistake", "What goes wrong", "Better"],
             ["Treating Kafka as permanent storage by default", "Data silently disappears after 7 days", "Set retention on purpose; compact for state; archive to S3 if needed"],
             ["Expecting a message to vanish exactly at retention.ms", "It stays until its whole segment is old enough", "Lower segment.ms if timing matters (e.g. data deletion requests)"],
             ["Sending keyless messages to a compacted topic", "The broker rejects them", "Always set a key"],
             ["Short delete.retention.ms with slow consumers", "A slow consumer misses the tombstone and keeps stale data", "Keep tombstones longer than your slowest consumer's lag"],
             ["Consumer down longer than retention", "Offset out of range; messages lost for it", "Alert on consumer lag; size retention for outages"],
             ["Combined broker+controller in production", "One failure takes out both roles", "Separate controller nodes (3) in production"]],
            [44*mm, (W-44*mm)/2, (W-44*mm)/2])]

Q = [("How does Kafka decide when to delete data?",
      "With cleanup.policy=delete, a partition's closed segments are deleted when their newest message is older than retention.ms or when the partition exceeds retention.bytes. Deletion is per segment, not per message, and the active segment is never deleted. It doesn't matter whether consumers have read the data.",
      "Very common", "“A consumer was down for 10 days with 7-day retention. What happens when it comes back?” (Offset out of range; auto.offset.reset decides; the missing messages are gone.)"),
     ("What is log compaction and when would you use it?",
      "A compacted topic keeps at least the latest message for each key and removes older ones in the background. You use it for current state: user profiles, prices, configuration, or Kafka's own __consumer_offsets. A new consumer can rebuild the full current state by reading the topic from the start.",
      "Very common", "“How do you delete a key?” (Send a tombstone: same key, null value.)"),
     ("Why did Kafka remove ZooKeeper?",
      "Running two systems was complex, and the controller had to reload all metadata from ZooKeeper on failover, which was slow with many partitions and limited scale. KRaft stores metadata in an internal Raft-replicated log managed by a quorum of controllers, so failover is fast, it scales to millions of partitions, and there's one system to operate. ZooKeeper mode was removed in Kafka 4.0.",
      "Common", None),
     ("What's a tombstone?",
      "A message with a key and a null value. In a compacted topic it tells consumers the key was deleted, and after delete.retention.ms the cleaner removes the key entirely.",
      "Common", None),
     ("Can a message stay longer than retention.ms?",
      "Yes. Retention applies to closed segments, so a message stays until its segment rolls and the whole segment passes the retention time, plus up to the retention check interval.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("A pricing service publishes the current price of 50 lakh products to Kafka. A new search service needs every product's current price at startup, but the topic has 7-day retention and some prices haven't changed in months. How do you fix it?",
      "With delete retention, products whose price hasn't changed in 7 days are simply not in the topic any more. Make it a compacted topic keyed by product id, so the latest price for every product stays forever and the search service can rebuild state by reading from the beginning. Deleted products get a tombstone. Trade-off: the first full read takes time, so the service may also want a snapshot or a database for fast startup.", None),
     ("Under GDPR-style rules, a user asks you to delete their data, which also exists in a Kafka topic with 30-day retention. What are the options?",
      "Waiting 30 days may be too slow, and normal delete-retention can't remove one user's messages. Options: if the topic is compacted and keyed by user, send a tombstone; for event topics, avoid storing personal data in the event (store an id and keep details in a database you can delete from), or encrypt per user and delete the key (crypto-shredding). Trade-off: designing this in from the start is much easier than fixing it later.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("9. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

quiz = [("Default retention for a topic?", "7 days (retention.ms = 604800000)."),
        ("Is retention.bytes per topic or per partition?", "Per partition."),
        ("Can the active segment be deleted by retention?", "No, only closed segments."),
        ("What does a compacted topic guarantee to keep?", "At least the latest value for each key."),
        ("How do you delete a key from a compacted topic?", "Produce a tombstone: same key, null value."),
        ("How many controller failures can a 3-controller KRaft quorum survive?", "One (a majority of 2 is still available).")]
s += [KeepTogether([Paragraph("10. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself. If you miss two or more, reread sections 2 and 3.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.58, W*0.42])])]

s += [KeepTogether([Paragraph("11. Recap", h1n),
    table([["Remember", "In one line"],
           ["Segments", "A partition is a chain of segment files; only closed ones are cleaned"],
           ["Delete policy", "Drop segments older than retention.ms or over retention.bytes (per partition)"],
           ["Unread data", "Retention ignores consumers; long outages mean lost messages"],
           ["Compaction", "Keep the latest value per key; offsets keep their gaps"],
           ["Tombstone", "Key + null value = delete; kept for delete.retention.ms"],
           ["ZooKeeper", "Old external metadata store; removed in Kafka 4.0"],
           ["KRaft", "Metadata in a Raft log run by a controller quorum; fast failover, bigger scale"],
           ["Quorum", "3 controllers tolerate 1 failure, 5 tolerate 2"]], [42*mm, W-42*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> draw a compacted topic before and after compaction for three keys, including one tombstone.<br/>"
        "<b>Next: Kafka Day 14</b>: hands-on, run Kafka in Docker and use the CLI.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Kafka_Day13_Retention_Compaction_KRaft.pdf")
build(out, "Kafka Day 13 · Retention, Compaction and KRaft", s)
print(preview(out, "/tmp/k13"))
