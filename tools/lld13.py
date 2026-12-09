from common import *  # run from the tools/ folder
import os

TEAL = colors.HexColor("#117A65"); TEALL = colors.HexColor("#E8F6F3")
codest = ParagraphStyle("c2", fontName="DVM", fontSize=7.5, leading=10.4, textColor=colors.HexColor("#1b1b1b"))

def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>").replace("  ", "&nbsp;&nbsp;")

def step(n, head, tag):
    t = Table([[Paragraph(f'<font color="white"><b>{("STEP " + str(n)) if isinstance(n, int) else n}</b></font>', ParagraphStyle("sn", parent=body, alignment=1, fontSize=10)),
                Paragraph(f'<b>{head}</b><br/><font size="8.6" color="#5A6472">{tag}</font>', ParagraphStyle("sh", parent=body, fontSize=13, leading=17, textColor=PURP))]],
              colWidths=[22*mm, W-22*mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), PURP), ("BACKGROUND", (1, 0), (1, 0), PURPL), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return t

def think(q):
    t = Table([[Paragraph('<font color="white"><b>THINK<br/>FIRST</b></font>', ParagraphStyle("tf", parent=small, alignment=1, textColor=colors.white, fontSize=8)),
                Paragraph(q + ' <font color="#5A6472"><i>Pause and answer before reading on.</i></font>', body)]], colWidths=[18*mm, W-18*mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), ACC), ("BACKGROUND", (1, 0), (1, 0), WARM), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t

def verdict(good, html):
    return box(("<b>What we gained:</b> " if good else "<b>Why it breaks down:</b> ") + html, bg=GREENL if good else REDL, bar=GREEN if good else RED)

def twocode(java, py, hj="Java", hp="Python"):
    hs = ParagraphStyle("hc", parent=small, fontName="DVB", textColor=colors.white)
    t = Table([[Paragraph(hj, hs), Paragraph(hp, hs)], [Paragraph(esc(java), codest), Paragraph(esc(py), codest)]], colWidths=[W/2, W/2])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#B0661A")), ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#2E6DA4")),
                           ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F7F7F9")), ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("INNERGRID", (0, 0), (-1, -1), 0.6, LINE),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t

def d_roadmap():
    d = Drawing(DW, 58)
    items = ["The problem", "Flags", "Inheritance", "Wrapping", "Order", "Real world", "Exercise"]
    w = (DW-6*6)/7
    for i, t in enumerate(items):
        x = i*(w+6)
        f, c = (GREENL, GREEN) if i == 3 else ((REDL, RED) if i in (1, 2) else (PURPL, PURP))
        dbox(d, x, 14, w, 30, t, f, c, fs=7.2, tc=c)
        if i < 6: arrow(d, x+w, 29, x+w+6, 29, GREY, w=0.8, head=3)
    txt(d, DW/2, 3, "red = attempts that fail · green = the pattern", 6.8, GREY)
    return d

def d_explosion():
    d = Drawing(DW, 175)
    dbox(d, DW/2-80, 132, 160, 32, "RazorpayGateway", LIGHT, NAVY, fs=8.2, tc=NAVY)
    r1 = ["LoggingGateway", "RetryGateway", "MetricsGateway"]
    r2 = ["Logging+Retry", "Logging+Metrics", "Retry+Metrics", "Logging+Retry+Metrics"]
    w1 = 120; g1 = (DW-3*w1)/2
    for i, t in enumerate(r1):
        x = i*(w1+g1); dbox(d, x, 76, w1, 28, t, REDL, RED, fs=7.4, tc=RED)
        d.add(Line(DW/2, 132, x+w1/2, 104, strokeColor=GREY, strokeWidth=0.7))
    w2 = 112; g2 = (DW-4*w2)/3
    for i, t in enumerate(r2):
        x = i*(w2+g2); dbox(d, x, 22, w2, 28, t, REDL, RED, fs=7.2, tc=RED)
        d.add(Line(DW/2, 132, x+w2/2, 50, strokeColor=FADE, strokeWidth=0.6))
    txt(d, DW/2, 6, "3 features = 7 subclasses · 4 features = 15 · 5 features = 31. And all of it again for Stripe.", 7.3, RED, font="DVB")
    return d

