from common import *  # run from the tools/ folder
import os

def d_setup():
    d = Drawing(DW, 170)
    d.add(Rect(4, 8, DW-8, 154, rx=8, ry=8, fillColor=LIGHT, strokeColor=LINE))
    txt(d, 20, 148, "Your laptop", 8.4, NAVY, anchor="start", font="DVB")
    dbox(d, 18, 92, 118, 36, "Terminal\n(docker exec ... CLI)", colors.white, NAVY, fs=7.4, tc=NAVY)
    dbox(d, 18, 34, 118, 36, "Python / Java app\n(Day 15)", colors.white, NAVY, fs=7.4, tc=NAVY)
    d.add(Rect(230, 22, DW-248, 118, rx=8, ry=8, fillColor=BLUEL, strokeColor=NAVY, strokeWidth=1.1))
    txt(d, 230+(DW-248)/2, 126, "Docker container: kafka (apache/kafka image)", 7.8, NAVY, font="DVB")
    dbox(d, 246, 40, 100, 66, "Broker\nlistener :9092\n(clients)", GREENL, GREEN, fs=7.4, tc=GREEN)
    dbox(d, 356, 40, 100, 66, "Controller\nlistener :9093\n(KRaft, internal)", WARM, ACC, fs=7.4, tc=ACC)
    arrow(d, 136, 52, 246, 66, NAVY, w=1.1, head=5)
    txt(d, 190, 68, "localhost:9092", 7, NAVY, font="DVB")
    arrow(d, 136, 110, 246, 90, GREY, w=1, dash=[3, 2], head=5)
    txt(d, 190, 108, "docker exec", 7, GREY)
    txt(d, 230+(DW-248)/2, 30, "one node does both roles: process.roles=broker,controller", 6.9, GREY)
    return d

def d_listeners():
    d = Drawing(DW, 165)
    half = DW/2-6
    for k, (head, adv, ok) in enumerate([("advertised = localhost:9092", "localhost:9092", True), ("advertised = kafka:9092", "kafka:9092", False)]):
        x0 = k*(half+12)
        d.add(Rect(x0, 4, half, 155, rx=6, ry=6, fillColor=GREENL if ok else REDL, strokeColor=GREEN if ok else RED))
        txt(d, x0+half/2, 144, head, 8.2, GREEN if ok else RED, font="DVB")
        dbox(d, x0+12, 92, 80, 34, "App on\nlaptop", colors.white, NAVY, fs=7.3, tc=NAVY)
        dbox(d, x0+half-92, 92, 80, 34, "Broker", colors.white, NAVY, fs=7.3, tc=NAVY)
        arrow(d, x0+92, 118, x0+half-92, 118, NAVY, w=1, head=4)
        txt(d, x0+half/2, 132, "1 connect to the bootstrap address", 6.8, NAVY)
        arrow(d, x0+half-92, 100, x0+92, 100, GREY, w=1, head=4)
        txt(d, x0+half/2, 80, "2 metadata says: use " + adv, 6.8, GREY)
        if ok:
            txt(d, x0+half/2, 58, "3 app connects to localhost:9092", 7, GREEN, font="DVB")
            txt(d, x0+half/2, 44, "the laptop can reach it: works", 7, GREEN)
        else:
            txt(d, x0+half/2, 58, "3 app tries kafka:9092", 7, RED, font="DVB")
            txt(d, x0+half/2, 44, "the laptop can't resolve 'kafka': fails", 7, RED)
            txt(d, x0+half/2, 22, "(fine for apps INSIDE Docker's network)", 6.6, GREY)
    return d

def lab(n, title_, goal, cmds, expect):
    return KeepTogether([Paragraph(f"<b>Lab {n}: {title_}</b>", h3), Paragraph(goal, small), Spacer(1, 2), code(cmds), Spacer(1, 2),
                         box("<b>What you should see:</b> " + expect, bg=GREENL, bar=GREEN), Spacer(1, 6)])

K = "docker exec -it kafka /opt/kafka/bin/"

