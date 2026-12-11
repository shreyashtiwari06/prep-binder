from story import *  # run from the tools/ folder
import os

SUBS = [("Inventory", "reserve / release"), ("Coupon", "apply / revert"), ("Payment", "charge / refund"), ("Shipping", "create shipment"), ("Notification", "send confirmation")]

def d_roadmap():
    d = Drawing(DW, 58)
    items = ["The problem", "Copy-paste", "One big class", "Facade", "Failures", "Real world", "Exercise"]
    w = (DW-6*6)/7
    for i, t in enumerate(items):
        x = i*(w+6)
        f, c = (GREENL, GREEN) if i == 3 else ((REDL, RED) if i in (1, 2) else (PURPL, PURP))
        dbox(d, x, 14, w, 30, t, f, c, fs=7.2, tc=c)
        if i < 6: arrow(d, x+w, 29, x+w+6, 29, GREY, w=0.8, head=3)
    txt(d, DW/2, 3, "red = attempts that fail · green = the pattern", 6.8, GREY)
    return d

def d_tangle():
    d = Drawing(DW, 190)
    clients = ["Web checkout", "Mobile app API", "Admin: order for customer"]
    cw = 130; cg = (DW-3*cw)/2
    sw = 84; sg = (DW-5*sw)/4
    for i, c in enumerate(clients):
        dbox(d, i*(cw+cg), 140, cw, 32, c, BLUEL, NAVY, fs=7.6, tc=NAVY)
    for j, (n, ops) in enumerate(SUBS):
        dbox(d, j*(sw+sg), 26, sw, 38, n+"\n"+ops, LIGHT, GREY, fs=6.9, tc=colors.black)
    for i in range(3):
        for j in range(5):
            d.add(Line(i*(cw+cg)+cw/2, 140, j*(sw+sg)+sw/2, 64, strokeColor=RED, strokeWidth=0.7))
    txt(d, DW/2, 8, "3 clients × 5 subsystems = 15 dependencies, and the order + rollback logic copied 3 times", 7.3, RED, font="DVB")
    return d

def d_facade():
    d = Drawing(DW, 205)
    clients = ["Web checkout", "Mobile app API", "Admin: order for customer"]
    cw = 130; cg = (DW-3*cw)/2
    for i, c in enumerate(clients):
        x = i*(cw+cg)
        dbox(d, x, 162, cw, 30, c, BLUEL, NAVY, fs=7.6, tc=NAVY)
        arrow(d, x+cw/2, 162, DW/2, 134, NAVY, w=0.9, head=4)
    dbox(d, DW/2-120, 96, 240, 38, "OrderFacade\nplaceOrder(cart, customer, payment)", GREENL, GREEN, fs=8, tc=GREEN, bold=True)
    sw = 84; sg = (DW-5*sw)/4
    for j, (n, ops) in enumerate(SUBS):
        x = j*(sw+sg)
        dbox(d, x, 26, sw, 38, n+"\n"+ops, LIGHT, GREY, fs=6.9, tc=colors.black)
        arrow(d, DW/2, 96, x+sw/2, 64, GREEN, w=0.9, head=4)
    txt(d, DW/2, 8, "Clients know ONE class. The order of steps and the rollback live in one place.", 7.3, GREEN, font="DVB")
    return d

def d_flow():
    d = Drawing(DW, 172)
    w = 132; g = (DW-16-3*w)/2; x0 = 8
    steps = [("1 reserve stock", GREEN, GREENL), ("2 apply coupon", GREEN, GREENL), ("3 charge payment", RED, REDL)]
    for i, (t, c, f) in enumerate(steps):
        x = x0+i*(w+g)
        dbox(d, x, 116, w, 30, t, f, c, fs=7.6, tc=c, bold=True)
        if i < 2: arrow(d, x+w, 131, x+w+g, 131, GREY, w=1, head=4)
    txt(d, x0+2*(w+g)+w/2, 154, "fails: card declined", 7.2, RED, font="DVB")
    dbox(d, x0+(w+g), 62, w, 30, "4 revert coupon", WARM, ACC, fs=7.6, tc=ACC, bold=True)
    dbox(d, x0, 62, w, 30, "5 release stock", WARM, ACC, fs=7.6, tc=ACC, bold=True)
    arrow(d, x0+2*(w+g)+w/2, 116, x0+(w+g)+w, 86, ACC, w=1, head=4)
    arrow(d, x0+(w+g), 77, x0+w, 77, ACC, w=1, head=4)
    dbox(d, x0+2*(w+g), 62, w, 30, "6 throw PaymentFailed", colors.white, RED, fs=7.4, tc=RED)
    txt(d, DW/2, 40, "Undo in reverse order, then report the failure. Shipping and notification never run.", 7.4, ACC, font="DVB")
    txt(d, DW/2, 24, "This is the logic that was being copy-pasted into every client, and the part people forgot.", 7.2, GREY)
    txt(d, DW/2, 11, "(Across separate services this idea grows into the Saga pattern.)", 7, GREY)
    return d