def d_onion():
    d = Drawing(DW, 182)
    rings = [(4, 6, 300, 170, "MetricsGateway: time the call, count failures", PURPL, PURP),
             (20, 18, 268, 132, "LoggingGateway: log before and after", BLUEL, NAVY),
             (36, 30, 236, 94, "RetryGateway: retry timeouts up to 3 times", GREENL, GREEN)]
    for x, y, w, h, lab, f, c in rings:
        d.add(Rect(x, y, w, h, rx=10, ry=10, fillColor=f, strokeColor=c, strokeWidth=1.2))
        txt(d, x+w/2, y+h-13, lab, 7.2, c, font="DVB")
    dbox(d, 60, 44, 188, 36, "RazorpayGateway\n(the real HTTP call)", colors.white, ACC, fs=7.6, tc=ACC)
    x = 316
    arrow(d, x, 128, x+40, 128, NAVY, w=1.2, head=5)
    txt(d, x+46, 125, "charge() travels inward", 7.3, NAVY, anchor="start", font="DVB")
    arrow(d, x+40, 92, x, 92, GREEN, w=1.2, head=5)
    txt(d, x+46, 89, "Receipt travels outward", 7.3, GREEN, anchor="start", font="DVB")
    txt(d, x, 60, "Every layer has the SAME interface", 7.2, GREY, anchor="start")
    txt(d, x, 48, "(PaymentGateway), so the caller can't", 7.2, GREY, anchor="start")
    txt(d, x, 36, "tell how many layers there are.", 7.2, GREY, anchor="start")
    return d

def d_uml():
    d = Drawing(DW, 205)
    dbox(d, DW/2-95, 156, 190, 40, "«interface» PaymentGateway\n+ charge(orderId, paise): Receipt", LIGHT, NAVY, fs=7.6, tc=NAVY)
    dbox(d, 6, 92, 140, 36, "RazorpayGateway\n(real work)", WARM, ACC, fs=7.6, tc=ACC)
    dbox(d, DW-200, 88, 194, 44, "GatewayDecorator (abstract)\n- inner: PaymentGateway", PURPL, PURP, fs=7.6, tc=PURP)
    arrow(d, 76, 128, DW/2-60, 156, GREY, w=0.9, dash=[3, 2], head=5)
    txt(d, 96, 146, "implements", 6.8, GREY, anchor="start")
    arrow(d, DW-140, 132, DW/2+40, 156, GREY, w=0.9, dash=[3, 2], head=5)
    txt(d, 296, 138, "implements", 6.8, GREY, anchor="end")
    d.add(Line(DW-60, 132, DW/2+90, 156, strokeColor=PURP, strokeWidth=1.1))
    d.add(Polygon([DW-60, 132, DW-64, 138, DW-58, 141, DW-54, 135], fillColor=PURP, strokeColor=PURP))
    txt(d, DW-4, 150, "wraps one (has-a)", 6.8, PURP, anchor="end", font="DVB")
    decs = ["LoggingGateway", "RetryGateway", "MetricsGateway"]
    w = 104; x0 = DW-3*w-2*8
    for i, t in enumerate(decs):
        x = x0+i*(w+8)
        dbox(d, x, 16, w, 30, t, GREENL, GREEN, fs=7.3, tc=GREEN)
        arrow(d, x+w/2, 46, DW-103, 88, GREY, w=0.8, head=4)
    txt(d, 6, 74, "Decorator IS a gateway", 7.2, PURP, anchor="start", font="DVB")
    txt(d, 6, 62, "(implements) AND HAS one", 7.2, PURP, anchor="start", font="DVB")
    txt(d, 6, 50, "(wraps). That's the trick.", 7.2, PURP, anchor="start", font="DVB")
    return d

def d_order():
    d = Drawing(DW, 168)
    half = DW/2-6
    panels = [("Retry( Logging( real ) )", "Retry is outside: each attempt is logged",
               ["log: start #1", "timeout", "log: start #2", "timeout", "log: start #3", "log: done OK"], ["n", "r", "n", "r", "n", "g"]),
              ("Logging( Retry( real ) )", "Logging is outside: one log per business call",
               ["log: start", "(retry 1: timeout)", "(retry 2: timeout)", "(retry 3: OK)", "log: done OK", ""], ["n", "f", "f", "f", "g", ""])]
    col = {"n": (BLUEL, NAVY), "r": (REDL, RED), "g": (GREENL, GREEN), "f": (LIGHT, GREY)}
    for k, (h, sub_, steps, kinds) in enumerate(panels):
        x0 = k*(half+12)
        d.add(Rect(x0, 4, half, 158, rx=6, ry=6, fillColor=colors.white, strokeColor=LINE))
        txt(d, x0+half/2, 148, h, 8.2, PURP, font="DVB")
        txt(d, x0+half/2, 136, sub_, 7, GREY)
        for i, (s_, kd) in enumerate(zip(steps, kinds)):
            if not s_: continue
            f, c = col[kd]
            dbox(d, x0+30, 108-i*19, half-60, 15, s_, f, c, fs=7, tc=c, bold=(kd != "f"))
    return d

