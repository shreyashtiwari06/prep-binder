from story import *  # run from the tools/ folder
import os

def d_roadmap():
    d = Drawing(DW, 58)
    items = ["The problem", "Edit callers", "Edit the SDK", "Proxy", "Kinds", "Spring trap", "Exercise"]
    w = (DW-6*6)/7
    for i, t in enumerate(items):
        x = i*(w+6)
        f, c = (GREENL, GREEN) if i == 3 else ((REDL, RED) if i in (1, 2) else (PURPL, PURP))
        dbox(d, x, 14, w, 30, t, f, c, fs=7.2, tc=c)
        if i < 6: arrow(d, x+w, 29, x+w+6, 29, GREY, w=0.8, head=3)
    txt(d, DW/2, 3, "red = attempts that fail · green = the pattern", 6.8, GREY)
    return d

def d_proxy():
    d = Drawing(DW, 170)
    dbox(d, 6, 74, 110, 40, "Checkout /\nRefundService", BLUEL, NAVY, fs=7.6, tc=NAVY)
    dbox(d, 150, 64, 140, 60, "CachingFraudProxy\nsame interface:\nscore(customerId)", GREENL, GREEN, fs=7.6, tc=GREEN, bold=True)
    dbox(d, DW-118, 74, 114, 40, "VendorFraudClient\n(slow, ₹0.50/call)", WARM, ACC, fs=7.6, tc=ACC)
    arrow(d, 116, 94, 150, 94, NAVY, w=1.2, head=5)
    arrow(d, 290, 102, DW-118, 102, ACC, w=1.2, head=5)
    txt(d, (290+DW-118)/2, 110, "cache miss only", 6.6, ACC, font="DVB")
    arrow(d, DW-118, 86, 290, 86, GREY, w=1, head=4)
    txt(d, (290+DW-118)/2, 76, "score", 6.6, GREY)
    dbox(d, 167, 6, 106, 32, "cache\n(customerId → score)", LIGHT, GREY, fs=7, tc=GREY)
    d.add(Line(220, 38, 220, 64, strokeColor=GREY, strokeWidth=0.9, strokeDashArray=[3, 2]))
    txt(d, 61, 150, "The caller thinks it's", 7.2, NAVY, font="DVB")
    txt(d, 61, 138, "talking to the real client", 7.2, NAVY, font="DVB")
    txt(d, 220, 150, "The proxy decides IF and WHEN", 7.2, GREEN, font="DVB")
    txt(d, 220, 138, "the real object is called", 7.2, GREEN, font="DVB")
    txt(d, DW-61, 150, "The real subject", 7.2, ACC, font="DVB")
    txt(d, DW-61, 138, "doesn't know about it", 7.2, ACC, font="DVB")
    return d

def d_selfcall():
    d = Drawing(DW, 160)
    half = DW/2-6
    for k, (head, ok) in enumerate([("Call from another bean: works", True), ("this.method() inside the bean: no proxy", False)]):
        x0 = k*(half+12)
        d.add(Rect(x0, 4, half, 150, rx=6, ry=6, fillColor=GREENL if ok else REDL, strokeColor=GREEN if ok else RED))
        txt(d, x0+half/2, 140, head, 8, GREEN if ok else RED, font="DVB")
        if ok:
            dbox(d, x0+10, 84, 74, 34, "Controller", colors.white, NAVY, fs=7.2, tc=NAVY)
            dbox(d, x0+96, 76, 60, 50, "Spring\nproxy\n(begins tx)", colors.white, GREEN, fs=6.9, tc=GREEN)
            dbox(d, x0+168, 84, half-178, 34, "OrderService\nrefund()", colors.white, NAVY, fs=7, tc=NAVY)
            arrow(d, x0+84, 101, x0+96, 101, NAVY, w=1, head=4)
            arrow(d, x0+156, 101, x0+168, 101, NAVY, w=1, head=4)
            txt(d, x0+half/2, 50, "@Transactional runs: the call", 7, GREEN)
            txt(d, x0+half/2, 38, "goes through the proxy", 7, GREEN)
        else:
            d.add(Rect(x0+20, 56, half-40, 70, rx=6, ry=6, fillColor=colors.white, strokeColor=NAVY))
            txt(d, x0+half/2, 112, "OrderService (the real object)", 7.2, NAVY, font="DVB")
            dbox(d, x0+30, 66, 80, 30, "placeOrder()", LIGHT, NAVY, fs=7, tc=NAVY)
            dbox(d, x0+half-110, 66, 80, 30, "@Transactional\nsaveAll()", LIGHT, RED, fs=6.8, tc=RED)
            arrow(d, x0+110, 81, x0+half-110, 81, RED, w=1, head=4)
            txt(d, x0+half/2, 36, "this.saveAll() never leaves the object,", 7, RED)
            txt(d, x0+half/2, 24, "so no transaction is started", 7, RED, font="DVB")
    return d