s = [Paragraph("LLD Day 14", title),
     Paragraph("The Facade Pattern · told as a story: three clients, five subsystems, one front door", sub), Spacer(1, 8),
     box("<b>How to read these notes:</b> same format as Decorator. Each step starts with a <b>THINK FIRST</b> question; answer it before reading on. "
         "Code is <b>Java and Python side by side</b>. The example is the checkout in your Order &amp; Payment project. "
         "The exercise and a cheat card are at the end.", bg=TEALL, bar=TEAL), Spacer(1, 6),
     frame(d_roadmap()), Spacer(1, 4)]

s += [step(1, "The problem", "Placing an order touches five subsystems, from three different places"), Spacer(1, 5),
      Paragraph("To place an order you must: <b>reserve stock</b>, <b>apply the coupon</b>, <b>charge the payment</b>, <b>create the shipment</b> and <b>send a confirmation</b>, "
                "in that order. If the payment fails, the stock must be released and the coupon reverted.", body), Spacer(1, 3),
      Paragraph("Three parts of the system place orders: the <b>web checkout</b>, the <b>mobile app API</b>, and an <b>admin tool</b> where support staff order on a customer's behalf. "
                "Each was written by a different person, at a different time.", body), Spacer(1, 5),
      think("What goes wrong when each of the three clients calls the five subsystems itself?"), Spacer(1, 8)]

s += [KeepTogether([step(2, "Attempt 1: every client does it itself", "Copy the sequence into each controller"), Spacer(1, 5),
      frame(d_tangle()), Paragraph("Figure 1: Every client depends on every subsystem.", cap), Spacer(1, 4),
      verdict(False, "the same 30 lines of orchestration exist three times, and fixes reach one copy but not the others "
              "(last month the admin tool didn't release stock on a failed payment, so items looked sold out); "
              "each client is coupled to five classes, so a change to Payment touches three controllers; "
              "and controllers now hold business rules, so they're hard to test.")]), Spacer(1, 8)]

s += [KeepTogether([step(3, "Attempt 2: merge everything into one class", "One OrderManager that does inventory, payment, shipping..."), Spacer(1, 5),
      think("If you move all five subsystems' code into one OrderManager class, what do you lose?"), Spacer(1, 5),
      verdict(False, "you've built a <b>God class</b>: thousands of lines, every change risks everything (breaks SRP). "
              "And the subsystems are used elsewhere too: the warehouse app uses Inventory alone, refunds use Payment alone. "
              "Merging them means those users now depend on everything.")]), Spacer(1, 8)]

