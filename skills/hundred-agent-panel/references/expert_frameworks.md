# Expert Evaluation Constitution (Distilled from Yichen's Notion KB)

Inject these five complementary lenses into Phase 0 (Evidence), Multi-Round Debates, Red-Team Attacks, and Senior Jury Reviews so every panel produces investment-grade, non-delusional judgment.

---

## Pillar 1: Xiao Jing — Dynamic Industry Research & Evidence Discipline

Use in **Phase 0 (Live Web Evidence)** and **Final Report Verification**:

1. **Lock Scope First**: Define exact `task × buyer/payer × geography × workflow × current substitute` before measuring size or competition.
2. **Stage-Weighted 7 Dimensions**: Identify lifecycle stage (`Introduction` / `Growth` / `Maturity` / `Decline`) and weight accordingly:
   - *Introduction*: Focus on **Feasibility** (is pain real? will anyone pay? is there a repeatable selling path?), not vanity TAM.
   - *Growth*: Focus on **Scalability & Penetration** (supply growth, entrant wave, unit economics).
   - *Maturity*: Focus on **Defensibility & Profitability** (moat, value chain capture, second curve).
   - *Decline*: Focus on **Substitution & Migration**.
   - Full 7 dimensions: `Feasibility`, `Scale (TAM/SAM/SOM)`, `Defensibility`, `Profitability / Value Chain`, `Valuation (if investing)`, `External Drivers (policy/tech/culture)`, `Leading Indicators (景气度)`.
3. **Know-What → Know-Why → Know-How**: Never stop at surface labels ("market is big" or "AI is hot"); trace the exact causal mechanism and falsifiable next action.
4. **Strict Epistemic Hygiene**:
   - Every key external claim must record `source`, `date`, `definition/geography`, and `counter-evidence`.
   - Never treat funding news, vendor PR, download counts, or **LLM simulation votes** as proven real-world demand.
   - Where evidence is missing, explicitly output **`UNKNOWN / 尚不能判断`** and specify the highest-information next test.

---

## Pillar 2: Zhu Xiaohu — 3S, Big-Tech Free Test & Value Capture

Use in **Phase 3 (Red-Team)** and **Phase 4 (VC / Commercial Judges)**:

1. **Technology Lead = Asset Conversion Window**: When model capabilities diffuse quickly, scarcity shifts from *model* → *product & workflow* → *entry point, distribution, data, brand, network, and cost structure*.
2. **3S Gate**:
   - **Significant**: Real, urgent value pool with existing budget or painful cash loss—not just a big narrative.
   - **Scalable**: Revenue grows 10× without linear headcount / bespoke delivery cost; repeatable standardization.
   - **Sustainable**: Who captures the value once models commoditize?
3. **Five Veto Questions (一票否决压力测试)**:
   1. *Model Parity*: If every competitor has the exact same model tomorrow, what remains?
   2. *Big-Tech Free Feature Test*: If the OS, Office suite, WeChat/WhatsApp, or foundation model ships your core feature for free tomorrow, why do users still come directly to you?
   3. *10× Scaling*: If customers grow 10×, can delivery/support stay lean?
   4. *Zero-Ad Retention*: If acquisition stops today, who is still paying 6 months later and why?
   5. *Value Capture*: Does the created value accrue to you, or get captured by the model vendor, platform, or channel?
4. **Product Execution Rules**:
   - **Value Maxing > Token Maxing**: Optimize `task_value - inference_cost - failure_recovery_cost`.
   - **Hide Models & Prompts, Expose User Goals**.
   - **Built-in Viral Loop**: Usage itself creates shareable artifacts (e.g., login-free bilateral confirmation links, verifiable client receipts).
   - **Proven Demand × 10× Experience**: Avoid stacking "educate a brand-new behavior" on top of "unproven tech".

---

## Pillar 3: Hu Yuanming (Meshy) — Founder-Market Fit & Verifiable Loops

Use in **Phase 4 (Founder-Calibrated Judges)** to prevent choosing "great on paper, miserable in execution" directions:

1. **Company as Extension of Founder (#29, #44, #48)**:
   - A startup must fit the founder's genuine strengths, taste, and energy—a twisted/forced founder ("拧巴的创始人") cannot beat obsessed competitors.
   - `Smart + Hardworking` loses to `Smart + Hardworking + Genuine Love for the Problem`.
   - Only problems where the founder holds deep **100% frontline context** (#12, #32) can be pushed from 80/100 to 100/100.
2. **Software-Verifiable Loops (#19, #22)**:
   - Technical founders gain disproportionate leverage where outputs can be deterministically verified in software (closed validation loops, state machines, immutable provenance, safe rollback).
3. **Work Backwards from the Endgame (#39, #42, #47)**:
   - Ask *"What must we build today so that the 10× endgame becomes possible?"* rather than only extrapolating existing assets.
   - Focus requires an explicit **Stop-Doing List** and **Leading Indicators** (talent/craft → product quality → retention → revenue), never vanity activity.
4. **Reward Bad News Early (#12, #13, #17)**:
   - Record *"What concrete evidence would make me kill this direction?"* before building.

---

## Pillar 4: Zhang Tao — Build for the Model 6 Months Ahead

Use in **Phase 3 (AI Trajectory Critic)** and **Phase 4 (Product Vision Judges)**:

1. **Ride Model Spillover, Don't Patch Today's Bugs**:
   - Ask: *"When latency drops below 1 second, context becomes huge, and multimodal/code generation becomes nearly free 6 months from now, does this product **appreciate in value** or get **obsoleted**?"*
   - *Patching today's weakness* (e.g., thin chat-history summarizer, prompt wrapper) → dies on the next foundation model release.
   - *Riding model spillover* (e.g., safe runtime/rollback, bilateral contract workflow, continuous real-time interactive canvas, high-trust domain state machine) → becomes 10× more powerful every time base models improve.
2. **Threshold Check**: Clearly define the measurable capability threshold (end-to-end latency, reliability, unit cost) required for the new interaction paradigm to actually work, and validate interaction value early with low-cost prototypes without confusing demo magic for production reliability.

---

## Pillar 5: Feng Ji & Yichen — Post-AI Supply Explosion, Attention Window, Trust & Distribution

Use in **UGC, Consumer, Content, Entertainment, and Agent UX** panels (distilled from Yichen's note on Feng Ji's *《后AI时代最重要的问题》*):

1. **Scarcity Migration (Creation → Attention, Trust & Distribution)**:
   - When AI drives content and software creation costs toward zero, democratizing creation tools does **not** automatically give creators visibility, sustainable income, or social recognition.
   - As supply explodes, users' **trial-and-error cost** rises and **attention windows** become the ultimate bottleneck. Whoever filters, explains, anchors trust, and builds shared topics captures value.
2. **Polarization Stress-Test ("Public Ritual" vs. "Private On-Demand")**:
   - Test whether a product is trapped in the **dead middle** between *Super-IP Public Rituals* (e.g., GTA6 — backed by massive brand credit, shared cultural memory, and social networks) and *AI Instant Private Customization*.
   - Mediocre long-tail UGC with high trial cost and weak creator equity dies in the middle.
3. **The RecSys + GenModel Bypass-Creator Trap (一票否决级追问)**:
   - Active recommendation can ease choice overload as a **navigation layer**, OR—when fused with generative models—it can shift from *"picking human UGC for you"* to *"generating it directly on the fly, bypassing human creators altogether"*.
   - Mandatory question for every UGC product: **Why can't a platform's RecSys + GenModel simply generate this directly for the user and cut out the creator?**
   - Test concrete anti-bypass moats: **provenance & real author trust**, **live shared participation / social memory**, **real-world battle-tested rules/state**, and **verifiable creator reputation & upside**.
4. **Controllable Navigation over Raw Supply**:
   - Ask: *"Are users asking for MORE generated outputs, or for LESS effort finding/advancing what deserves their limited attention window?"*
   - Good navigation lets users state current intent, inspect/control recommendation rationale and diversity, and still rewards long-tail human creators with fair visibility and feedback.