s = [Paragraph("LLD Day 13", title),
     Paragraph("The Decorator Pattern · told as a story: one real problem, two attempts that fail, one pattern that fits", sub), Spacer(1, 8),
     box("<b>How to read these notes:</b> each step starts with a <b>THINK FIRST</b> question. Stop, answer it in your head (or on paper), then read on. "
         "Code is shown <b>Java and Python side by side</b>, so you can each read your own language and compare. The example comes from your own Order &amp; Payment project. "
         "At the end there's an exercise with a solution, and a one-page cheat card for revision.", bg=TEALL, bar=TEAL), Spacer(1, 6),
     frame(d_roadmap()), Spacer(1, 4)]

# STEP 1
s += [step(1, "The problem", "A payment client that keeps collecting extra jobs"), Spacer(1, 5),
      Paragraph("In the Payment service you have a <b>PaymentGateway</b> with one method, <b>charge(orderId, paise)</b>, and a <b>RazorpayGateway</b> that makes the real HTTP call. Then the requests start:", body), Spacer(1, 3),
      table([["Request", "Applies to"],
             ["Log every charge (start, result)", "All merchants"],
             ["Retry when Razorpay times out", "Only merchants on the “reliable” plan"],
             ["Record latency and failure metrics", "Production only, not in tests"],
             ["Run a fraud check before charging", "Merchants above ₹1 lakh per order"]], [W*0.6, W*0.4]), Spacer(1, 4),
      Paragraph("The important part: <b>each merchant needs a different combination</b>, and it's decided at <b>runtime</b> from configuration.", body), Spacer(1, 5),
      think("How would you add these four behaviours without editing RazorpayGateway every time a new one arrives?"), Spacer(1, 8)]

# STEP 2
s += [step(2, "Attempt 1: flags inside one class", "The first thing everyone writes"), Spacer(1, 5),
      code("class RazorpayGateway:\n    def charge(self, order_id, paise):\n        if self.fraud_check and paise > 1_00_000_00:\n            self.fraud.check(order_id)\n        if self.log_enabled:\n            log.info(\"start %s\", order_id)\n"
           "        for attempt in range(self.retries + 1):\n            try:\n                receipt = self._call_api(order_id, paise)\n                break\n            except Timeout:\n                ...\n        if self.metrics_enabled:\n            metrics.record(...)\n        ..."), Spacer(1, 4),
      verdict(False, "one class now does five jobs (breaks <b>Single Responsibility</b>); every new behaviour means editing it (breaks <b>Open/Closed</b>); "
              "the flags interact in ways nobody tests; and if you add StripeGateway you copy all of it again."), Spacer(1, 8)]

# STEP 3
s += [KeepTogether([step(3, "Attempt 2: a subclass for each behaviour", "Inheritance looks clean, until you need combinations"), Spacer(1, 5),
      think("If LoggingGateway and RetryGateway are both subclasses of RazorpayGateway, how do you get a gateway that logs AND retries?"), Spacer(1, 5),
      frame(d_explosion()), Paragraph("Figure 1: Class explosion. Every combination needs its own subclass.", cap), Spacer(1, 4),
      verdict(False, "combinations grow as 2<sup>n</sup> − 1; the combination is fixed at <b>compile time</b>, so you can't pick it per merchant from config; "
              "and every subclass is tied to Razorpay, so Stripe needs a second family of subclasses.")]), Spacer(1, 8)]

