from common import *  # run from the tools/ folder
import os

def d_flow():
    d = Drawing(DW, 175)
    dbox(d, 6, 96, 112, 46, "order_producer\n(Python or Java)", BLUEL, NAVY, fs=7.6, tc=NAVY)
    d.add(Rect(150, 40, 150, 120, rx=8, ry=8, fillColor=LIGHT, strokeColor=NAVY))
    txt(d, 225, 146, "topic: orders (3 partitions)", 7.6, NAVY, font="DVB")
    for i in range(3):
        dbox(d, 162, 112-i*30, 126, 24, f"partition {i}", colors.white, GREY, fs=7.2, tc=colors.black)
    dbox(d, 332, 112, 140, 30, "consumer A\ngroup: payment-svc", GREENL, GREEN, fs=7.2, tc=GREEN)
    dbox(d, 332, 66, 140, 30, "consumer B\ngroup: payment-svc", GREENL, GREEN, fs=7.2, tc=GREEN)
    arrow(d, 118, 119, 162, 119, NAVY, w=1.1, head=5)
    txt(d, 140, 150, "key = order_id", 6.8, NAVY, font="DVB")
    arrow(d, 288, 124, 332, 127, GREEN, w=1, head=4)
    arrow(d, 288, 94, 332, 85, GREEN, w=1, head=4)
    arrow(d, 288, 64, 332, 77, GREEN, w=1, head=4)
    dbox(d, 332, 14, 140, 30, "orders.DLQ\n(poison messages)", REDL, RED, fs=7.2, tc=RED)
    arrow(d, 402, 66, 402, 44, RED, w=1, dash=[3, 2], head=4)
    txt(d, 225, 22, "acks=all, idempotent producer (Day 11)", 6.8, GREY)
    txt(d, 225, 10, "manual commit after processing (Day 12)", 6.8, GREY)
    return d

s = [Paragraph("Kafka Day 15", title),
     Paragraph("Hands-on  ·  A real producer and consumer in Python and Java  ·  Keys  ·  Delivery callbacks  ·  Manual commits  ·  Graceful shutdown  ·  Poison messages", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> write the two programs every Kafka service is built from, using everything so far: keys (Day 5), acks and idempotence (Day 11), "
         "commit after processing (Day 12), consumer groups and rebalancing (Day 9). Run them against yesterday's Docker broker. "
         "Python uses <b>confluent-kafka</b>; Java uses <b>kafka-clients</b>. Allow about 45 minutes.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [KeepTogether([Paragraph("1. What you'll build", h1n), frame(d_flow()),
       Paragraph("Figure 1: A producer sends order events keyed by order id; two consumers in one group share the partitions; unprocessable messages go to a dead-letter topic.", cap)])]

s += [Paragraph("2. Setup", h1),
      table([["", "Python", "Java"],
             ["Library", M("pip install confluent-kafka"), M("org.apache.kafka:kafka-clients:4.1.0")],
             ["Logging", "Built in", M("org.slf4j:slf4j-simple") + " (else a warning on start)"],
             ["JSON", "json (standard library)", M("com.fasterxml.jackson.core:jackson-databind")],
             ["Broker", "Day 14's container on localhost:9092", "Same"]],
            [20*mm, (W-20*mm)/2, (W-20*mm)/2]), Spacer(1, 4),
      code("# make sure the topics exist (Day 14)\ndocker exec -it kafka /opt/kafka/bin/kafka-topics.sh \\\n  --bootstrap-server localhost:9092 \\\n  --create --if-not-exists --topic orders --partitions 3 --replication-factor 1\n"
           "docker exec -it kafka /opt/kafka/bin/kafka-topics.sh \\\n  --bootstrap-server localhost:9092 \\\n  --create --if-not-exists --topic orders.DLQ --partitions 1 --replication-factor 1"), Spacer(1, 4),
      Paragraph("<b>The event:</b> JSON with an <b>event_id</b> (for de-duplication), the <b>order_id</b> (used as the key, so one order's events stay in order) and the data.", body),
      code("{\"event_id\": \"6f1c...\", \"type\": \"order_created\", \"order_id\": \"ORD-1001\",\n \"customer_id\": \"C-42\", \"amount_paise\": 149900, \"created_at\": \"2026-12-12T10:15:00Z\"}")]