s = [Paragraph("LLD Day 15", title),
     Paragraph("The Proxy Pattern · told as a story: a slow, expensive API, a refund only admins may run, and a stand-in that controls access", sub), Spacer(1, 8),
     box("<b>How to read these notes:</b> same story format as Decorator and Facade. Answer each <b>THINK FIRST</b> before reading on. "
         "Code is <b>Java and Python side by side</b>. Today also covers a classic Spring interview trap (step 6), which comes straight from this pattern.", bg=TEALL, bar=TEAL), Spacer(1, 6),
     frame(d_roadmap()), Spacer(1, 4)]

s += [step(1, "The problem", "A vendor API that is slow, costs money, and must be guarded"), Spacer(1, 5),
      Paragraph("Your Payment service asks a vendor for a <b>fraud score</b> before charging a card. The vendor's SDK gives you <b>VendorFraudClient.score(customerId)</b>. Three things go wrong:", body), Spacer(1, 3),
      table([["Problem", "Detail"],
             ["Slow", "Each call takes about 800 ms, and checkout calls it on every attempt"],
             ["Costly", "₹0.50 per call; the same customer is scored again and again within minutes"],
             ["Unprotected", "Manual fraud overrides should only be allowed for admins, but any service can call override()"]],
            [30*mm, W-30*mm]), Spacer(1, 5),
      think("You can't edit the vendor's SDK. Where would you add caching and the admin check, without touching every caller?"), Spacer(1, 8)]

s += [KeepTogether([step(2, "Attempt 1: add checks in every caller", "Each service caches and checks roles itself"), Spacer(1, 5),
      code("# checkout_service.py\nscore = cache.get(cid)\nif score is None:\n    score = vendor.score(cid)\n    cache.set(cid, score, ttl=600)\n\n# refund_service.py: the same 4 lines again, plus\nif user.role != \"admin\":\n    raise Forbidden()\nvendor.override(cid, ...)"), Spacer(1, 4),
      verdict(False, "the caching and the role check are copied into every caller; one new caller that forgets the cache doubles the bill, "
              "and one that forgets the role check is a security hole; every caller now knows about caching, which isn't its job.")]), Spacer(1, 8)]

s += [KeepTogether([step(3, "Attempt 2: change the client class itself", "Fork the vendor SDK, or subclass it"), Spacer(1, 5),
      think("Why not subclass VendorFraudClient and add caching in the subclass?"), Spacer(1, 5),
      verdict(False, "you don't own the SDK: a fork breaks on every vendor upgrade, and the class may be final or built by a factory you can't change. "
              "A subclass ties you to that one vendor and mixes three jobs (fetching scores, caching, security) in one class.")]), Spacer(1, 8)]