# STEP 4
s += [KeepTogether([step(4, "The Decorator: wrap instead of inherit", "Each wrapper adds one behaviour and passes the call inward"), Spacer(1, 5),
      box("<b>The idea in one line:</b> put the object inside another object that has the <b>same interface</b>. "
          "The wrapper does its small extra job, then calls the object inside. Wrappers can be stacked in any order and any combination, at runtime.", bg=PURPL, bar=PURP), Spacer(1, 6),
      frame(d_onion()), Paragraph("Figure 2: Decorators wrap each other like layers of an onion. The caller just calls charge() on the outermost one.", cap)]), Spacer(1, 6),
      KeepTogether([frame(d_uml()), Paragraph("Figure 3: The structure (UML). Notice the two links from GatewayDecorator to the interface.", cap)]), Spacer(1, 6),
      table([["Role", "In our example", "Job"],
             ["Component", "PaymentGateway", "The interface everyone shares"],
             ["Concrete component", "RazorpayGateway", "Does the real work"],
             ["Base decorator", "GatewayDecorator", "Holds the wrapped object; implements the interface"],
             ["Concrete decorators", "Logging / Retry / Metrics", "Add one behaviour each, then delegate"],
             ["Client", "PaymentService", "Only knows PaymentGateway"]], [36*mm, 46*mm, W-82*mm]), Spacer(1, 8),
      KeepTogether([Paragraph("<b>a) The interface and the real gateway</b>", h3),
      twocode("public interface PaymentGateway {\n  Receipt charge(String orderId, long paise);\n}\n\npublic class RazorpayGateway\n    implements PaymentGateway {\n  public Receipt charge(String orderId,\n                        long paise) {\n    return callRazorpayApi(orderId, paise);\n  }\n}",
              "class PaymentGateway(ABC):\n    @abstractmethod\n    def charge(self, order_id: str,\n               paise: int) -> Receipt: ...\n\n\nclass RazorpayGateway(PaymentGateway):\n    def charge(self, order_id, paise):\n        return call_razorpay_api(order_id, paise)")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>b) The base decorator: IS a gateway and HAS a gateway</b>", h3),
      twocode("public abstract class GatewayDecorator\n    implements PaymentGateway {\n  protected final PaymentGateway inner;\n\n  protected GatewayDecorator(PaymentGateway inner) {\n    this.inner = inner;\n  }\n}",
              "class GatewayDecorator(PaymentGateway):\n    def __init__(self, inner: PaymentGateway):\n        self._inner = inner\n\n# charge() stays abstract here;\n# each decorator implements it")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>c) Two concrete decorators</b>", h3),
      twocode("public class LoggingGateway\n    extends GatewayDecorator {\n  public LoggingGateway(PaymentGateway inner) {\n    super(inner);\n  }\n  public Receipt charge(String id, long paise) {\n    log.info(\"start order={}\", id);\n    Receipt r = inner.charge(id, paise);\n    log.info(\"done order={} status={}\",\n             id, r.status());\n    return r;\n  }\n}\n\n"
              "public class RetryGateway\n    extends GatewayDecorator {\n  private final int max;\n  public RetryGateway(PaymentGateway inner,\n                      int max) {\n    super(inner); this.max = max;\n  }\n  public Receipt charge(String id, long paise) {\n    for (int attempt = 1; ; attempt++) {\n      try {\n        return inner.charge(id, paise);\n      } catch (GatewayTimeoutException e) {\n        if (attempt == max) throw e;\n      }\n    }\n  }\n}",
              "class LoggingGateway(GatewayDecorator):\n    def charge(self, order_id, paise):\n        log.info(\"start order=%s\", order_id)\n        r = self._inner.charge(order_id, paise)\n        log.info(\"done order=%s status=%s\",\n                 order_id, r.status)\n        return r\n\n\n\n\n\n\n\n"
              "class RetryGateway(GatewayDecorator):\n    def __init__(self, inner, max_attempts=3):\n        super().__init__(inner)\n        self._max = max_attempts\n\n    def charge(self, order_id, paise):\n        for attempt in range(1, self._max + 1):\n            try:\n                return self._inner.charge(\n                    order_id, paise)\n            except GatewayTimeout:\n                if attempt == self._max:\n                    raise")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>d) Building the chain at runtime, per merchant</b>", h3),
      twocode("PaymentGateway build(MerchantConfig cfg) {\n  PaymentGateway g = new RazorpayGateway();\n  if (cfg.retries() > 0)\n    g = new RetryGateway(g, cfg.retries());\n  if (cfg.logging())\n    g = new LoggingGateway(g);\n  if (cfg.fraudCheck())\n    g = new FraudCheckGateway(g, fraudApi);\n  return g;   // caller only sees the interface\n}",
              "def build(cfg: MerchantConfig) -> PaymentGateway:\n    g = RazorpayGateway()\n    if cfg.retries:\n        g = RetryGateway(g, cfg.retries)\n    if cfg.logging:\n        g = LoggingGateway(g)\n    if cfg.fraud_check:\n        g = FraudCheckGateway(g, fraud_api)\n    return g   # caller only sees the interface")]), Spacer(1, 4),
      verdict(True, "each behaviour lives in its own small class (<b>SRP</b>); a new behaviour is a new class, nothing old changes (<b>OCP</b>); "
              "the combination is chosen at runtime; and the same decorators work around StripeGateway too, because they only depend on the interface (<b>DIP</b>)."), Spacer(1, 4),
      box("<b>Retrying a payment is only safe if the charge is idempotent.</b> Pass the order id as an idempotency key to the gateway, so a retry after a timeout can't charge twice. "
          "Payment gateways like Razorpay and Stripe support idempotency keys for exactly this.", bg=WARM, bar=ACC), Spacer(1, 8)]