s += [Paragraph("3. The producer", h1),
      table([["Setting", "Value", "Why"],
             [M("acks"), "all", "Wait for all in-sync replicas (Day 11)"],
             [M("enable.idempotence"), "true", "Retries can't create duplicates (default true in recent clients)"],
             [M("linger.ms"), "5", "Wait up to 5 ms to fill a batch: far fewer requests, tiny delay"],
             [M("compression.type"), "lz4", "Smaller batches on the network and disk"],
             ["key", "order_id", "Same order → same partition → events stay in order"]],
            [42*mm, 24*mm, W-66*mm]), Spacer(1, 4),
      KeepTogether([Paragraph("<b>Python: order_producer.py</b>", h3),
      code("import json, uuid\nfrom datetime import datetime, timezone\nfrom confluent_kafka import Producer\n\n"
           "producer = Producer({\n    \"bootstrap.servers\": \"localhost:9092\",\n    \"acks\": \"all\",\n    \"enable.idempotence\": True,\n    \"linger.ms\": 5,\n    \"compression.type\": \"lz4\",\n})\n\n"
           "def on_delivery(err, msg):\n    if err:\n        print(f\"FAILED {msg.key()}: {err}\")           # alert / retry / store\n    else:\n        print(f\"sent {msg.key().decode()} -> p{msg.partition()} @ {msg.offset()}\")\n\n"
           "for i in range(1, 11):\n    order_id = f\"ORD-{1000 + i}\"\n    event = {\n        \"event_id\": str(uuid.uuid4()),\n        \"type\": \"order_created\",\n        \"order_id\": order_id,\n        \"amount_paise\": 1000 * i,\n        \"created_at\": datetime.now(timezone.utc).isoformat(),\n    }\n"
           "    producer.produce(\"orders\", key=order_id, value=json.dumps(event),\n                     on_delivery=on_delivery)\n    producer.poll(0)          # runs callbacks for earlier sends\n\nproducer.flush(10)            # wait for everything before exiting")]),
      Paragraph("produce() is <b>asynchronous</b>: it only puts the message in a local buffer. The delivery callback tells you if it really reached Kafka. "
                "Without flush() at the end, buffered messages are lost when the script exits.", small), Spacer(1, 4),
      KeepTogether([Paragraph("<b>Java: OrderProducer.java</b>", h3),
      code("Properties p = new Properties();\np.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, \"localhost:9092\");\np.put(ProducerConfig.ACKS_CONFIG, \"all\");\np.put(ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, true);\np.put(ProducerConfig.LINGER_MS_CONFIG, 5);\n"
           "p.put(ProducerConfig.COMPRESSION_TYPE_CONFIG, \"lz4\");\np.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class);\np.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class);\n"
           "ObjectMapper json = new ObjectMapper();\n\n"
           "try (KafkaProducer<String, String> producer = new KafkaProducer<>(p)) {\n    for (int i = 1; i <= 10; i++) {\n        String orderId = \"ORD-\" + (1000 + i);\n"
           "        String value = json.writeValueAsString(Map.of(\n            \"event_id\", UUID.randomUUID().toString(),\n            \"type\", \"order_created\",\n            \"order_id\", orderId,\n            \"amount_paise\", 1000 * i,\n            \"created_at\", Instant.now().toString()));\n\n"
           "        producer.send(new ProducerRecord<>(\"orders\", orderId, value), (meta, err) -> {\n            if (err != null) System.err.println(\"FAILED \" + orderId + \": \" + err);\n"
           "            else System.out.printf(\"sent %s -> p%d @ %d%n\",\n                    orderId, meta.partition(), meta.offset());\n        });\n    }\n}   // close() flushes and waits for pending sends")])]