s = [Paragraph("Kafka Day 14", title),
     Paragraph("Hands-on  ·  Kafka in Docker (KRaft)  ·  Listeners  ·  CLI: topics, produce, consume, consumer groups, lag, offset reset", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> run a real Kafka broker on your laptop and use it from the command line. Everything from Days 4–13 (topics, partitions, keys, offsets, "
         "consumer groups, retention) becomes something you can see. Do the labs in order; each takes 3–5 minutes. "
         "You need Docker Desktop (Windows/Mac) or Docker Engine (Linux). Allow about 45 minutes.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [KeepTogether([Paragraph("1. What you're building", h1n), frame(d_setup()),
       Paragraph("Figure 1: One container running a single KRaft node (broker + controller). Your terminal reaches it with docker exec; your apps reach it on localhost:9092.", cap)])]

s += [Paragraph("2. docker-compose.yml", h1),
      Paragraph("Create an empty folder, save this as <b>docker-compose.yml</b>, and run <b>docker compose up -d</b> in that folder.", body), Spacer(1, 3),
      code("services:\n  kafka:\n    image: apache/kafka:4.1.0          # official image; any 4.x works\n    container_name: kafka\n    ports:\n      - \"9092:9092\"\n    environment:\n      KAFKA_NODE_ID: 1\n      KAFKA_PROCESS_ROLES: broker,controller\n"
           "      KAFKA_LISTENERS: PLAINTEXT://:9092,CONTROLLER://:9093\n      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://localhost:9092\n      KAFKA_CONTROLLER_LISTENER_NAMES: CONTROLLER\n"
           "      KAFKA_LISTENER_SECURITY_PROTOCOL_MAP: CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT\n      KAFKA_CONTROLLER_QUORUM_VOTERS: 1@localhost:9093\n"
           "      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 1          # only 1 broker\n      KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR: 1\n      KAFKA_TRANSACTION_STATE_LOG_MIN_ISR: 1\n"
           "      KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS: 0\n      KAFKA_NUM_PARTITIONS: 3"), Spacer(1, 3),
      table([["Setting", "Meaning (links back to earlier days)"],
             [M("PROCESS_ROLES: broker,controller"), "Combined KRaft node (Day 13). Fine for a laptop, not for production"],
             [M("LISTENERS"), "Ports the broker opens: 9092 for clients, 9093 for the controller quorum"],
             [M("ADVERTISED_LISTENERS"), "The address the broker tells clients to use (next section). The #1 cause of “can't connect”"],
             [M("CONTROLLER_QUORUM_VOTERS"), "Who votes in the Raft quorum: just this node (id 1)"],
             [M("..._REPLICATION_FACTOR: 1"), "Internal topics (__consumer_offsets, transactions) default to 3 replicas; with one broker they must be 1"]],
            [62*mm, W-62*mm])]

s += [KeepTogether([Paragraph("3. Listeners: why “can't connect” happens", h1n),
       Paragraph("A client first connects to the <b>bootstrap</b> address, then the broker replies with metadata that says “talk to me at <b>advertised.listeners</b>”. "
                 "The client then uses <b>that</b> address. If it isn't reachable from where the client runs, the client fails even though the first connection worked.", body), Spacer(1, 4),
       frame(d_listeners()), Paragraph("Figure 2: The advertised address must be reachable from the client. Apps in other containers need a second listener (e.g. kafka:29092).", cap)])]