s += [KeepTogether([step(4, "The Proxy: a stand-in with the same interface", "It decides if and when the real object gets called"), Spacer(1, 5),
      box("<b>The idea in one line:</b> give the caller an object that <b>looks exactly like</b> the real one (same interface), "
          "but <b>controls access</b> to it: it can answer from a cache, delay creating the real object, check permissions, or forward the call to another machine.", bg=PURPL, bar=PURP), Spacer(1, 6),
      frame(d_proxy()), Paragraph("Figure 1: The caching proxy sits between the caller and the vendor client and only forwards cache misses.", cap)]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>a) The interface, and a caching proxy</b>", h3),
      twocode("public interface FraudScorer {\n  int score(String customerId);\n}\n\n// adapter around the vendor SDK (Day 12)\nclass VendorScorer implements FraudScorer {\n  public int score(String id) {\n    return vendorClient.score(id);\n  }\n}\n\n"
              "public class CachingFraudProxy\n    implements FraudScorer {\n  private final FraudScorer real;\n  private final Cache<String, Integer> cache;\n\n  public CachingFraudProxy(FraudScorer real,\n                           Cache<String, Integer> c) {\n    this.real = real; this.cache = c;\n  }\n\n  public int score(String id) {\n    Integer hit = cache.get(id);\n    if (hit != null) return hit;\n    int s = real.score(id);   // only on a miss\n    cache.put(id, s);         // e.g. 10-min TTL\n    return s;\n  }\n}",
              "class FraudScorer(ABC):\n    @abstractmethod\n    def score(self, customer_id: str) -> int:\n        ...\n\n\nclass VendorScorer(FraudScorer):\n    def score(self, customer_id):\n        return vendor_client.score(\n            customer_id)\n\n\n\n"
              "class CachingFraudProxy(FraudScorer):\n    def __init__(self, real: FraudScorer,\n                 ttl_seconds=600):\n        self._real = real\n        self._ttl = ttl_seconds\n        self._cache = {}  # id -> (score, expiry)\n\n\n\n"
              "    def score(self, customer_id):\n        hit = self._cache.get(customer_id)\n        if hit and hit[1] > time.monotonic():\n            return hit[0]\n        s = self._real.score(customer_id)\n        self._cache[customer_id] = (\n            s, time.monotonic() + self._ttl)\n        return s")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>b) A protection proxy for the admin-only action</b>", h3),
      twocode("public class AdminOnlyOverrides\n    implements FraudOverrides {\n  private final FraudOverrides real;\n  private final CurrentUser user;\n  // constructor omitted\n\n  public void override(String id, String why) {\n    if (!user.hasRole(\"ADMIN\"))\n      throw new AccessDeniedException(\n          \"admins only\");\n    real.override(id, why);\n  }\n}",
              "class AdminOnlyOverrides(FraudOverrides):\n    def __init__(self, real, current_user):\n        self._real = real\n        self._user = current_user\n\n\n    def override(self, customer_id, why):\n        if \"admin\" not in self._user.roles:\n            raise PermissionError(\n                \"admins only\")\n        self._real.override(customer_id, why)")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>c) A virtual (lazy) proxy: don't build it until it's needed</b>", h3),
      twocode("class LazyInvoicePdf implements InvoicePdf {\n  private final long orderId;\n  private InvoicePdf real;     // not built yet\n\n  LazyInvoicePdf(long orderId) {\n    this.orderId = orderId;\n  }\n\n  public byte[] bytes() {\n    if (real == null)          // first use only\n      real = PdfRenderer.render(orderId);\n    return real.bytes();\n  }\n}",
              "class LazyInvoicePdf(InvoicePdf):\n    def __init__(self, order_id):\n        self._order_id = order_id\n        self._real = None  # not built yet\n\n\n\n\n    def bytes(self):\n        if self._real is None:  # first use only\n            self._real = render_pdf(\n                self._order_id)\n        return self._real.bytes()")]), Spacer(1, 4),
      Paragraph("Wiring: build <b>CachingFraudProxy(VendorScorer())</b> once at startup and inject it everywhere a FraudScorer is needed. Callers don't change at all.", small), Spacer(1, 4),
      verdict(True, "caching and security each live in one small class (<b>SRP</b>); callers depend only on the interface and never change (<b>DIP</b>, <b>OCP</b>); "
              "the vendor SDK is untouched; and you can switch proxies on or off per environment (no cache in tests, say)."), Spacer(1, 8)]