s += [Paragraph("4. The consumer", h1),
      table([["Setting", "Value", "Why"],
             [M("group.id"), "payment-svc", "All instances share the partitions (Day 9)"],
             [M("enable.auto.commit"), "false", "We commit only after processing (Day 12)"],
             [M("auto.offset.reset"), "earliest", "A brand-new group starts from the oldest message"],
             [M("max.poll.interval.ms"), "300000 (default)", "If processing one poll's batch takes longer, the consumer is kicked out and a rebalance starts"]],
            [42*mm, 30*mm, W-72*mm]), Spacer(1, 4),
      KeepTogether([Paragraph("<b>Python: payment_consumer.py</b>", h3),
      code("import json, signal\nfrom confluent_kafka import Consumer, Producer, KafkaError\n\n"
           "consumer = Consumer({\n    \"bootstrap.servers\": \"localhost:9092\",\n    \"group.id\": \"payment-svc\",\n    \"enable.auto.commit\": False,\n    \"auto.offset.reset\": \"earliest\",\n})\n"
           "dlq = Producer({\"bootstrap.servers\": \"localhost:9092\", \"acks\": \"all\"})\nprocessed = set()        # demo only: use a DB table with a unique event_id\n\n"
           "running = True\ndef stop(*_):\n    global running\n    running = False\nsignal.signal(signal.SIGINT, stop)\nsignal.signal(signal.SIGTERM, stop)\n\n"
           "def handle(event):\n    if event[\"event_id\"] in processed:\n        return                         # duplicate: already done (Day 12)\n    print(f\"charging {event['order_id']} {event['amount_paise']}\")\n    processed.add(event[\"event_id\"])\n\n"
           "consumer.subscribe([\"orders\"])\ntry:\n    while running:\n        msg = consumer.poll(1.0)\n        if msg is None:\n            continue\n        if msg.error():\n            if msg.error().code() != KafkaError._PARTITION_EOF:\n                print(\"consumer error:\", msg.error())\n            continue\n"
           "        try:\n            handle(json.loads(msg.value()))\n        except (ValueError, KeyError) as e:      # bad JSON / missing field\n            dlq.produce(\"orders.DLQ\", key=msg.key(), value=msg.value(),\n                        headers={\"error\": str(e)})\n            dlq.flush(5)\n"
           "        consumer.commit(message=msg, asynchronous=False)  # after processing\nfinally:\n    consumer.close()          # commits nothing extra; leaves the group cleanly")]),
      Paragraph("commit(message=msg) commits <b>msg.offset() + 1</b> for you (the next one to read). Committing after every message is simple but slow; "
                "real services commit every N messages or every few seconds (or use store_offsets from Day 12).", small), Spacer(1, 4),
      KeepTogether([Paragraph("<b>Java: PaymentConsumer.java</b>", h3),
      code("Properties p = new Properties();\np.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, \"localhost:9092\");\np.put(ConsumerConfig.GROUP_ID_CONFIG, \"payment-svc\");\np.put(ConsumerConfig.ENABLE_AUTO_COMMIT_CONFIG, false);\np.put(ConsumerConfig.AUTO_OFFSET_RESET_CONFIG, \"earliest\");\n"
           "p.put(ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class);\np.put(ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class);\n\n"
           "KafkaConsumer<String, String> consumer = new KafkaConsumer<>(p);\nObjectMapper json = new ObjectMapper();\nKafkaProducer<String, String> dlq = new KafkaProducer<>(producerProps); // as in OrderProducer\nThread main = Thread.currentThread();\nRuntime.getRuntime().addShutdownHook(new Thread(() -> {\n    consumer.wakeup();            // makes poll() throw WakeupException\n    try { main.join(); } catch (InterruptedException ignored) {}\n}));\n\n"
           "try {\n    consumer.subscribe(List.of(\"orders\"));\n    while (true) {\n        ConsumerRecords<String, String> records = consumer.poll(Duration.ofMillis(500));\n        for (ConsumerRecord<String, String> r : records) {\n            try {\n                handle(json.readTree(r.value()));       // idempotent by event_id\n"
           "            } catch (JsonProcessingException e) {\n                dlq.send(new ProducerRecord<>(\"orders.DLQ\", r.key(), r.value()));\n            }\n        }\n        if (!records.isEmpty()) consumer.commitSync();   // after the batch\n    }\n"
           "} catch (WakeupException e) {\n    // shutting down\n} finally {\n    consumer.close();             // leave the group: fast rebalance for the others\n}")]),
      Paragraph("consumer.wakeup() is the only KafkaConsumer method that's safe to call from another thread. close() tells the group coordinator you've left, so your partitions move to the other consumer immediately instead of after a session timeout.", small)]

s += [KeepTogether([Paragraph("5. Run it: the experiments", h1n),
      table([["#", "Do this", "Watch for"],
             ["1", "Start one consumer, then run the producer", "10 “sent ORD-… -> pN @ offset” lines; the consumer charges all 10 orders"],
             ["2", "Start a second consumer (same group), run the producer again", "The 10 new orders are split between the two consumers"],
             ["3", "Stop one consumer with Ctrl+C, run the producer again", "All new orders go to the remaining consumer within a second or two (clean leave)"],
             ["4", "Kill a consumer hard (close the terminal) mid-run", "Its partitions move only after the session timeout (about 45 s); some messages may be charged twice"],
             ["5", "Produce a broken message with the console producer: ORD-X:not-json", "The consumer logs it to orders.DLQ and keeps going instead of getting stuck"],
             ["6", "Run kafka-consumer-groups.sh --describe --group payment-svc", "LAG drops to 0 once the consumers catch up"]],
            [8*mm, 70*mm, W-78*mm])])]

s += [Paragraph("6. Common mistakes", h1),
      table([["Mistake", "What goes wrong", "Better"],
             ["No flush() / close() in the producer", "Messages still in the buffer are lost on exit", "flush() before exit (Python); try-with-resources (Java)"],
             ["Ignoring the delivery callback", "Failed sends go unnoticed", "Log, alert or retry in the callback"],
             ["No key", "One order's events land on different partitions and get reordered", "Key by the entity whose order matters (order_id)"],
             ["Committing before processing", "A crash loses messages (at-most-once)", "Commit after processing"],
             ["Crashing on a bad message", "The consumer restarts, reads the same message, crashes again: stuck forever", "Catch it and send it to a DLQ, then commit and move on"],
             ["Slow work inside the poll loop", "Longer than max.poll.interval.ms → kicked out → rebalance storm", "Keep processing fast, poll smaller batches (max.poll.records), or hand off carefully"],
             ["Not closing the consumer", "Partitions stay assigned to a dead consumer until the session times out", "Graceful shutdown: signal handler / wakeup() + close()"]],
            [40*mm, (W-40*mm)/2, (W-40*mm)/2])]

