from common import *  # run from the tools/ folder
import os

def d_acks():
    d = Drawing(DW, 230)
    rows = [("acks=0", "No ack: the producer doesn't wait", RED, REDL, 0),
            ("acks=1", "Ack once the leader has written it", ACC, WARM, 1),
            ("acks=all", "Ack once every in-sync replica has it", GREEN, GREENL, 2)]
    for i, (name, note, col, fill, lvl) in enumerate(rows):
        y = 168 - i*72
        txt(d, 5, y+40, name, 9, col, anchor="start", font="DVB")
        dbox(d, 5, y, 70, 30, "Producer", BLUEL, NAVY, fs=7.6, tc=NAVY)
        dbox(d, 110, y, 75, 30, "Leader", fill if lvl >= 1 else colors.white, col if lvl >= 1 else GREY, fs=7.6, tc=col if lvl >= 1 else GREY)
        dbox(d, 225, y+17, 70, 22, "Follower 1", fill if lvl == 2 else colors.white, col if lvl == 2 else LINE, fs=7, tc=col if lvl == 2 else GREY, bold=False)
        dbox(d, 225, y-9, 70, 22, "Follower 2", fill if lvl == 2 else colors.white, col if lvl == 2 else LINE, fs=7, tc=col if lvl == 2 else GREY, bold=False)
        arrow(d, 75, y+20, 110, y+20, NAVY, w=1.1, head=5)
        arrow(d, 185, y+20, 225, y+27, GREY, w=0.9, head=4, dash=[3, 2])
        arrow(d, 185, y+12, 225, y+2, GREY, w=0.9, head=4, dash=[3, 2])
        if lvl == 0:
            txt(d, 40, y-11, "fire and forget", 7, RED)
        elif lvl == 1:
            arrow(d, 110, y+8, 75, y+8, ACC, w=1.1, head=5)
            txt(d, 92, y-3, "ack", 7, ACC, font="DVB")
        else:
            arrow(d, 110, y+8, 75, y+8, GREEN, w=1.1, head=5)
            txt(d, 92, y-3, "ack", 7, GREEN, font="DVB")
        txt(d, 308, y+19, note, 7.4, col, anchor="start", font="DVB")
    txt(d, 308, 168+5, "Lost if the leader dies right away", 7, GREY, anchor="start")
    txt(d, 308, 96+5, "Lost if the leader dies before followers copy it", 7, GREY, anchor="start")
    txt(d, 308, 24+5, "Survives a leader failure (with min ISR ≥ 2)", 7, GREY, anchor="start")
    return d

def d_dup():
    d = Drawing(DW, 205)
    half = DW/2 - 6
    for k, (head, col) in enumerate([("Without idempotence", RED), ("With idempotence", GREEN)]):
        x0 = k*(half+12)
        d.add(Rect(x0, 5, half, 192, rx=6, ry=6, fillColor=LIGHT, strokeColor=LINE))
        txt(d, x0+half/2, 182, head, 8.6, col, font="DVB")
        msg = "send order#7" if k == 0 else "send order#7  (PID 42, seq 5)"
        steps = [(msg, NAVY, BLUEL),
                 ("leader writes it at offset 100", GREEN, GREENL),
                 ("ack lost (network blip / timeout)", RED, REDL),
                 ("producer retries the same message", ACC, WARM)]
        steps.append(("leader writes it AGAIN at offset 101" if k == 0 else "broker: seq 5 from PID 42 already written", RED if k == 0 else GREEN, REDL if k == 0 else GREENL))
        steps.append(("consumers see order#7 twice" if k == 0 else "returns success, no second copy", RED if k == 0 else GREEN, colors.white))
        for i, (t, c, f) in enumerate(steps):
            y = 150 - i*28
            dbox(d, x0+10, y, half-20, 20, t, f, c, fs=7.2, tc=c, bold=(i >= 4))
            if i < len(steps)-1: arrow(d, x0+half/2, y, x0+half/2, y-7, GREY, w=0.9, head=4)
    return d