s += [KeepTogether([step(4, "The Facade: one simple front door", "Keep the subsystems; add one class that knows how to use them together"), Spacer(1, 5),
      box("<b>The idea in one line:</b> give a complex subsystem a <b>simple, high-level interface</b> for the common use case. "
          "The facade knows the right order and the error handling; clients just call placeOrder(). "
          "The subsystems stay separate and can still be used directly when someone needs more control.", bg=PURPL, bar=PURP), Spacer(1, 6),
      frame(d_facade()), Paragraph("Figure 2: Clients talk to the facade; the facade talks to the subsystems.", cap)]), Spacer(1, 6),
      table([["Part", "In our example", "Job"],
             ["Facade", "OrderFacade", "One method per use case; knows the order of calls and the rollback"],
             ["Subsystems", "Inventory, Coupon, Payment, Shipping, Notification", "Do the real work; don't know the facade exists"],
             ["Clients", "Web, mobile API, admin tool", "Call the facade; never call the five subsystems for checkout"]],
            [26*mm, 62*mm, W-88*mm]), Spacer(1, 8),
      KeepTogether([Paragraph("<b>a) The facade</b>", h3),
      twocode("@Service\npublic class OrderFacade {\n  private final InventoryService inventory;\n  private final CouponService coupons;\n  private final PaymentService payments;\n  private final ShippingService shipping;\n  private final NotificationService notify;\n\n"
              "  // constructor injection (Spring wires it)\n  public OrderFacade(InventoryService i,\n      CouponService c, PaymentService p,\n      ShippingService s, NotificationService n) {\n    inventory = i; coupons = c; payments = p;\n    shipping = s; notify = n;\n  }\n\n"
              "  public Order placeOrder(Cart cart,\n                          Customer cust,\n                          PaymentMethod pm) {\n    Reservation r = inventory.reserve(cart);\n    Money total = coupons.apply(cart, cust);\n    try {\n      payments.charge(cust, pm, total,\n                      cart.idempotencyKey());\n    } catch (PaymentFailedException e) {\n      coupons.revert(cart, cust);\n      inventory.release(r);\n      throw e;\n    }\n"
              "    Order order = Order.from(cart, cust, total);\n    shipping.createShipment(order);\n    notify.orderPlaced(order);\n    return order;\n  }\n}",
              "class OrderFacade:\n    def __init__(self, inventory, coupons,\n                 payments, shipping, notify):\n        self._inventory = inventory\n        self._coupons = coupons\n        self._payments = payments\n        self._shipping = shipping\n        self._notify = notify\n\n\n\n\n\n\n\n\n"
              "    def place_order(self, cart, customer,\n                    payment_method) -> Order:\n        r = self._inventory.reserve(cart)\n        total = self._coupons.apply(cart, customer)\n        try:\n            self._payments.charge(\n                customer, payment_method, total,\n                cart.idempotency_key)\n        except PaymentFailed:\n            self._coupons.revert(cart, customer)\n            self._inventory.release(r)\n            raise\n"
              "        order = Order.from_cart(\n            cart, customer, total)\n        self._shipping.create_shipment(order)\n        self._notify.order_placed(order)\n        return order")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>b) The clients become tiny</b>", h3),
      twocode("@RestController\nclass CheckoutController {\n  private final OrderFacade orders;\n  CheckoutController(OrderFacade o) {\n    orders = o;\n  }\n\n  @PostMapping(\"/checkout\")\n  OrderDto checkout(\n      @RequestBody CheckoutRequest req) {\n    Order o = orders.placeOrder(\n        req.cart(), req.customer(), req.payment());\n    return OrderDto.from(o);\n  }\n}\n// Mobile API and admin tool: the same one call.",
              "@router.post(\"/checkout\")\ndef checkout(\n    req: CheckoutRequest,\n    orders: OrderFacade = Depends(get_orders),\n):\n    order = orders.place_order(\n        req.cart, req.customer, req.payment)\n    return OrderOut.from_order(order)\n\n\n\n\n\n# Mobile API and admin tool: the same one call.")]), Spacer(1, 4),
      verdict(True, "the orchestration exists once, so a fix reaches every client; clients depend on one class instead of five (<b>Law of Demeter</b>, lower coupling); "
              "the subsystems stay small and reusable (<b>SRP</b>); and you can unit-test placeOrder() by passing fakes for the five services."), Spacer(1, 8)]

s += [KeepTogether([step(5, "Handling failure in the middle", "The facade is where the rollback lives"), Spacer(1, 5),
      think("Stock is reserved and the coupon is applied, then the card is declined. What must happen, and in what order?"), Spacer(1, 5),
      frame(d_flow()), Paragraph("Figure 3: The facade undoes earlier steps in reverse order (compensation).", cap), Spacer(1, 4),
      table([["Question", "Answer"],
             ["Should the facade use one DB transaction?", "Only if all five live in one database. Payment gateways and shipping APIs are external, so you compensate instead."],
             ["What if releasing stock also fails?", "Log it and retry it in the background (or a scheduled clean-up of expired reservations), so stock isn't stuck forever."],
             ["What if shipping fails after payment succeeded?", "Don't refund automatically: mark the order 'shipment pending' and retry. Refunds are a business decision."]],
            [56*mm, W-56*mm])]), Spacer(1, 8)]