Q = [("Walk me through a Kafka consumer loop you've written.",
      "Subscribe with a group id and auto-commit off; loop on poll(); for each record, deserialize, process idempotently (de-duplicate by event id), and send unprocessable records to a dead-letter topic; commit after the batch is processed; on shutdown, wakeup() from the shutdown hook and close() so the group rebalances immediately.",
      "Very common", "“What if processing fails halfway through the batch?” (Nothing was committed, so the batch is re-read; idempotency makes the repeats harmless.)"),
     ("What does the producer's delivery callback tell you?",
      "Whether the message was really written to Kafka, and if so its partition and offset. send()/produce() only buffer the message locally, so without checking the callback (or the returned future) you don't know if it was delivered.",
      "Common", None),
     ("What is a poison message and how do you handle it?",
      "A message the consumer can never process, like invalid JSON or a missing field. If the consumer throws and doesn't commit, it reads the same message forever and the whole partition is stuck. Catch it, publish it to a dead-letter topic with the error, commit, and continue; alert on the DLQ. Day 16 goes deeper.",
      "Common", None),
     ("Why should a consumer close() cleanly?",
      "close() leaves the group, so the coordinator reassigns its partitions straight away. If the process just dies, the group waits for the session timeout before rebalancing, and those partitions aren't consumed in the meantime.",
      "Good to know", None),
     ("What do linger.ms and compression do?",
      "linger.ms lets the producer wait a few milliseconds to fill a batch, so it sends fewer, larger requests; compression shrinks those batches. Together they raise throughput a lot for a tiny latency cost.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("7. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("A consumer's lag on one partition keeps growing while the other partitions are fine. Logs show the same offset being read again and again with a JSON error. What's happening?",
      "A poison message: the consumer throws on it, doesn't commit, and re-reads it forever, so that partition is stuck while the others progress. Catch the error, send the message to orders.DLQ with the error in a header, commit, and continue; then fix or replay it from the DLQ. Trade-off: the order in the DLQ is delayed, so alert on it and have a replay path.", None),
     ("After deploying, the payment consumer keeps getting kicked out of the group and rebalancing every few minutes. Each message calls an external API that sometimes takes 10 seconds.",
      "A poll returns up to 500 records; at 10 s each that's far over max.poll.interval.ms (5 min), so the consumer is considered dead and the group rebalances. Lower max.poll.records, add timeouts to the API call, and consider raising max.poll.interval.ms. Trade-off: smaller batches mean more round trips; very long intervals mean a truly stuck consumer is noticed later.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

quiz = [("produce()/send() returned. Is the message in Kafka?", "Not necessarily; check the delivery callback."),
        ("What must the producer do before exiting?", "flush() (Python) or close() (Java)."),
        ("Which key for order events?", "order_id, so one order's events stay in order."),
        ("When does the consumer commit?", "After processing (the batch or the message)."),
        ("A message can never be parsed. What do you do?", "Send it to a DLQ, commit, continue."),
        ("Which consumer method is safe from another thread?", "wakeup().")]
s += [KeepTogether([Paragraph("9. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.58, W*0.42])])]

s += [KeepTogether([Paragraph("10. Recap", h1n),
    table([["Remember", "In one line"],
           ["Producer settings", "acks=all, idempotence on, linger.ms 5, lz4, key = entity id"],
           ["Async sends", "Check the delivery callback; flush/close before exit"],
           ["Consumer settings", "group.id, auto-commit off, auto.offset.reset=earliest"],
           ["Loop", "poll → process idempotently → DLQ on bad data → commit"],
           ["Shutdown", "Signal handler / wakeup() → close() for a fast rebalance"],
           ["max.poll.interval.ms", "Slow batches get the consumer kicked out"],
           ["Poison message", "Never let one message block a partition"],
           ["Your project", "This is the skeleton of the Payment and Order services"]], [42*mm, W-42*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> write the consumer loop from memory in your language, including the commit and the DLQ.<br/>"
        "<b>Next: Kafka Day 16</b>: retries, dead-letter queues and poison messages in depth.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Kafka_Day15_Producer_and_Consumer_Code.pdf")
build(out, "Kafka Day 15 · Producer and Consumer in Python and Java", s)
print(preview(out, "/tmp/k15"))