s += [KeepTogether([step(5, "The kinds of proxy", "Same structure, different reason for controlling access"), Spacer(1, 5),
      table([["Kind", "Controls", "Example"],
             ["<b>Virtual</b> (lazy)", "When the expensive real object is created", "Hibernate/JPA lazy-loaded relations; a big PDF or image loaded on first use"],
             ["<b>Caching</b>", "Whether the real call is needed at all", "Fraud score cache; Spring @Cacheable"],
             ["<b>Protection</b>", "Who may call it", "Admin-only overrides; Spring Security @PreAuthorize"],
             ["<b>Remote</b>", "Where the object really lives", "gRPC/RMI stubs, a REST client that looks like a local interface (Feign)"],
             ["<b>Smart reference / logging</b>", "Extra bookkeeping on each call", "Counting calls, rate limiting, auditing"]],
            [34*mm, 50*mm, W-84*mm])]), Spacer(1, 8)]

s += [step(6, "Where you meet proxies every day (and the Spring trap)", "Frameworks build proxies for you"), Spacer(1, 5),
      table([["Where", "What the proxy does"],
             ["Spring @Transactional, @Cacheable, @Async, @PreAuthorize", "At startup Spring wraps your bean in a proxy that starts the transaction, checks the cache, runs on another thread or checks roles, then calls your method"],
             ["Hibernate / JPA lazy loading", "order.getItems() returns a proxy collection; the SELECT runs on first access. Outside a session you get LazyInitializationException"],
             ["Java dynamic proxies", "java.lang.reflect.Proxy creates a proxy for any interface at runtime; this is how Spring Data repositories and Feign clients work"],
             ["Python SQLAlchemy", "Lazy relationships load on first attribute access, the same idea as Hibernate"],
             ["Python unittest.mock", "A Mock stands in for a real object with the same attributes and records every call"]],
            [62*mm, W-62*mm]), Spacer(1, 6),
      KeepTogether([think("OrderService.placeOrder() calls this.saveAll(), and saveAll() is marked @Transactional. Does saveAll() run in a transaction?"), Spacer(1, 5),
      frame(d_selfcall()), Paragraph("Figure 2: Spring's features live in the proxy. A call from inside the same object skips the proxy.", cap)]), Spacer(1, 4),
      box("<b>Answer: no.</b> The call this.saveAll() goes straight to the real object, so the proxy never sees it and no transaction starts (same for @Cacheable, @Async). "
          "Fixes: put @Transactional on the method that's called from outside (placeOrder), or move saveAll() into another bean and inject it. "
          "This “self-invocation” problem is one of the most common Spring interview questions, and now you know why it happens.", bg=WARM, bar=ACC), Spacer(1, 8)]

s += [KeepTogether([Paragraph("Proxy vs its look-alikes", h1n),
      table([["", "Proxy", "Decorator", "Adapter", "Facade"],
             ["Goal", "Control access", "Add behaviour", "Make an interface fit", "Simplify a subsystem"],
             ["Interface", "Same as the real object", "Same", "Different", "New, simpler"],
             ["Stacking", "Usually one", "Many layers", "One", "One"],
             ["Who creates it", "Often a framework or factory; client may not know", "The client, by choice", "Wiring code", "Wiring code"],
             ["Example", "CachingFraudProxy, @Transactional", "Logging + Retry gateway", "Vendor SDK → FraudScorer", "OrderFacade"]],
            [24*mm, (W-24*mm)/4, (W-24*mm)/4, (W-24*mm)/4, (W-24*mm)/4])]), Spacer(1, 4),
      Paragraph("Proxy and Decorator have the same structure. The difference is intent: a decorator <b>adds</b> something to every call; a proxy <b>decides whether and how</b> the call reaches the real object.", small), Spacer(1, 6),
      KeepTogether([Paragraph("Pitfalls", h1n),
      table([["Pitfall", "What goes wrong", "Avoid it by"],
             ["Stale cache", "A caching proxy returns old data after it changed", "A sensible TTL; invalidate on writes; don't cache what must be fresh"],
             ["Self-invocation (Spring)", "@Transactional / @Cacheable silently ignored", "Call through the proxy: another bean or the outer method"],
             ["Lazy loading outside a session", "LazyInitializationException, or N+1 queries", "Fetch what you need in the query (JOIN FETCH), or map to DTOs inside the transaction"],
             ["Hiding remote calls", "A remote proxy looks local, so people call it in loops", "Name it clearly; batch calls; set timeouts"],
             ["Not thread-safe", "Two threads both build the lazy object or both miss the cache", "Synchronise creation, or use a thread-safe cache"]],
            [34*mm, (W-34*mm)/2, (W-34*mm)/2])])]