# STEP 5
s += [KeepTogether([step(5, "Order matters", "The same decorators, stacked differently, behave differently"), Spacer(1, 5),
      think("A timeout happens twice, then the third attempt works. How many log lines do you get with Retry outside Logging, and with Logging outside Retry?"), Spacer(1, 5),
      frame(d_order()), Paragraph("Figure 4: Outer decorators see every call that inner ones make.", cap), Spacer(1, 4),
      table([["Put this outermost", "Because"],
             ["Fraud check", "It should run once, before anything is charged, and never be retried"],
             ["Metrics / logging", "Usually one record per business call; put them inside Retry only if you want per-attempt detail"],
             ["Retry", "Close to the real call, so it only repeats the part that actually failed"]], [36*mm, W-36*mm])]), Spacer(1, 8)]

# STEP 6
s += [step(6, "You've already used decorators", "They're all over the standard libraries"), Spacer(1, 5),
      table([["Where", "Code", "What each layer adds"],
             ["Java I/O", M("new BufferedReader(new InputStreamReader(new FileInputStream(f)))"), "Bytes → characters → buffering + readLine()"],
             ["Java collections", M("Collections.unmodifiableList(list)"), "Same List interface, but writes throw"],
             ["Servlets", M("HttpServletRequestWrapper"), "Wrap a request to change headers or body"],
             ["Python I/O", M("TextIOWrapper(BufferedReader(FileIO(p)))"), "What open() builds for you under the hood"],
             ["Python logging", M("logging.LoggerAdapter(logger, extra)"), "Adds context (e.g. request id) to every log call"]],
            [26*mm, 84*mm, W-110*mm]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>Python's @decorator vs the Decorator pattern</b>", h3),
      Paragraph("Same idea (wrap something and add behaviour), different level. A <b>@decorator</b> wraps a <b>function</b> once, when it's defined, for every caller. "
                "The <b>Decorator pattern</b> wraps an <b>object</b> at runtime, and you can choose different wrappers per object.", body), Spacer(1, 3),
      twocode("// Java has no @ syntax for this.\n// The closest everyday thing is Spring AOP:\n// @Transactional, @Cacheable, @Retryable\n// wrap your bean in a PROXY at startup.\n// Same goal (add behaviour around a call),\n// but the framework creates the wrapper\n// (Proxy pattern, covered on Day 15).",
              "def retry(max_attempts=3):\n    def wrap(fn):\n        @functools.wraps(fn)\n        def inner(*args, **kwargs):\n            for a in range(1, max_attempts + 1):\n                try:\n                    return fn(*args, **kwargs)\n                except GatewayTimeout:\n                    if a == max_attempts:\n                        raise\n        return inner\n    return wrap\n\n@retry(max_attempts=3)   # fixed for everyone\ndef charge(order_id, paise): ...", "Java: the nearest equivalent", "Python: a function decorator")]), Spacer(1, 8)]