s += [Paragraph("4. The labs", h1),
      Paragraph("Every Kafka CLI tool lives in /opt/kafka/bin inside the container, so each command starts with <b>docker exec -it kafka /opt/kafka/bin/</b>. "
                "Open two or three terminal windows; some labs need them side by side. "
                "<b>Windows PowerShell:</b> replace the \\ at the end of each line with a backtick (`), or type the command on one line.", body), Spacer(1, 4),
      lab(1, "Start and check the broker", "Start the container and confirm it's healthy.",
          "docker compose up -d\ndocker logs kafka | tail -5\n" + K + "kafka-topics.sh --bootstrap-server localhost:9092 --list",
          "the logs end with a line like “Kafka Server started”, and --list prints nothing (no topics yet)."),
      lab(2, "Create and describe a topic", "Create the orders topic with 3 partitions and look at its leaders (Days 7 and 10).",
          K + "kafka-topics.sh \\\n  --bootstrap-server localhost:9092 \\\n  --create --topic orders --partitions 3 --replication-factor 1\n\n"
          + K + "kafka-topics.sh \\\n  --bootstrap-server localhost:9092 \\\n  --describe --topic orders",
          "three rows, one per partition, each with Leader: 1, Replicas: 1, Isr: 1. With one broker there is nothing to replicate to; on a 3-broker cluster you'd see three replica ids."),
      lab(3, "Produce messages with keys", "Send keyed messages; the key decides the partition (Day 5).",
          K + "kafka-console-producer.sh \\\n  --bootstrap-server localhost:9092 \\\n  --topic orders --property parse.key=true --property key.separator=:\n\n"
          "> u1:order-101\n> u2:order-102\n> u1:order-103\n> u3:order-104\n(Ctrl+C to stop)",
          "no output; each line you type is sent. u1's two orders go to the same partition."),
      lab(4, "Consume and see partitions and offsets", "Read everything back, showing where each message lives.",
          K + "kafka-console-consumer.sh \\\n  --bootstrap-server localhost:9092 \\\n  --topic orders --from-beginning \\\n  --property print.key=true --property print.partition=true \\\n  --property print.offset=true",
          "lines like “Partition:2 Offset:0 u1 order-101”. Both u1 orders show the same partition. Order is kept within a partition, not across them (Day 7)."),
      lab(5, "Two consumers in one group", "Watch Kafka split partitions between consumers (Day 9). Use two terminals.",
          "# terminal A and terminal B, the same command:\n" + K + "kafka-console-consumer.sh \\\n  --bootstrap-server localhost:9092 \\\n  --topic orders --group order-svc --property print.partition=true\n\n"
          "# terminal C: produce a few more keyed messages (Lab 3)",
          "each message appears in only ONE of the two consumers. Stop consumer A and the next messages all go to B: that's a rebalance."),
      lab(6, "Check lag", "The single most useful command in production.",
          "# stop both consumers, then produce 5 more messages, then:\n" + K + "kafka-consumer-groups.sh \\\n  --bootstrap-server localhost:9092 \\\n  --describe --group order-svc",
          "one row per partition with CURRENT-OFFSET, LOG-END-OFFSET and LAG. LAG = log end − committed offset = messages not yet processed. Your 5 new messages show up as lag."),
      lab(7, "Reset offsets (replay)", "Make the group read everything again (Day 8). The group must have no running consumers.",
          K + "kafka-consumer-groups.sh \\\n  --bootstrap-server localhost:9092 \\\n  --group order-svc --topic orders --reset-offsets --to-earliest --dry-run\n\n"
          "# looks right? run it for real:\n" + K + "kafka-consumer-groups.sh \\\n  --bootstrap-server localhost:9092 \\\n  --group order-svc --topic orders --reset-offsets --to-earliest --execute",
          "--dry-run prints the new offsets (all 0) without changing anything; --execute applies them. Start a consumer in the group and every message is read again. "
          "Other options: --to-latest, --to-offset 5, --shift-by -2, --to-datetime."),
      lab(8, "Retention and a compacted topic", "Try Day 13 for real.",
          K + "kafka-configs.sh \\\n  --bootstrap-server localhost:9092 --alter \\\n  --entity-type topics --entity-name orders --add-config retention.ms=86400000\n\n"
          + K + "kafka-topics.sh \\\n  --bootstrap-server localhost:9092 --create \\\n  --topic user-profiles --partitions 1 --replication-factor 1 \\\n  --config cleanup.policy=compact",
          "the first command says the config was updated; --describe on the topic shows retention.ms=86400000. The second creates a compacted topic you'll use on Day 15."),
      lab(9, "Clean up", "Stop everything. -v also deletes the stored data.",
          "docker compose down        # stop, keep data\ndocker compose down -v     # stop and delete data",
          "the container is removed. Run docker compose up -d again any time to start over.")]

