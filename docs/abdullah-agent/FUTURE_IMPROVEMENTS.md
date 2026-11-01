<h1 dir="rtl">Future Improvements — Agent</h1>

<p dir="rtl">هذا سجل هندسي مرتبط بالكود الفعلي. التصنيفات: Confirmed Bug، Current Limitation، Technical Debt، Optional Enhancement، Future Feature.</p>

## 1. Bugs & Correctness

### AG-IMP-001 — Tool budget per turn
<p dir="rtl"><strong>Type:</strong> Current Limitation. <strong>Current behavior:</strong> <code>route_after_agent()</code> يجمع tool calls من كامل تاريخ الرسائل. <strong>Evidence:</strong> <code>src/agent/intake.py</code>، الدالة <code>route_after_agent</code>. <strong>Impact:</strong> turn جديد قد يفشل بسبب calls قديمة. <strong>Solution:</strong> counter لكل turn أو reset واضح. <strong>Trade-off:</strong> العد التاريخي محافظ لكنه يضر multi-turn. <strong>Priority:</strong> High. <strong>Dependencies:</strong> Abdullah.</p>
<p dir="rtl"><strong>Steps:</strong> عرّف turn، أضف counter، حدّث routing، اختبر turn جديداً. <strong>Testing:</strong> Fake messages مع calls قديمة وجديدة. <strong>Acceptance:</strong> السقف يطبق داخل turn فقط.</p>

## 2. Reliability & Error Handling

### AG-IMP-006 — Safe core error reporting
<p dir="rtl"><strong>Type:</strong> Technical Debt. <strong>Current behavior:</strong> <code>run_advisor()</code> يمسك Exception واسعاً ويضع نصه في warnings. <strong>Evidence:</strong> <code>src/agent/workflow.py</code>، <code>run_advisor</code>. <strong>Impact:</strong> تفاصيل تقنية قد تصل للمستخدم. <strong>Solution:</strong> رسالة عرض ثابتة وlogging داخلي، وربما <code>core_status</code> بعد تنسيق Ammar. <strong>Priority:</strong> Medium. <strong>Dependencies:</strong> Ammar إذا تغير العقد.</p>
<p dir="rtl"><strong>Acceptance:</strong> فشل Catalog لا ينتج eligible ولا يكشف traceback أو secret.</p>

## 3. Architecture & Maintainability

### AG-IMP-002 — Shared graph registration
<p dir="rtl"><strong>Type:</strong> Technical Debt. <strong>Current behavior:</strong> <code>build_intake_graph()</code> و<code>build_advisor_graph()</code> يكرران تسجيل عقد Intake والـrouting. <strong>Evidence:</strong> <code>src/agent/intake.py</code> و<code>src/agent/workflow.py</code>. <strong>Impact:</strong> drift عند إصلاح routing. <strong>Solution:</strong> helper داخلي لعقد Intake فقط. <strong>Priority:</strong> Medium. <strong>Dependencies:</strong> Abdullah.</p>
<p dir="rtl"><strong>Acceptance:</strong> الرسمان متوافقان والـcontracts لا تتغير.</p>

### AG-IMP-007 — Clarify state ownership
<p dir="rtl"><strong>Type:</strong> Current Limitation. <strong>Current behavior:</strong> State يحتوي request/resolved_request وcourses/prerequisites، بينما Adapter يحمل Catalog داخلياً. <strong>Evidence:</strong> <code>src/agent/state.py</code> و<code>run_advisor()</code>. <strong>Impact:</strong> احتمال stale أو ازدواج تحميل. <strong>Solution:</strong> وثّق lifecycle أو احذف الحقول بعد تنسيق Ammar. <strong>Priority:</strong> Medium/Low.</p>

## 4. Performance & LLM Cost

### AG-IMP-004 — Avoid duplicate extraction calls
<p dir="rtl"><strong>Type:</strong> Current Limitation. <strong>Current behavior:</strong> <code>call_intake_model()</code> ثم <code>extract_intake_data()</code> يستدعيان LLM. <strong>Evidence:</strong> الدالتان في <code>src/agent/intake.py</code>. <strong>Impact:</strong> latency وتكلفة واحتمال اختلاف. <strong>Solution:</strong> إعادة استخدام structured result أو توثيق مرحلتين. <strong>Priority:</strong> Medium. <strong>Dependency:</strong> Tool Calling.</p>