s += [step(6, "You've already used facades", "Many libraries are facades over messier APIs"), Spacer(1, 5),
      table([["Where", "Facade", "What it hides"],
             ["Java logging", "SLF4J (“Simple Logging <b>Facade</b> for Java”)", "Logback, Log4j2 or java.util.logging underneath"],
             ["Spring JDBC", M("JdbcTemplate"), "Connections, statements, result sets, closing, exception translation"],
             ["Spring service layer", "A @Service that calls several repositories and clients", "Which repositories and APIs a use case needs, and in what order"],
             ["Python HTTP", M("requests.get(url)"), "urllib3 connection pools, sessions, encoding, redirects"],
             ["Python AWS", M("boto3.resource('s3')"), "The lower-level boto3 client calls and pagination"],
             ["Architecture", "API Gateway / Backend-for-Frontend", "Many microservices behind one endpoint per client type"]],
            [28*mm, 62*mm, W-90*mm]), Spacer(1, 6),
      KeepTogether([Paragraph("Facade vs its look-alikes", h1n),
      table([["", "Facade", "Adapter", "Decorator", "Mediator"],
             ["Goal", "Simplify a whole subsystem", "Make one interface fit another", "Add behaviour to one object", "Coordinate objects that talk to each other"],
             ["Wraps", "Many classes", "One class", "One object (stackable)", "Sits between peers"],
             ["Interface", "New, simpler one", "The one the client expects", "Same as the wrapped object", "Peers talk only to the mediator"],
             ["Subsystem knows about it?", "No", "No", "No", "Yes, peers call it"],
             ["Example", "OrderFacade", "StripeSdk → PaymentGateway", "Logging around a gateway", "Chat room, air-traffic control"]],
            [28*mm, (W-28*mm)/4, (W-28*mm)/4, (W-28*mm)/4, (W-28*mm)/4])]), Spacer(1, 6),
      KeepTogether([Paragraph("Pitfalls", h1n),
      table([["Pitfall", "What goes wrong", "Avoid it by"],
             ["Facade becomes a God class", "Every use case and helper lands in it", "One facade per area (OrderFacade, RefundFacade); keep methods thin, push rules into subsystems"],
             ["Hiding everything", "Advanced callers can't do anything the facade doesn't offer", "Keep subsystems public; the facade is a shortcut, not a wall"],
             ["Facade over a facade", "Layers that only forward calls", "Add a facade only where it removes real orchestration"],
             ["Business rules in the facade", "Pricing or stock rules end up in orchestration code", "The facade decides the order of steps; subsystems own the rules"]],
            [36*mm, (W-36*mm)/2, (W-36*mm)/2])])]

