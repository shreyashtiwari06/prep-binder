from common import *  # run from the tools/ folder
import os

def d_commit_order():
    d = Drawing(DW, 225)
    half = DW/2 - 6
    panels = [("Commit first, then process", "= AT-MOST-ONCE", RED,
               [("poll(): gets offsets 10-14", NAVY, BLUEL),
                ("commit offset 15 (\"done up to 14\")", ACC, WARM),
                ("process 10, 11 ... crash during 12", RED, REDL),
                ("restart: resume from committed 15", NAVY, BLUEL),
                ("12, 13, 14 never processed: LOST", RED, colors.white)]),
              ("Process first, then commit", "= AT-LEAST-ONCE", GREEN,
               [("poll(): gets offsets 10-14", NAVY, BLUEL),
                ("process 10-14 (saved to the DB)", GREEN, GREENL),
                ("crash before the commit", RED, REDL),
                ("restart: resume from committed 10", NAVY, BLUEL),
                ("10-14 processed AGAIN: DUPLICATES", ACC, colors.white)])]
    for k, (head, tag, col, steps) in enumerate(panels):
        x0 = k*(half+12)
        d.add(Rect(x0, 5, half, 212, rx=6, ry=6, fillColor=LIGHT, strokeColor=LINE))
        txt(d, x0+half/2, 202, head, 8.6, NAVY, font="DVB")
        txt(d, x0+half/2, 190, tag, 8, col, font="DVB")
        for i, (t, c, f) in enumerate(steps):
            y = 152 - i*34
            dbox(d, x0+10, y, half-20, 22, t, f, c, fs=7.3, tc=c, bold=(i == 4))
            if i < len(steps)-1: arrow(d, x0+half/2, y, x0+half/2, y-11, GREY, w=0.9, head=4)
    return d

def d_eos():
    d = Drawing(DW, 190)
    dbox(d, 5, 85, 80, 40, "orders\n(input topic)", BLUEL, NAVY, fs=7.8, tc=NAVY)
    dbox(d, 112, 85, 96, 40, "Your app\nconsume + transform", colors.white, NAVY, fs=7.8, tc=NAVY)
    arrow(d, 85, 105, 112, 105, NAVY, w=1.1, head=5)
    # transaction boundary
    d.add(Rect(232, 18, 150, 160, rx=8, ry=8, fillColor=GREENL, strokeColor=GREEN, strokeWidth=1.2, strokeDashArray=[4, 3]))
    txt(d, 307, 164, "ONE transaction", 8.2, GREEN, font="DVB")
    txt(d, 307, 152, "all of it commits, or none", 7, GREEN)
    dbox(d, 245, 100, 124, 36, "write to payments\n(output topic)", colors.white, GREEN, fs=7.6, tc=GREEN)
    dbox(d, 245, 45, 124, 36, "commit input offsets\n(__consumer_offsets)", colors.white, GREEN, fs=7.6, tc=GREEN)
    arrow(d, 208, 112, 245, 118, GREEN, w=1.1, head=5)
    arrow(d, 208, 98, 245, 66, GREEN, w=1.1, head=5)
    txt(d, 307, 27, "then: commit marker", 7, GREEN, font="DVB")
    dbox(d, 400, 100, 72, 36, "Consumer\nread_committed", BLUEL, NAVY, fs=7.4, tc=NAVY)
    arrow(d, 369, 118, 400, 118, NAVY, w=1.1, head=5)
    txt(d, 436, 86, "sees the output", 6.9, GREY)
    txt(d, 436, 76, "only after commit", 6.9, GREY)
    txt(d, 56, 60, "crash before commit:", 7, RED, font="DVB")
    txt(d, 56, 49, "output discarded,", 7, GREY)
    txt(d, 56, 38, "offsets not moved,", 7, GREY)
    txt(d, 56, 27, "batch re-read and redone", 7, GREY)
    return d