s += [KeepTogether([Paragraph("5. Quick connectivity check from code", h1n),
       Paragraph("Full producers and consumers are Day 15. For now, just prove your app can reach the broker and list topics.", body), Spacer(1, 3),
       Paragraph("<b>Python</b> (pip install confluent-kafka)", h3),
       code("from confluent_kafka.admin import AdminClient\n\nadmin = AdminClient({\"bootstrap.servers\": \"localhost:9092\"})\nmeta = admin.list_topics(timeout=5)\nprint(sorted(meta.topics))     # ['__consumer_offsets', 'orders', 'user-profiles']"),
       Paragraph("<b>Java</b> (org.apache.kafka:kafka-clients)", h3),
       code("try (Admin admin = Admin.create(Map.of(\"bootstrap.servers\", \"localhost:9092\"))) {\n    Set<String> topics = admin.listTopics().names().get(5, TimeUnit.SECONDS);\n    System.out.println(topics);   // [orders, user-profiles]\n}")]),
      Paragraph("Java's listTopics() hides internal topics like __consumer_offsets by default; Python's list_topics() shows them.", small)]

s += [Paragraph("6. Command cheat sheet", h1),
      table([["Task", "Command (after docker exec -it kafka /opt/kafka/bin/)"],
             ["List topics", M("kafka-topics.sh --bootstrap-server localhost:9092 --list")],
             ["Describe a topic", M("kafka-topics.sh ... --describe --topic orders")],
             ["Add partitions", M("kafka-topics.sh ... --alter --topic orders --partitions 6")],
             ["Produce with keys", M("kafka-console-producer.sh ... --property parse.key=true --property key.separator=:")],
             ["Consume from start", M("kafka-console-consumer.sh ... --from-beginning")],
             ["List groups", M("kafka-consumer-groups.sh ... --list")],
             ["Lag of a group", M("kafka-consumer-groups.sh ... --describe --group order-svc")],
             ["Replay a group", M("kafka-consumer-groups.sh ... --reset-offsets --to-earliest --execute")],
             ["Change topic config", M("kafka-configs.sh ... --alter --entity-type topics --entity-name orders --add-config k=v")],
             ["Delete a topic", M("kafka-topics.sh ... --delete --topic orders")]],
            [32*mm, W-32*mm])]

s += [KeepTogether([Paragraph("7. Troubleshooting", h1n),
      table([["You see", "Why", "Fix"],
             ["Connection refused / app hangs connecting", "Container not running, or advertised.listeners not reachable from the app", "docker ps; check ADVERTISED_LISTENERS (section 3)"],
             ["Replication factor larger than available brokers", "You asked for --replication-factor 3 with one broker", "Use 1 locally"],
             ["Consumer prints nothing", "No --from-beginning, or the group already committed past the old messages", "Add --from-beginning, or use a new group, or reset offsets"],
             ["Reset fails: group is not empty / still active", "A consumer in the group is still running", "Stop all consumers in the group first"],
             ["Port 9092 is already allocated", "Another Kafka or container uses the port", "Stop it, or map \"9094:9092\" and connect on 9094 (and update advertised.listeners)"],
             ["Messages out of order", "They're on different partitions", "Use the same key for messages that must stay in order"]],
            [42*mm, (W-42*mm)/2, (W-42*mm)/2])])]