s = [Paragraph("Kafka Day 11", title),
     Paragraph("Producer Acks  ·  acks=0 / 1 / all  ·  Retries and Timeouts  ·  Ordering  ·  The Idempotent Producer", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> understand what “sent successfully” really means for a producer: how many brokers must have the message before Kafka says OK (acks), "
         "what happens when a send fails (retries), and how the idempotent producer stops retries from creating duplicates or breaking order. "
         "This ties together Day 7 (ordering per partition) and Day 10 (ISR and min.insync.replicas). Allow about 30 minutes.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [KeepTogether([Paragraph("1. acks: when does the producer get its OK?", h1n),
       Paragraph("The producer sends each batch to the partition's leader. The <b>acks</b> setting decides how much has to happen before the leader replies “done”.", body), Spacer(1, 4),
       frame(d_acks()), Paragraph("Figure 1: The three acks levels. Solid arrows are the send and the ack; dashed arrows are followers copying from the leader.", cap)]), Spacer(1, 4),
      table([["Setting", "Speed", "Can lose data?", "Use for"],
             [M("acks=0"), "Fastest", "Yes: any failure, and the producer never knows", "Data you can lose: some metrics, debug logs"],
             [M("acks=1"), "Fast", "Yes, if the leader dies before followers copy it", "Old default; logs where small loss is OK"],
             [M("acks=all"), "A bit slower", "No, for committed data (with RF 3 and min.insync.replicas 2)", "Orders, payments, anything important. <b>Default since Kafka 3.0</b>"]],
            [22*mm, 20*mm, (W-42*mm)/2, (W-42*mm)/2]), Spacer(1, 4),
      box("<b>Remember Day 10:</b> acks=all waits for the <b>current ISR</b>, not for all replicas. If the ISR shrinks to just the leader, “all” means one copy. "
          "That's why acks=all is paired with <b>min.insync.replicas=2</b>: when fewer than 2 replicas are in sync, the broker rejects the write with <b>NotEnoughReplicas</b> instead of keeping a single copy.", bg=WARM, bar=ACC)]

s += [Paragraph("2. Retries: what happens when a send fails", h1),
      Paragraph("Sends fail for ordinary reasons: a leader moved (Day 10), a broker restarted, a network blip. Most of these errors are <b>retriable</b>, "
                "so the producer quietly tries again. Your code only hears about it if the message still can't be delivered in time.", body), Spacer(1, 4),
      table([["Setting", "Default", "Meaning"],
             [M("retries"), "effectively infinite (2147483647)", "How many times to retry. In practice, time is the real limit, not the count."],
             [M("delivery.timeout.ms"), "120000 (2 min)", "Total time allowed for one send, including waiting, retries and backoff. After this the send fails."],
             [M("request.timeout.ms"), "30000 (30 s)", "How long to wait for one broker response before treating it as failed and retrying"],
             [M("retry.backoff.ms"), "100", "Pause between retries"],
             [M("max.in.flight.requests.per.connection"), "5", "How many unacknowledged batches can be in flight to one broker at once"]],
            [78*mm, 32*mm, W-110*mm]), Spacer(1, 4),
      table([["Error type", "Examples", "What the producer does"],
             ["<b>Retriable</b>", "NotLeaderOrFollower, NotEnoughReplicas, timeouts, network errors", "Retries automatically until delivery.timeout.ms runs out"],
             ["<b>Not retriable</b>", "Message too large, serialization error, authorization failure", "Fails right away; your callback gets the error"]],
            [28*mm, (W-28*mm)/2, (W-28*mm)/2])]

s += [KeepTogether([Paragraph("3. The two problems retries cause", h1n),
       table([["Problem", "How it happens"],
              ["<b>Duplicates</b>", "The leader wrote the message, but the ack got lost on the way back. The producer can't tell the difference from a failed write, so it sends again, and the message is stored twice."],
              ["<b>Reordering</b>", "With several batches in flight, batch 1 fails and is retried while batch 2 succeeds. Batch 2 lands first, so messages in the same partition are out of order (Day 7's warning)."]],
             [28*mm, W-28*mm])]), Spacer(1, 4),
      KeepTogether([frame(d_dup()), Paragraph("Figure 2: A lost ack leads to a duplicate, unless the broker can recognise the retry.", cap)])]

s += [Paragraph("4. The idempotent producer", h1),
      Paragraph("<b>Idempotent</b> means doing it twice has the same effect as doing it once. With <b>enable.idempotence=true</b>:", body), Spacer(1, 3),
      table([["Piece", "What it does"],
             ["<b>Producer ID (PID)</b>", "The broker gives each producer instance a unique ID when it starts."],
             ["<b>Sequence number</b>", "The producer numbers every batch it sends to each partition: 0, 1, 2, ..."],
             ["<b>Broker check</b>", "The leader remembers the last sequence numbers per PID and partition. A retry with a number it has already written is acknowledged but <b>not written again</b>. A number that skips ahead is rejected, so batches can't land out of order."]],
            [36*mm, W-36*mm]), Spacer(1, 4),
      table([["Gives you", "Doesn't give you"],
             ["No duplicates from producer retries", "Protection if <b>your app</b> sends the same order twice (e.g. it restarts and re-sends): a new producer gets a new PID"],
             ["Order kept within a partition, even with up to 5 batches in flight", "Anything across partitions or topics, or atomic multi-message writes (that's transactions, coming up later)"],
             ["Safe retries with no code changes", "Duplicate processing on the consumer side (Day 8): consumers still need to be idempotent"]],
            [W/2, W/2]), Spacer(1, 4),
      Paragraph("<b>Requirements:</b> acks=all, retries greater than 0, and max.in.flight.requests.per.connection ≤ 5. "
                "Since Kafka 3.0 the Java client turns idempotence on by default, along with acks=all. "
                "<b>Watch out:</b> the Python confluent-kafka client (built on librdkafka) defaults to acks=all but <b>not</b> idempotence, so set enable.idempotence=true yourself. "
                "In the Java client, setting a conflicting value such as acks=1 quietly turns the default idempotence off; setting acks=1 together with enable.idempotence=true makes the producer refuse to start.", body)]