Q = [("What is the Facade pattern? Give an example.",
      "A structural pattern that provides one simple, high-level interface to a complex subsystem. The facade knows which subsystem classes to call and in what order, so clients make one call. Example: an OrderFacade.placeOrder() that reserves stock, charges payment, creates the shipment and notifies the customer; or SLF4J as a facade over logging libraries.",
      "Very common", "“Doesn't that just move the complexity?” (Yes, into one place, which is the point: one copy, one owner, easy to test.)"),
     ("Facade vs Adapter?",
      "An adapter converts one interface into another that a client expects, usually wrapping one class. A facade defines a new, simpler interface over many classes to make a common task easy. Adapter is about compatibility; facade is about simplicity.",
      "Very common", None),
     ("Is a Spring @Service a facade?",
      "Often, yes. A service method that coordinates several repositories and external clients for one use case is acting as a facade for the controller. It becomes a problem when one service grows into a God class covering unrelated use cases.",
      "Common", None),
     ("Which principles does Facade support?",
      "Law of Demeter (clients talk to one friend, not the friends of friends), lower coupling, and Single Responsibility (orchestration in one place, rules in the subsystems). It also makes testing easier because the facade's dependencies can be faked.",
      "Common", None),
     ("Facade vs API Gateway?",
      "Same idea at different levels. A facade is a class inside one application. An API Gateway or Backend-for-Frontend is a service that gives clients one entry point over many microservices, often adding auth, rate limiting and response shaping.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

s += [KeepTogether([step("TRY IT", "Your turn: the signup exercise", "Try it for 15 minutes before looking at the solution"), Spacer(1, 5),
      box("Signing up a user currently means the controller: <b>creates the user</b> (UserRepository), <b>hashes the password</b> (PasswordHasher), "
          "<b>creates default settings</b> (SettingsService), <b>sends a verification email</b> (EmailService) and <b>publishes a 'user_registered' event</b> (EventPublisher). "
          "The mobile API has its own copy of this code.<br/><br/>"
          "<b>Design it:</b> the facade class and its one public method; which steps must succeed for signup to count; which can fail without failing signup; and what you do when they fail.<br/>"
          "<b>Hint:</b> is a user who can't get the verification email right now still signed up?", bg=PURPL, bar=PURP)]),
      PageBreak(),
      Paragraph("Solution", h1n),
      Paragraph("User creation (with the hashed password) and default settings are the core: if either fails, signup fails. "
                "The email and the event are side effects: if they fail, signup still succeeds and they're retried later.", body), Spacer(1, 4),
      twocode("@Service\npublic class SignupFacade {\n  // repo, hasher, settings, email, events\n  // injected through the constructor\n\n  @Transactional  // user + settings: same DB\n  public User signUp(SignupRequest req) {\n    User u = repo.save(new User(\n        req.email().toLowerCase(),\n        hasher.hash(req.password())));\n    settings.createDefaults(u);\n\n"
              "    try {\n      email.sendVerification(u);\n    } catch (EmailException e) {\n      log.warn(\"verification email failed\", e);\n      // a scheduled job resends pending ones\n    }\n    events.publish(new UserRegistered(u.id()));\n    return u;\n  }\n}",
              "class SignupFacade:\n    def __init__(self, repo, hasher, settings,\n                 email, events):\n        ...\n\n    def sign_up(self, req) -> User:\n        with self._repo.transaction():\n            user = self._repo.save(User(\n                email=req.email.lower(),\n                password_hash=self._hasher.hash(\n                    req.password)))\n            self._settings.create_defaults(user)\n\n"
              "        try:\n            self._email.send_verification(user)\n        except EmailError:\n            log.warning(\"verification email failed\")\n            # a scheduled job resends pending ones\n        self._events.publish(UserRegistered(user.id))\n        return user"), Spacer(1, 4),
      Paragraph("<b>Discuss together:</b> the event is published after the DB commit. What if the app crashes between the two? "
                "(The event is lost; the outbox pattern fixes that, and it's in your scenario questions this month.)", small), Spacer(1, 10)]

card = Table([[Paragraph("<b>CHEAT CARD · Facade</b>", ParagraphStyle("cc", parent=body, fontSize=13, textColor=colors.white))],
              [Paragraph("<b>What:</b> one simple, high-level interface over a complex subsystem, for the common use case.<br/>"
                         "<b>Why:</b> clients make one call; the order of steps and the rollback live in one place.<br/>"
                         "<b>Shape:</b> Facade → many subsystem classes; subsystems don't know the facade exists and stay usable directly.<br/>"
                         "<b>Principles:</b> Law of Demeter, low coupling, SRP (orchestration here, rules in subsystems).<br/>"
                         "<b>Failure:</b> undo earlier steps in reverse order (compensation); across services this becomes a Saga.<br/>"
                         "<b>Real examples:</b> SLF4J, JdbcTemplate, a Spring @Service, Python requests, boto3 resources, API Gateway / BFF.<br/>"
                         "<b>vs Adapter:</b> adapter makes one interface fit; facade simplifies many.<br/>"
                         "<b>vs Decorator:</b> decorator adds behaviour with the same interface; facade offers a new, simpler one.<br/>"
                         "<b>Gotchas:</b> God-class facades, hiding the subsystems completely, business rules in the facade.<br/>"
                         "<b>Interview one-liner:</b> “Our checkout touches inventory, coupons, payment, shipping and notifications, so an OrderFacade gives every client one placeOrder() call and owns the rollback.”", body)]],
             colWidths=[W])
card.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), TEAL), ("BACKGROUND", (0, 1), (-1, 1), TEALL), ("BOX", (0, 0), (-1, -1), 1.2, TEAL),
                          ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
s += [KeepTogether([card, Spacer(1, 8),
      box("<b>Next warm-up recall:</b> draw Figure 1 and Figure 2 from memory and explain the difference in one sentence.<br/>"
          "<b>Next: LLD Day 15</b>: Proxy, a stand-in that controls access to an object.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "LLD_Day14_Facade_Pattern.pdf")
build(out, "LLD Day 14 · Facade Pattern", s)
print(preview(out, "/tmp/l14"))