# Compare + pitfalls
s += [KeepTogether([Paragraph("Decorator vs its look-alikes", h1n),
      table([["", "Decorator", "Proxy", "Adapter", "Inheritance"],
             ["Goal", "Add behaviour", "Control access (lazy, cache, security)", "Make a different interface fit", "Reuse and specialise"],
             ["Interface", "Same as the wrapped object", "Same", "Different (translates)", "Same, extended"],
             ["Stacking", "Yes, many layers", "Usually one", "Usually one", "No (fixed hierarchy)"],
             ["Chosen", "At runtime, by the caller", "Often by a framework", "At wiring time", "At compile time"],
             ["Example", "Logging + Retry gateway", "Lazy-loading image, Spring @Transactional", "Stripe SDK → PaymentGateway", "RazorpayGateway extends BaseGateway"]],
            [20*mm, (W-20*mm)/4, (W-20*mm)/4, (W-20*mm)/4, (W-20*mm)/4])]), Spacer(1, 6),
      KeepTogether([Paragraph("Pitfalls", h1n),
      table([["Pitfall", "What goes wrong", "Avoid it by"],
             ["A big interface", "The base decorator must forward 20 methods; easy to forget one", "Keep the interface small; the base decorator forwards everything by default"],
             ["Checking the concrete type", "instanceof RazorpayGateway fails once it's wrapped", "Never depend on the concrete type; use the interface"],
             ["Wrong order", "Fraud check retried, or logs per attempt when you wanted one", "Decide the order on purpose; build the chain in one factory"],
             ["Too many tiny layers", "Hard to debug; long stack traces", "Only add a decorator for a real, optional behaviour"],
             ["Identity and equals", "The wrapper isn't equal to the object inside", "Don't compare gateways by identity"]],
            [32*mm, (W-32*mm)/2, (W-32*mm)/2])]), Spacer(1, 4),
      table([["Use Decorator when", "Skip it when"],
             ["Optional behaviours combine in many ways", "There's only one fixed behaviour (just write it)"],
             ["The choice depends on config or runtime", "The interface is huge"],
             ["You can't or shouldn't edit the original class", "A framework feature (AOP, middleware) already does it"]],
            [W/2, W/2], hbg=TEAL)]