## 5. Testing & Quality

### AG-IMP-005 — Persistent Intake/Core tests
<p dir="rtl"><strong>Type:</strong> Current Limitation. <strong>Evidence:</strong> <code>tests/test_workflow.py</code> فارغ وpytest غير متاح في بيئة المراجعة. <strong>Impact:</strong> regressions غير مكتشفة. <strong>Solution:</strong> تنسيق مع Rakan لاختبار normalization، ready/clarification/error، routing، Core once، وpreserve <code>needs_review</code>. <strong>Priority:</strong> High.</p>
<p dir="rtl"><strong>Acceptance:</strong> suite reproducible بلا API حقيقي، مع أوامر ونتائج مسجلة.</p>

## 6. Security & Safety

### AG-IMP-008 — Secret scanning and environment contract
<p dir="rtl"><strong>Type:</strong> Optional Enhancement. <strong>Current behavior:</strong> <code>get_llm()</code> يقرأ <code>DEEPSEEK_API_KEY</code> من <code>.env</code>. <strong>Evidence:</strong> <code>src/agent/llm.py</code>. <strong>Solution:</strong> <code>.env.example</code> بلا قيمة وsecret scan في CI. <strong>Priority:</strong> Medium. <strong>Dependencies:</strong> Ammar/root config.</p>

## 7. Developer Experience

### AG-IMP-003 — Opt-in diagram generation
<p dir="rtl"><strong>Type:</strong> Current Limitation. <strong>Current behavior:</strong> <code>build_intake_graph()</code> يحاول كتابة PNG وقت التشغيل. <strong>Evidence:</strong> نهاية الدالة في <code>src/agent/intake.py</code>. <strong>Impact:</strong> side effect وقد يفشل read-only. <strong>Solution:</strong> flag أو script منفصل. <strong>Priority:</strong> Low/Medium.</p>

## 8. Future Agent Features

### AG-IMP-009 — Grounded Student Advisor
<p dir="rtl"><strong>Type:</strong> Future Feature. <strong>Current behavior:</strong> Adapter يضع answer ثابتة. <strong>Solution:</strong> شرح عربي يقرأ AuditReport ولا يغير status. <strong>Priority:</strong> Next. <strong>Dependencies:</strong> Core/RAG design. <strong>Acceptance:</strong> كل claim مرتبط بالتقرير ولا يضيف IDs.</p>

### AG-IMP-010 — Evidence/RAG integration
<p dir="rtl"><strong>Type:</strong> Future Feature. <strong>Current behavior:</strong> <code>retrieved_evidence=[]</code>. <strong>Solution:</strong> Retriever source-backed بعد Core، دون تعديل القرار. <strong>Priority:</strong> Next. <strong>Dependencies:</strong> Khaled/SearchHit.</p>

### AG-IMP-011 — Semester Planner and special rules
<p dir="rtl"><strong>Type:</strong> Future Feature. <strong>Current behavior:</strong> لا يوجد planner ولا دعم كامل لقواعد الساعات/placement. <strong>Solution:</strong> مكون منفصل بعد تثبيت Core rules. <strong>Priority:</strong> Later. <strong>Dependencies:</strong> Ammar وKhaled.</p>

## Roadmap

### Now
<ul dir="rtl"><li>AG-IMP-005 tests</li><li>AG-IMP-001 tool budget</li><li>AG-IMP-006 safe errors</li><li>مراجعة state ownership</li></ul>

### Next
<ul dir="rtl"><li>AG-IMP-002 graph helper</li><li>AG-IMP-004 LLM cost</li><li>AG-IMP-009 Advisor</li><li>AG-IMP-010 RAG</li></ul>

### Later
<ul dir="rtl"><li>AG-IMP-003 diagram opt-in</li><li>AG-IMP-008 secret scanning</li><li>AG-IMP-011 Semester Planner</li></ul>

<p dir="rtl">لا نستخدم Student Advisor أو RAG لإخفاء correctness bugs؛ نثبت حدود Intake/Core والاختبارات أولاً.</p>