s = [Paragraph("Kafka Day 12", title),
     Paragraph("Delivery Semantics  ·  At-most-once  ·  At-least-once  ·  Exactly-once  ·  Transactions  ·  read_committed", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> know exactly which guarantee your pipeline gives, and why. Day 11 made the <b>producer</b> safe (acks=all, idempotence). "
         "Day 8 showed how the <b>consumer</b> commits offsets. Today we put the two together: where messages can be lost or duplicated end to end, "
         "how Kafka transactions give exactly-once for Kafka-to-Kafka processing, and why anything outside Kafka still needs idempotent consumers. Allow about 30 minutes.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [Paragraph("1. The three guarantees", h1n),
      table([["Guarantee", "Meaning", "Risk", "Typical use"],
             ["<b>At-most-once</b>", "Each message is processed 0 or 1 times", "Loss", "Metrics, click logs, where a gap is fine"],
             ["<b>At-least-once</b>", "Each message is processed 1 or more times", "Duplicates", "<b>The usual default.</b> Orders, events, with idempotent consumers"],
             ["<b>Exactly-once</b>", "Each message's effect happens once", "Cost and complexity", "Kafka-to-Kafka pipelines: stream processing, aggregations, payments ledgers"]],
            [32*mm, 48*mm, 26*mm, W-106*mm]), Spacer(1, 4),
      Paragraph("A guarantee is end to end: it depends on the <b>producer</b> (did the write reach Kafka exactly once?) <b>and</b> the <b>consumer</b> (did it process each message exactly once?). "
                "The weakest side decides what you really get.", body)]

s += [Paragraph("2. Where messages get lost or duplicated", h1),
      table([["Side", "Lost when", "Duplicated when", "Fixed by"],
             ["Producer", "acks=0 or acks=1 and the leader dies; send errors ignored", "Lost ack + retry (Day 11)", "acks=all, min.insync.replicas=2, idempotence, check callbacks"],
             ["Consumer", "Offset committed <b>before</b> processing finishes, then a crash", "Processed, then a crash <b>before</b> the commit; or a rebalance mid-batch", "Commit after processing, and make processing idempotent"]],
            [24*mm, (W-24*mm)*0.3, (W-24*mm)*0.3, (W-24*mm)*0.4])]

s += [KeepTogether([Paragraph("3. On the consumer, the commit order decides it", h1n),
       frame(d_commit_order()), Paragraph("Figure 1: Same crash, different commit order. One loses messages, the other repeats them.", cap)]), Spacer(1, 4),
      Paragraph("Duplicates are the cheaper problem: you can detect and skip them. Lost messages are gone. That's why almost every real system picks <b>at-least-once + idempotent processing</b>.", body), Spacer(1, 4),
      box("<b>Auto-commit is a trap in both directions.</b> Java's auto-commit (every 5 s) commits during poll() the offsets from the <b>previous</b> poll, so it's at-least-once "
          "as long as you finish processing before polling again; hand records to another thread and it can commit before they're done. "
          "In Python (librdkafka), auto-commit runs in a background thread and, by default, an offset is marked ready as soon as poll() returns the message, "
          "so a crash mid-processing can <b>lose</b> it. Fix: set <b>enable.auto.offset.store=false</b> and call <b>store_offsets(msg)</b> after processing (section 7).", bg=WARM, bar=ACC)]

s += [Paragraph("4. Exactly-once with Kafka transactions", h1),
      Paragraph("For the pattern <b>read from a topic → process → write to another topic</b>, Kafka can make the output writes and the input offset commit <b>one atomic step</b>.", body), Spacer(1, 4),
      KeepTogether([frame(d_eos()), Paragraph("Figure 2: Consume-transform-produce. The output and the offsets commit together, or neither does.", cap)]), Spacer(1, 4),
      table([["Piece", "What it does"],
             [M("transactional.id"), "A stable name for this producer instance (e.g. payment-svc-0). Turns on idempotence too. Must be the same after a restart."],
             ["Transaction coordinator", "A broker that tracks each transaction's state in the internal <b>__transaction_state</b> topic."],
             [M("initTransactions()"), "Registers with the coordinator and bumps an <b>epoch</b>. An old instance with the same id (a “zombie”) is <b>fenced</b>: its writes get ProducerFencedException."],
             [M("sendOffsetsToTransaction()"), "Puts the consumer's input offsets inside the same transaction as the output writes."],
             ["Commit / abort markers", "Written into each partition the transaction touched. They take up an offset, so offsets in a transactional topic have small gaps."],
             [M("isolation.level=read_committed"), "Downstream consumers only see committed messages (up to the <b>last stable offset</b>). The default, read_uncommitted, also shows aborted ones."]],
            [62*mm, W-62*mm]), Spacer(1, 4),
      Paragraph("<b>Kafka Streams</b> does all of this for you with one setting: <b>processing.guarantee=exactly_once_v2</b>.", body)]

s += [KeepTogether([Paragraph("5. Where exactly-once stops", h1n),
       Paragraph("Transactions cover <b>Kafka writes and Kafka offsets only</b>. If processing a message also writes to PostgreSQL, calls a payment gateway or sends an email, "
                 "that side effect isn't part of the Kafka transaction. After a crash the batch is redone, and the side effect happens again.", body), Spacer(1, 4),
       table([["Side effect", "How to make it safe"],
              ["Database write", "Idempotent write: upsert, or a unique constraint on the event id; or store the offset in the same DB transaction"],
              ["External API (payment, SMS)", "Send an idempotency key (the event id) that the other system de-duplicates on"],
              ["DB write + publish an event", "Outbox pattern: write both in one DB transaction, publish from the outbox (Day 19)"]],
             [44*mm, W-44*mm]), Spacer(1, 3),
       Paragraph("So in interviews, “exactly-once” for a real service usually means <b>effectively once</b>: at-least-once delivery plus idempotent processing. Day 17 covers idempotent consumers in depth.", small)])]

s += [Paragraph("6. Settings", h1),
      table([["Setting", "Where", "Value for", "Why"],
             [M("acks") + " / " + M("enable.idempotence"), "Producer", "all / true", "No loss, no duplicates from retries (Day 11)"],
             [M("enable.auto.commit"), "Consumer", "false (Java)", "Commit yourself, after processing"],
             [M("enable.auto.offset.store"), "Consumer (Python)", "false", "Keep auto-commit but only for offsets you stored after processing"],
             [M("transactional.id"), "Producer", "stable per instance", "Turns on transactions and zombie fencing"],
             [M("isolation.level"), "Consumer", "read_committed", "Don't read aborted or still-open transactions"],
             [M("processing.guarantee"), "Kafka Streams", "exactly_once_v2", "EOS with one setting"]],
            [54*mm, 26*mm, 34*mm, W-114*mm])]

s += [Paragraph("7. Code", h1),
      Paragraph("<b>At-least-once consumer in Python</b> (the everyday pattern)", h3),
      code("from confluent_kafka import Consumer\n\nc = Consumer({\n    \"bootstrap.servers\": \"localhost:9092\",\n    \"group.id\": \"order-svc\",\n    \"enable.auto.commit\": True,\n    \"enable.auto.offset.store\": False,   # don't mark done on poll()\n})\nc.subscribe([\"orders\"])\n\n"
           "while True:\n    msg = c.poll(1.0)\n    if msg is None or msg.error():\n        continue\n    save_order(msg.value())    # idempotent: upsert by order id\n    c.store_offsets(msg)       # now it can be auto-committed"),
      KeepTogether([Paragraph("<b>At-least-once consumer in Java</b> (the same pattern)", h3),
      code("Properties p = new Properties();\np.put(\"bootstrap.servers\", \"localhost:9092\");\np.put(\"group.id\", \"order-svc\");\np.put(\"enable.auto.commit\", \"false\");               // commit ourselves\n"
           "p.put(\"key.deserializer\", StringDeserializer.class.getName());\np.put(\"value.deserializer\", StringDeserializer.class.getName());\n\n"
           "try (KafkaConsumer<String, String> c = new KafkaConsumer<>(p)) {\n    c.subscribe(List.of(\"orders\"));\n    while (true) {\n        ConsumerRecords<String, String> records = c.poll(Duration.ofMillis(500));\n"
           "        for (ConsumerRecord<String, String> r : records) {\n            saveOrder(r.value());                  // idempotent: upsert by order id\n        }\n"
           "        if (!records.isEmpty()) c.commitSync();  // only after the whole batch is processed\n    }\n}")]),
      KeepTogether([Paragraph("<b>Exactly-once consume-transform-produce in Python</b>", h3),
      code("consumer = Consumer({\"bootstrap.servers\": \"localhost:9092\", \"group.id\": \"payment-svc\",\n                     \"enable.auto.commit\": False, \"isolation.level\": \"read_committed\"})\n"
           "producer = Producer({\"bootstrap.servers\": \"localhost:9092\",\n                     \"transactional.id\": \"payment-svc-0\"})\nconsumer.subscribe([\"orders\"])\nproducer.init_transactions()\n\n"
           "while True:\n    msgs = consumer.consume(num_messages=100, timeout=1.0)\n    if not msgs:\n        continue\n    producer.begin_transaction()\n    try:\n        for m in msgs:\n            if not m.error():\n                producer.produce(\"payments\", key=m.key(), value=to_payment_request(m.value()))\n"
           "        producer.send_offsets_to_transaction(\n            consumer.position(consumer.assignment()),\n            consumer.consumer_group_metadata())\n        producer.commit_transaction()\n    except KafkaException:\n        producer.abort_transaction()\n        # rewind to the last committed offsets, then retry the batch")]),
      KeepTogether([Paragraph("<b>Exactly-once in Java</b>", h3),
      code("producer.initTransactions();\nwhile (true) {\n    ConsumerRecords<String, String> records = consumer.poll(Duration.ofMillis(500));\n    if (records.isEmpty()) continue;\n    producer.beginTransaction();\n    try {\n        Map<TopicPartition, OffsetAndMetadata> offsets = new HashMap<>();\n"
           "        for (TopicPartition tp : records.partitions()) {\n            List<ConsumerRecord<String, String>> part = records.records(tp);\n            for (var r : part)\n                producer.send(new ProducerRecord<>(\"payments\", r.key(), transform(r)));\n"
           "            offsets.put(tp, new OffsetAndMetadata(part.get(part.size() - 1).offset() + 1));\n        }\n        producer.sendOffsetsToTransaction(offsets, consumer.groupMetadata());\n        producer.commitTransaction();\n"
           "    } catch (ProducerFencedException e) {\n        producer.close(); break;          // a newer instance with our id took over\n    } catch (KafkaException e) {\n        producer.abortTransaction();      // then seek back and retry\n    }\n}")]), Spacer(1, 3),
      Paragraph("Note the <b>+1</b>: the committed offset is the <b>next</b> message to read, not the last one processed (Day 8). "
                "In Spring Boot, set spring.kafka.producer.transaction-id-prefix and Spring wraps a @KafkaListener in a Kafka transaction for you.", small)]

s += [Paragraph("8. Common mistakes", h1),
      table([["Mistake", "What goes wrong", "Better"],
             ["Committing right after poll()", "A crash mid-batch loses the rest of the batch", "Commit after processing"],
             ["Python auto-commit with defaults", "Offsets marked done on poll(); a crash loses messages", "enable.auto.offset.store=false + store_offsets()"],
             ["Claiming exactly-once with a DB write inside", "The DB write isn't in the Kafka transaction; repeats on retry", "Idempotent writes or the outbox pattern"],
             ["Random transactional.id per start", "No zombie fencing; an old instance can still write", "Stable id per instance (e.g. service name + partition or pod index)"],
             ["Downstream left on read_uncommitted", "It reads aborted messages, so exactly-once breaks downstream", "isolation.level=read_committed"],
             ["Committing offset = last processed", "The last message is read again after a restart", "Commit last processed + 1"]],
            [42*mm, (W-42*mm)/2, (W-42*mm)/2])]

Q = [("Explain at-most-once, at-least-once and exactly-once in Kafka.",
      "At-most-once: commit the offset before processing (or don't retry sends), so a crash can lose messages but never repeats them. At-least-once: process first, then commit, with acks=all and retries on the producer, so nothing is lost but a crash can repeat a batch. Exactly-once: each message's effect happens once; in Kafka that's transactions for read-process-write pipelines, and idempotent processing for anything outside Kafka.",
      "Very common", "“Which one do you use in practice?” (At-least-once with idempotent consumers; transactions only for Kafka-to-Kafka processing.)"),
     ("Does Kafka really support exactly-once?",
      "Yes, within Kafka. With a transactional producer, the output writes and the consumer's offset commit are one atomic transaction, and downstream consumers with read_committed only see committed data. It doesn't cover side effects outside Kafka like database writes or API calls; for those you need idempotent processing or the outbox pattern.",
      "Very common", "“How does Kafka stop an old, slow instance from writing after a new one starts?” (transactional.id + epoch fencing.)"),
     ("Where can duplicates come from in a Kafka pipeline?",
      "Producer retries after a lost ack (fixed by idempotence), the consumer crashing after processing but before committing, rebalances that move a partition before its offsets are committed, and the application re-sending after a restart. The consumer-side ones are why consumers should be idempotent.",
      "Common", None),
     ("What does isolation.level=read_committed do?",
      "The consumer only returns messages from committed transactions, reading up to the last stable offset, and skips aborted ones. With the default read_uncommitted it would also see messages from transactions that were later aborted.",
      "Common", None),
     ("Why is at-least-once preferred over at-most-once for business events?",
      "A duplicate can be detected and ignored, for example by a unique constraint on the event id. A lost message is gone and usually noticed much later, in reconciliation. So it's safer to risk repeats and make processing idempotent.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("9. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("A notification service sends an SMS for every “order shipped” event. After a deployment restart, some customers got the same SMS twice. The consumer commits offsets after sending. What happened, and how do you fix it?",
      "The pod stopped after sending some SMS but before committing their offsets, so the new pod re-read and re-sent them. That's at-least-once working as designed. Make the send idempotent: keep a sent_notifications table with a unique event id and skip events already recorded, or pass the event id as an idempotency key to the SMS provider. Committing before sending would stop duplicates but lose messages on a crash.", None),
     ("A team says “we turned on enable.idempotence, so our order consumer is exactly-once”. Is that right?",
      "No. Producer idempotence only stops duplicates caused by producer retries in one session. The consumer can still process a message twice after a crash or rebalance, and its database writes aren't covered. They need idempotent processing on the consumer (upsert or unique event id), or transactions if the output is another Kafka topic. Trade-off: transactions add latency and complexity, so use them where the output stays in Kafka.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("10. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

quiz = [("Consumer commits, then processes, then crashes. Loss or duplicates?", "Loss (at-most-once)."),
        ("Consumer processes, then crashes before committing. Loss or duplicates?", "Duplicates (at-least-once)."),
        ("Last processed offset is 41. What offset do you commit?", "42: the next one to read."),
        ("Which two things does a Kafka transaction commit together?", "The output writes and the input offsets."),
        ("A consumer still sees aborted messages. What's missing?", "isolation.level=read_committed."),
        ("Your consumer writes to PostgreSQL. Is a Kafka transaction enough for exactly-once?", "No: make the DB write idempotent (or use the outbox).")]
s += [KeepTogether([Paragraph("11. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself. If you miss two or more, reread sections 3 and 4.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.58, W*0.42])])]

s += [KeepTogether([Paragraph("12. Recap", h1n),
    table([["Remember", "In one line"],
           ["At-most-once", "Commit before processing: may lose, never repeats"],
           ["At-least-once", "Process, then commit: never loses, may repeat. The usual choice"],
           ["Exactly-once (Kafka)", "Transactions: output writes + input offsets commit atomically"],
           ["Fencing", "Stable transactional.id + epoch stops zombie instances"],
           ["read_committed", "Downstream sees only committed transactions"],
           ["Outside Kafka", "Not covered: idempotent writes, idempotency keys, outbox"],
           ["Python consumer", "enable.auto.offset.store=false + store_offsets() after processing"],
           ["Offsets", "Commit last processed + 1"]], [42*mm, W-42*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> draw the two crash timelines from Figure 1 from memory and say which guarantee each gives.<br/>"
        "<b>Next: Kafka Day 13</b>: retention, log compaction, and ZooKeeper vs KRaft.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Kafka_Day12_Delivery_Semantics.pdf")
build(out, "Kafka Day 12 · Delivery Semantics", s)
print(preview(out, "/tmp/k12"))
