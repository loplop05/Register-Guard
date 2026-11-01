<h1 dir="rtl">توثيق Agent في RegisterGuard</h1>
<p dir="rtl">هذا القسم يشرح Intake، الحالة المشتركة، إعداد LLM، وربط الطلب بالـDeterministic Core. الـLLM يستخرج ويوضح فقط؛ Core يملك القرار.</p>

```mermaid
flowchart TD
  S[Student message] --> A[call_intake_model]
  A -->|tool call| T[normalize_course_ids_tool]
  T --> A
  A --> X[extract_intake_data]
  X -->|ready| C[run_core_for_ready_intake]
  C --> K[src.core]
  K --> R[AuditReport]
```

<p dir="rtl">مسار البيانات: <code>HumanMessage → Intake → AuditRequest → Core → AuditReport</code>. عند clarification لا يُستدعى Core، وعند الخطأ لا ينتج eligible. RAG غير مربوط، لذلك الأدلة فارغة.</p>
<h2 dir="rtl">الملفات</h2>
<ul dir="rtl"><li><a href="intake.md">intake.md</a> — الاستخراج والتطبيع.</li><li><a href="state.md">state.md</a> — AdvisorState.</li><li><a href="workflow.md">workflow.md</a> — Adapter والـGraph.</li><li><a href="llm.md">llm.md</a> — إعداد DeepSeek.</li><li><a href="FUTURE_IMPROVEMENTS.md">FUTURE_IMPROVEMENTS.md</a> — التحسينات.</li></ul>
<h2 dir="rtl">Completed vs Pending</h2>
<table dir="rtl"><tr><th>Completed</th><th>Pending</th></tr><tr><td>Normalization، structured extraction، clarification، Core adapter، preserve <code>needs_review</code>.</td><td>Student Advisor، RAG، Semester Planner، suite دائم.</td></tr></table>
<h2 dir="rtl">تشغيل وتحقق</h2>
<p dir="rtl">يحتاج التشغيل Python 3.11 و<code>DEEPSEEK_API_KEY</code> في <code>.env</code> بدون طباعته.</p>
```bash
python -m compileall -q app.py src
python -m pytest -q
```
<p dir="rtl">compileall كان آخر فحص موثق بنجاح. pytest لم يكن متاحاً و<code>tests/test_workflow.py</code> فارغ، لذلك لا ندعي نجاح suite.</p>
<p dir="rtl"><a href="../../AMMAR_CODEX_ROADMAP.md">Roadmap</a> · <a href="https://github.com/loplop05/Register-Guard/pull/4">PR #4</a></p>