s += [Paragraph("5. A safe producer setup", h1),
      table([["Setting", "Value", "Why"],
             [M("acks"), "all", "Wait for the in-sync replicas"],
             [M("enable.idempotence"), "true", "No duplicates or reordering from retries"],
             [M("delivery.timeout.ms"), "120000 (default)", "Upper bound on how long a send can keep retrying"],
             [M("max.in.flight.requests.per.connection"), "5 (default)", "Throughput without breaking order (needs idempotence)"],
             ["Topic: " + M("min.insync.replicas"), "2 (with RF 3)", "Makes acks=all mean at least 2 copies"]],
            [78*mm, 30*mm, W-108*mm])]

s += [Paragraph("6. Code", h1),
      Paragraph("<b>Python</b> (confluent-kafka)", h3),
      code("from confluent_kafka import Producer\n\np = Producer({\n    \"bootstrap.servers\": \"localhost:9092\",\n    \"acks\": \"all\",\n    \"enable.idempotence\": True,     # not on by default in librdkafka\n    \"delivery.timeout.ms\": 120000,\n})\n\n"
           "def on_delivery(err, msg):\n    if err:                           # only after retries are used up\n        print(\"FAILED\", msg.key(), err)   # log, alert, or save for replay\n    else:\n        print(\"ok\", msg.topic(), msg.partition(), msg.offset())\n\n"
           "p.produce(\"orders\", key=\"order-7\", value=b'{\"status\":\"paid\"}', on_delivery=on_delivery)\np.poll(0)        # serve delivery callbacks\np.flush()        # before exiting: wait for everything in flight"),
      Paragraph("<b>Java</b>", h3),
      code("Properties props = new Properties();\nprops.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, \"localhost:9092\");\nprops.put(ProducerConfig.ACKS_CONFIG, \"all\");\nprops.put(ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, true);  // default since 3.0\n"
           "props.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class);\nprops.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class);\n\n"
           "try (KafkaProducer<String, String> producer = new KafkaProducer<>(props)) {\n    producer.send(new ProducerRecord<>(\"orders\", \"order-7\", \"{\\\"status\\\":\\\"paid\\\"}\"),\n        (meta, ex) -> {\n            if (ex != null) log.error(\"send failed after retries\", ex);\n            else log.info(\"ok {}-{}@{}\", meta.topic(), meta.partition(), meta.offset());\n        });\n}"), Spacer(1, 3),
      Paragraph("In Spring Boot: spring.kafka.producer.acks=all and spring.kafka.producer.properties.enable.idempotence=true; KafkaTemplate.send() returns a future you should check, the same way as the callback above.", small)]

s += [Paragraph("7. Common mistakes", h1),
      table([["Mistake", "What goes wrong", "Better"],
             ["acks=1 for orders or payments", "A leader crash right after the ack loses messages the app thinks were saved", "acks=all + min.insync.replicas=2"],
             ["acks=all with min.insync.replicas=1", "“all” can mean only the leader; then it dies", "min.insync.replicas=2 on the topic"],
             ["Ignoring the callback or future", "Failures after retries go unnoticed; data silently missing", "Log and alert on send errors; save failed events for replay"],
             ["No flush() before exit", "Messages still in the buffer are lost on shutdown", "flush() (Python) or close() (Java)"],
             ["Assuming idempotence covers app restarts", "Restarted service re-sends; new PID, so duplicates", "Idempotent consumers or transactions"],
             ["retries=0 to “avoid duplicates”", "Every blip becomes lost data", "Keep retries; turn on idempotence"]],
            [40*mm, (W-40*mm)/2, (W-40*mm)/2])]