Q = [("How do you check consumer lag?",
      "kafka-consumer-groups.sh --describe --group <name>. For each partition it shows the committed offset, the log-end offset and LAG = log end − committed. In production the same numbers come from monitoring (Burrow, Kafka exporter + Prometheus/Grafana, or the cloud provider's metrics), with alerts when lag keeps growing.",
      "Very common", "“Lag keeps growing. What do you check?” (Are consumers alive and not stuck rebalancing; is processing slow; are there more partitions than consumers you could add; is one partition hot because of a skewed key.)"),
     ("What is advertised.listeners?",
      "The address a broker gives clients in its metadata response. Clients connect to the bootstrap address first, then to the advertised address, so it must be reachable from wherever the client runs. Wrong values are the most common reason clients can connect once and then fail, especially with Docker.",
      "Common", None),
     ("How do you replay messages for a consumer group?",
      "Stop the group's consumers, then kafka-consumer-groups.sh --reset-offsets with --to-earliest, --to-offset, --shift-by or --to-datetime, first with --dry-run and then --execute. When the consumers start again they read from the new offsets. Their processing must be idempotent, because they'll see messages they've seen before.",
      "Common", None),
     ("--from-beginning didn't show old messages. Why?",
      "--from-beginning only applies when the group has no committed offset. If you pass a --group that already committed, the consumer starts from the committed offset. Use a new group name or reset the offsets.",
      "Good to know", None),
     ("Why is a single combined node fine locally but not in production?",
      "One node is both the only broker and the only controller, so any restart takes the whole cluster down and nothing is replicated. Production uses at least 3 brokers (replication factor 3, min.insync.replicas 2) and separate controllers (usually 3).",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("Your order service runs in Docker Compose next to Kafka. From your laptop the CLI works, but the order-service container logs “Connection to node 1 (localhost/127.0.0.1:9092) could not be established”. Why?",
      "The broker advertises localhost:9092. Inside the order-service container, localhost means that container itself, not Kafka. Add a second listener for the Docker network, e.g. INTERNAL://kafka:29092 advertised as kafka:29092, and point the service at kafka:29092, while your laptop keeps using localhost:9092. Trade-off: two listeners to configure and secure, but each client gets an address it can reach.", None),
     ("After a bad deploy, the payment consumer processed 2 hours of events wrongly. The bug is fixed. How do you reprocess those events?",
      "Stop the consumer group, reset its offsets to just before the bad deploy with --reset-offsets --to-datetime (dry-run first), deploy the fix, and start it again. This only works if the messages are still within retention and if processing is idempotent, because events before the bug started may be seen again. Trade-off: replay is quick, but side effects (emails, payments) need idempotency keys or they'll happen twice.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("9. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

quiz = [("Which tool shows consumer lag?", "kafka-consumer-groups.sh --describe --group ..."),
        ("Lag formula?", "Log-end offset − committed offset."),
        ("Two consumers, same group, 3 partitions: does each see every message?", "No, each partition goes to one consumer."),
        ("What must be true before resetting a group's offsets?", "No consumers in the group are running."),
        ("App in another container can't reach localhost:9092. Why?", "localhost is that container; add a listener like kafka:29092."),
        ("Why replication factor 1 locally?", "There's only one broker to hold replicas.")]
s += [KeepTogether([Paragraph("10. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.58, W*0.42])])]

s += [KeepTogether([Paragraph("11. Recap", h1n),
    table([["Remember", "In one line"],
           ["Local Kafka", "One apache/kafka container, KRaft combined mode, port 9092"],
           ["advertised.listeners", "The address clients are told to use; must be reachable from the client"],
           ["Topics", "kafka-topics.sh --create / --describe (leaders, replicas, ISR)"],
           ["Keys", "Same key → same partition → ordered"],
           ["Groups", "Partitions are split between consumers in a group; stopping one triggers a rebalance"],
           ["Lag", "kafka-consumer-groups.sh --describe; LAG = log end − committed"],
           ["Replay", "--reset-offsets --dry-run, then --execute, with consumers stopped"],
           ["Cleanup", "docker compose down -v"]], [42*mm, W-42*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> without notes, write the commands to create a topic, produce keyed messages and check a group's lag.<br/>"
        "<b>Next: Kafka Day 15</b>: write a real producer and consumer in Python and Java against this broker.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Kafka_Day14_Docker_and_CLI.pdf")
build(out, "Kafka Day 14 · Hands-on: Docker and CLI", s)
print(preview(out, "/tmp/k14"))
