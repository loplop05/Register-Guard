<h1 dir="rtl">Workflow وCore Adapter</h1>
<p dir="rtl"><code>run_advisor()</code> يحول AuditRequest إلى AuditReport، و<code>build_advisor_graph()</code> يربط Intake بالـCore.</p>
```mermaid
flowchart TD
 START --> agent
 agent -->|tool call| tools
 tools --> agent
 agent -->|no tool| extract
 extract --> core
 core --> END
```
<h2 dir="rtl"><code>_error_report(message: str) → AuditReport</code></h2><p dir="rtl">يبني تقريراً بقوائم فارغة ورسالة عربية وتحذير؛ لا يحول الخطأ إلى eligible.</p>
<h2 dir="rtl"><code>run_advisor(request: AuditRequest) → AuditReport</code></h2><ol dir="rtl"><li>load_catalog.</li><li>check_eligibility.</li><li>find_alternatives.</li><li>evidence فارغة لأن RAG غير مربوط.</li><li>الحفاظ على needs_review.</li><li>فشل Core يمر إلى تقرير آمن.</li></ol>
<h2 dir="rtl"><code>run_core_for_ready_intake(state: AdvisorState) → dict</code></h2><p dir="rtl">يعيد <code>{}</code> إذا لم تكن الحالة ready أو كان resolved_request هو None؛ وإلا يستدعي run_advisor مرة واحدة ويدمج warnings.</p>
<h2 dir="rtl"><code>build_advisor_graph()</code></h2><p dir="rtl">يسجل عقد Intake وCore ويربط extract → core → END. تكرار تسجيل Intake موثق في <code>AG-IMP-002</code>، وفصل أخطاء Core في <code>AG-IMP-006</code>، والاختبارات في <code>AG-IMP-005</code>.</p>