Q = [("What do acks=0, acks=1 and acks=all mean?",
      "They set when the leader acknowledges a write. acks=0: the producer doesn't wait at all. acks=1: the leader acknowledges once it has written the message, so it's lost if the leader dies before followers copy it. acks=all: the leader waits until every in-sync replica has it. With min.insync.replicas=2 that guarantees at least two copies, so committed data survives a broker failure. acks=all is the default since Kafka 3.0.",
      "Very common", "“Does acks=all wait for all replicas?” (No, for all in-sync replicas. That's why min.insync.replicas matters.)"),
     ("How can a Kafka producer create duplicate messages, and how do you prevent it?",
      "If the leader writes a message but the ack is lost, the producer retries and the message is written twice. The idempotent producer prevents this: each producer has an ID and numbers its batches per partition, so the broker recognises a retry it has already written and skips it. It also keeps order with up to 5 requests in flight.",
      "Very common", None),
     ("Can retries break message ordering?",
      "Yes. With several batches in flight, a failed first batch can be retried after a later batch has succeeded. Without idempotence you'd need max.in.flight.requests.per.connection=1, which hurts throughput. With idempotence, the broker rejects out-of-sequence batches, so order is kept with up to 5 in flight.",
      "Common", None),
     ("Does the idempotent producer give exactly-once delivery?",
      "Only for retries within one producer session and one partition. It doesn't stop duplicates when the application itself re-sends, for example after a restart, and it doesn't cover writes across partitions. For that you need transactions on the producer side and idempotent processing on the consumer side. Tomorrow's topic, delivery semantics, covers the full picture.",
      "Common", None),
     ("What happens if a send keeps failing?",
      "Retriable errors are retried until delivery.timeout.ms (2 minutes by default) runs out; then the callback or future gets the error. Non-retriable errors, like a message that's too large, fail immediately. The application should log and alert on these, and usually save the event somewhere for replay.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("A payment service uses acks=1. After a broker crash, finance finds a few payments that the service logged as “sent” but that never reached the ledger consumer. What happened, and what would you change?",
      "The leader acknowledged the payments and then crashed before its followers copied them. The new leader didn't have them, so they were lost even though the producer got an OK. Switch to acks=all with min.insync.replicas=2 (RF 3), so an ack means at least two brokers have the message. Latency goes up slightly, which is the right trade for payments.", None),
     ("During a network blip, the order-events topic received several duplicate “order created” events. The service is a Python app using confluent-kafka with default settings. Why, and what's the fix?",
      "The acks for some writes were lost and the producer retried, writing them twice. librdkafka doesn't enable idempotence by default, so the broker couldn't recognise the retries. Set enable.idempotence=true. Consumers should still be idempotent too, because app restarts or replays can also cause repeats.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("9. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

quiz = [("RF 3, min.insync.replicas=2, ISR = {1, 2}. Does an acks=all write succeed?", "Yes: two in-sync replicas meet the minimum."),
        ("Same topic, ISR = {1}. acks=all write?", "Rejected with NotEnoughReplicas."),
        ("Same topic, ISR = {1}. acks=1 write?", "Accepted (only the leader is needed), but at risk."),
        ("A send has been retrying for 2 minutes with default settings. What happens next?", "It fails: delivery.timeout.ms reached; the callback gets the error."),
        ("The ack for a batch was lost; idempotence is on. What does the broker do with the retry?", "Acknowledges it without writing a second copy."),
        ("Name two duplicate sources idempotence doesn't stop.", "App re-sends after a restart; consumer reprocessing.")]
s += [KeepTogether([Paragraph("10. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself. If you miss two or more, reread sections 1, 3 and 4.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.55, W*0.45])])]

s += [KeepTogether([Paragraph("11. Recap", h1n),
    table([["Remember", "In one line"],
           ["acks=0 / 1 / all", "No wait / leader wrote it / all in-sync replicas have it"],
           ["acks=all + min ISR 2", "The pair that makes an ack mean at least two copies"],
           ["Retries", "Automatic for retriable errors, bounded by delivery.timeout.ms (2 min)"],
           ["Retry side effects", "Duplicates (lost ack) and reordering (several batches in flight)"],
           ["Idempotent producer", "PID + per-partition sequence numbers; broker skips repeats, keeps order"],
           ["Limits", "Per producer session and partition; not app re-sends, not consumers"],
           ["Defaults", "Java: acks=all + idempotence since 3.0; confluent-kafka: set idempotence yourself"],
           ["Always", "Check the callback/future; flush() or close() before exit"]], [40*mm, W-40*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> explain, step by step, how a lost ack turns into a duplicate, and how the PID and sequence number stop it.<br/>"
        "<b>Next: Kafka Day 12</b>: delivery semantics (at-most-once, at-least-once, exactly-once) and where transactions fit.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Kafka_Day11_Producer_Acks_and_Idempotence.pdf")
build(out, "Kafka Day 11 · Producer Acks and Idempotence", s)
print(preview(out, "/tmp/k11"))