Q = [("What is the Decorator pattern? Give a real example.",
      "A structural pattern that adds behaviour to an object by wrapping it in another object with the same interface. The wrapper does its extra work and delegates to the wrapped object, and wrappers can be stacked. Example: Java I/O, BufferedReader wrapping InputStreamReader wrapping FileInputStream; or a payment client wrapped with logging and retry.",
      "Very common", "“Why not just subclass?” (Subclasses explode with combinations and are fixed at compile time; decorators combine at runtime.)"),
     ("Decorator vs inheritance?",
      "Inheritance adds behaviour at compile time to a whole class and can't be combined freely; you need a subclass per combination. Decorator adds behaviour to one object at runtime by composition, and decorators combine in any order. It's the “favour composition over inheritance” principle in action.",
      "Very common", None),
     ("Decorator vs Proxy: they look the same, so what's the difference?",
      "Both wrap an object with the same interface. Decorator's intent is to add behaviour, and you often stack several, chosen by the client. Proxy's intent is to control access to the object (lazy loading, caching, security, remote calls), usually one proxy, often created by a framework (Spring's @Transactional proxies).",
      "Common", None),
     ("Which SOLID principles does Decorator support?",
      "Single Responsibility (each decorator has one job), Open/Closed (new behaviour = new class, no edits), Liskov (a decorator can stand in for the real object) and Dependency Inversion (decorators depend on the interface, not a concrete class).",
      "Common", None),
     ("Does the order of decorators matter?",
      "Yes. Outer decorators see every call the inner ones make. Retry outside Logging logs every attempt; Logging outside Retry logs once per business call. Things like fraud checks should be outermost so they're never retried.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

# Exercise
s += [KeepTogether([step("TRY IT", "Your turn: the notification exercise", "Try it for 15 minutes before looking at the solution"), Spacer(1, 5),
      box("Your Notification service has a <b>Notifier</b> with <b>send(userId, message)</b>. The base <b>EmailNotifier</b> sends an email. "
          "Some users also want <b>SMS</b>, some want <b>Slack</b>, some want both, chosen in their settings. Also, every notification must be <b>logged once</b>.<br/><br/>"
          "<b>Design it:</b> which classes, what each one does, how you build a user's notifier from their settings, and where the logging decorator goes.<br/>"
          "<b>Hint:</b> SMS and Slack aren't instead of email; they're <i>as well as</i> it.", bg=PURPL, bar=PURP)]),
      PageBreak(),
      Paragraph("Solution", h1n),
      Paragraph("Each channel is a decorator that calls the inner notifier first, then sends on its own channel. Logging goes outermost so it logs once.", body), Spacer(1, 4),
      twocode("interface Notifier {\n  void send(String user, String msg);\n}\n\nclass EmailNotifier implements Notifier {\n  public void send(String user, String msg) {\n    email.send(user, msg);\n  }\n}\n\nabstract class NotifierDecorator\n    implements Notifier {\n  protected final Notifier inner;\n  NotifierDecorator(Notifier inner) {\n    this.inner = inner;\n  }\n}\n\n"
              "class SmsNotifier extends NotifierDecorator {\n  SmsNotifier(Notifier inner) { super(inner); }\n  public void send(String user, String msg) {\n    inner.send(user, msg);   // email (and others)\n    sms.send(user, msg);     // plus SMS\n  }\n}\n// SlackNotifier is the same shape.\n\n"
              "Notifier forUser(Settings s) {\n  Notifier n = new EmailNotifier();\n  if (s.sms())   n = new SmsNotifier(n);\n  if (s.slack()) n = new SlackNotifier(n);\n  return new LoggingNotifier(n); // outermost\n}",
              "class Notifier(ABC):\n    @abstractmethod\n    def send(self, user, msg): ...\n\nclass EmailNotifier(Notifier):\n    def send(self, user, msg):\n        email.send(user, msg)\n\nclass NotifierDecorator(Notifier):\n    def __init__(self, inner: Notifier):\n        self._inner = inner\n\n\n\n\n\n"
              "class SmsNotifier(NotifierDecorator):\n    def send(self, user, msg):\n        self._inner.send(user, msg)  # email...\n        sms.send(user, msg)          # plus SMS\n\n# SlackNotifier is the same shape.\n\n\n\n"
              "def for_user(s: Settings) -> Notifier:\n    n = EmailNotifier()\n    if s.sms:\n        n = SmsNotifier(n)\n    if s.slack:\n        n = SlackNotifier(n)\n    return LoggingNotifier(n)  # outermost"), Spacer(1, 4),
      Paragraph("<b>Discuss together:</b> if the SMS provider is down, should the email still go out? With this order, email is sent first, so yes. What would change if SMS had to succeed first? "
                "(In production each channel would also go through a queue with its own retries.)", small), Spacer(1, 10)]

# Cheat card
card = Table([[Paragraph("<b>CHEAT CARD · Decorator</b>", ParagraphStyle("cc", parent=body, fontSize=13, textColor=colors.white))],
              [Paragraph("<b>What:</b> wrap an object in another object with the <b>same interface</b>; add one behaviour; delegate the rest.<br/>"
                         "<b>Why:</b> combine optional behaviours at runtime without a subclass per combination.<br/>"
                         "<b>Shape:</b> Component interface · Concrete component · Base decorator (IS-A + HAS-A) · Concrete decorators.<br/>"
                         "<b>Principles:</b> SRP, OCP, LSP, DIP; “composition over inheritance”.<br/>"
                         "<b>Order matters:</b> outer layers see every inner call (retry inside logging = one log line).<br/>"
                         "<b>Real examples:</b> Java I/O streams, Collections.unmodifiableList, Python io layers, LoggerAdapter.<br/>"
                         "<b>vs Proxy:</b> decorator adds behaviour and stacks; proxy controls access, usually one.<br/>"
                         "<b>vs Adapter:</b> adapter changes the interface; decorator keeps it.<br/>"
                         "<b>Gotchas:</b> big interfaces, instanceof checks, wrong order, too many layers.<br/>"
                         "<b>Interview one-liner:</b> “I use Decorator when behaviours are optional and combine at runtime, like logging and retry around a payment client.”", body)]],
             colWidths=[W])
card.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), TEAL), ("BACKGROUND", (0, 1), (-1, 1), TEALL), ("BOX", (0, 0), (-1, -1), 1.2, TEAL),
                          ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
s += [KeepTogether([card, Spacer(1, 8),
      box("<b>Next warm-up recall:</b> draw the onion for Metrics( Logging( Retry( Razorpay ))) from memory and say how many log lines two timeouts produce.<br/>"
          "<b>Next: LLD Day 14</b>: Facade, one simple entry point over a complex subsystem.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "LLD_Day13_Decorator_Pattern.pdf")
build(out, "LLD Day 13 · Decorator Pattern", s)
print(preview(out, "/tmp/l13"))