Q = [("What is the Proxy pattern? Name some types.",
      "A structural pattern where a stand-in object with the same interface as the real one controls access to it. Types: virtual (lazy creation), caching, protection (permission checks), remote (stub for an object elsewhere) and smart reference (logging, counting, rate limiting).",
      "Very common", "“Where have you seen one?” (Spring @Transactional and @Cacheable are proxies; Hibernate lazy collections; gRPC stubs.)"),
     ("Why doesn't @Transactional work when a method calls another method in the same class?",
      "Spring implements @Transactional with a proxy around the bean. A call from outside goes through the proxy, which starts the transaction. this.method() inside the bean goes straight to the real object, so the proxy is skipped. Fix: annotate the outer method, or move the inner method into another bean.",
      "Very common", "“Does the same apply to @Async and @Cacheable?” (Yes, for the same reason.)"),
     ("Proxy vs Decorator?",
      "Same structure (same interface, wraps an object). A decorator adds behaviour and is often stacked, chosen by the client. A proxy controls access (caching, lazy creation, security, remote), usually one, often created by a framework without the client knowing.",
      "Common", None),
     ("What is LazyInitializationException and how is it related to proxies?",
      "Hibernate returns a proxy for lazy relations; the real data is loaded on first access, which needs an open session. If you touch it after the transaction has closed (e.g. while building the JSON response), Hibernate can't load it and throws. Fix: fetch what you need in the query (JOIN FETCH, entity graph) or map to DTOs inside the transaction.",
      "Common", None),
     ("How would you add caching to a third-party client you can't modify?",
      "Wrap it in a caching proxy that implements the same interface, checks a cache (with a TTL) and only calls the real client on a miss. Inject the proxy everywhere instead of the raw client.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

s += [KeepTogether([step("TRY IT", "Your turn: the rate-limited SMS client", "Try it for 15 minutes before looking at the solution"), Spacer(1, 5),
      box("Your Notification service uses an <b>SmsSender</b> with <b>send(phone, text)</b>. The SMS provider allows <b>at most 5 messages per second</b>; above that it rejects messages and may block your account.<br/><br/>"
          "<b>Design it:</b> a proxy that keeps callers under the limit without changing them. What does it do when the limit is reached: wait, reject or queue? What's the simplest way to count “per second”?<br/>"
          "<b>Hint:</b> remember the time of the last 5 sends.", bg=PURPL, bar=PURP)]),
      PageBreak(),
      Paragraph("Solution", h1n),
      Paragraph("A rate-limiting proxy keeps the timestamps of recent sends. If 5 were sent in the last second, it waits until the oldest is more than a second old, then forwards the call. "
                "Waiting is fine for a background worker; for a user-facing request you'd reject or queue instead.", body), Spacer(1, 4),
      twocode("public class RateLimitedSms implements SmsSender {\n  private final SmsSender real;\n  private final int max = 5;\n  private final Deque<Long> sent =\n      new ArrayDeque<>();\n\n  public RateLimitedSms(SmsSender real) {\n    this.real = real;\n  }\n\n"
              "  public synchronized void send(\n      String phone, String text) {\n    long now = System.nanoTime();\n    long sec = 1_000_000_000L;\n    while (!sent.isEmpty()\n        && now - sent.peekFirst() >= sec)\n      sent.pollFirst();       // > 1 s old\n    if (sent.size() >= max) {\n      long waitNs = sec - (now - sent.peekFirst());\n      try {\n        Thread.sleep(waitNs / 1_000_000);\n      } catch (InterruptedException e) {\n        Thread.currentThread().interrupt();\n        throw new IllegalStateException(e);\n      }\n      sent.pollFirst();\n    }\n    sent.addLast(System.nanoTime());\n    real.send(phone, text);\n  }\n}",
              "class RateLimitedSms(SmsSender):\n    def __init__(self, real: SmsSender,\n                 max_per_sec=5):\n        self._real = real\n        self._max = max_per_sec\n        self._sent = collections.deque()\n        self._lock = threading.Lock()\n\n\n\n"
              "    def send(self, phone, text):\n        with self._lock:\n            now = time.monotonic()\n            while (self._sent\n                   and now - self._sent[0] >= 1):\n                self._sent.popleft()  # > 1 s old\n            if len(self._sent) >= self._max:\n                wait = 1 - (now - self._sent[0])\n                time.sleep(wait)\n                self._sent.popleft()\n            self._sent.append(time.monotonic())\n        self._real.send(phone, text)"), Spacer(1, 4),
      Paragraph("<b>Discuss together:</b> with 4 app instances, each allows 5 per second, so the provider sees 20. What would you change? "
                "(Keep the counter in Redis, as in the rate-limiter HLD scenario, or send all SMS through one queue consumer.)", small), Spacer(1, 10)]

card = Table([[Paragraph("<b>CHEAT CARD · Proxy</b>", ParagraphStyle("cc", parent=body, fontSize=13, textColor=colors.white))],
              [Paragraph("<b>What:</b> a stand-in with the <b>same interface</b> that controls access to the real object.<br/>"
                         "<b>Kinds:</b> virtual (lazy) · caching · protection · remote · smart reference (logging, counting, rate limiting).<br/>"
                         "<b>Why:</b> add access control without touching callers or the real class (which you may not own).<br/>"
                         "<b>Principles:</b> SRP, OCP, DIP; callers only know the interface.<br/>"
                         "<b>Real examples:</b> Spring @Transactional/@Cacheable/@Async proxies, Hibernate lazy loading, java.lang.reflect.Proxy, Feign, gRPC stubs, unittest.mock.<br/>"
                         "<b>Spring trap:</b> this.method() skips the proxy, so @Transactional on it is ignored.<br/>"
                         "<b>Hibernate trap:</b> touching a lazy proxy after the session closed → LazyInitializationException.<br/>"
                         "<b>vs Decorator:</b> same shape; decorator adds behaviour and stacks, proxy controls access.<br/>"
                         "<b>Gotchas:</b> stale caches, thread safety of lazy creation, remote calls that look local.<br/>"
                         "<b>Interview one-liner:</b> “A proxy decides whether and how a call reaches the real object: that's how Spring adds transactions, and why self-invocation skips them.”", body)]],
             colWidths=[W])
card.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), TEAL), ("BACKGROUND", (0, 1), (-1, 1), TEALL), ("BOX", (0, 0), (-1, -1), 1.2, TEAL),
                          ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
s += [KeepTogether([card, Spacer(1, 8),
      box("<b>Next warm-up recall:</b> explain the Spring self-invocation problem with Figure 2, from memory.<br/>"
          "<b>Next in LLD:</b> Composite and Bridge, then the behavioural patterns.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "LLD_Day15_Proxy_Pattern.pdf")
build(out, "LLD Day 15 · Proxy Pattern", s)
print(preview(out, "/tmp/l15"))
