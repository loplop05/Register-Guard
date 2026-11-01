<h1 dir="rtl">Intake Agent</h1>
<p dir="rtl">Intake يحول كلام الطالب إلى AuditRequest آمن، أو سؤال توضيح، أو خطأ. لا يقرر الأهلية؛ ذلك مسؤولية <code>src/core</code>.</p>
```mermaid
flowchart LR
 M[Student messages] --> A[call_intake_model]
 A -->|tool call| T[normalize_course_ids_tool]
 T --> A
 A --> X[extract_intake_data]
 X --> R[ready/clarification/error]
```
<h2 dir="rtl">التطبيع</h2>
<p dir="rtl"><code>InvalidCourseIDError</code> خطأ domain-specific. <code>normalize_course_id(raw_id: str) → str</code> يتحقق من النوع، يزيل المسافات، يحول الأرقام العربية، ويطلب سبعة أرقام ASCII مع حفظ الصفر البادئ. <code>normalize_course_ids(course_ids: list[str]) → list[str]</code> يكرر ذلك ويحذف التكرار مع حفظ الترتيب. الأداة <code>normalize_course_ids_tool</code> غلاف LangChain ولا تتخذ قراراً.</p>
<p dir="rtl">مثال: <code>[" ٠١٤٢٢٣٠", "0142230"] → ["0142230"]</code>. النوع الخاطئ يرفع TypeError، والرقم الفارغ/الناقص يرفع InvalidCourseIDError؛ لا يتم تخمين الأصفار.</p>
<h2 dir="rtl">النموذج والرسائل</h2>
<p dir="rtl"><code>IntakeExtraction</code> يفرض completed IDs، و<code>completed_courses_explicitly_empty</code>، وdesired IDs، وneeds_clarification، والسؤال. الحقل الصريح يفرق بين «لم يذكر المجتاز» و«لم يجتز شيئاً».</p>
<p dir="rtl"><code>call_intake_model(state: AdvisorState) → dict</code> يقرأ كل messages، يضيف system prompt، يربط أداة التطبيع، ويرجع <code>{"messages": [response]}</code>. <code>get_student_messages(state) → list[str]</code> يأخذ HumanMessage فقط ويرفض غياب الطالب أو content غير النصي.</p>
<h2 dir="rtl"><code>extract_intake_data(state: AdvisorState) → dict</code></h2>
<ol dir="rtl"><li>يجمع رسائل الطالب زمنياً.</li><li>يستدعي structured LLM.</li><li>يطبع القوائم.</li><li>يطلب clarification عند النقص أو التناقض.</li><li>يبني AuditRequest فقط في ready.</li><li>يعامل InvalidCourseIDError كسؤال والخطأ العام كـerror مع warning.</li></ol>
<p dir="rtl">في clarification أو error يكون <code>resolved_request=None</code>. في ready تكون الرسالة المجمعة جزءاً من الطلب. هذا validation boundary يمنع LLM من تمرير طلب ناقص.</p>
<h2 dir="rtl">Routing والـGraph</h2>
<p dir="rtl"><code>route_after_agent(state) → str</code> يعيد tools أو extract أو tool_limit_error؛ يرفع ValueError بلا messages. <code>handle_tool_call_limit</code> يوقف الحلقة عند <code>MAX_TOOL_CALLS=3</code>، و<code>handle_intake_tool_error</code> يعطي رسالة عربية آمنة. <code>build_intake_graph()</code> يسجل العقد ويعيد graph compiled.</p>
<p dir="rtl">توليد PNG موثق في <code>AG-IMP-003</code>، عدّ الأدوات عبر التاريخ في <code>AG-IMP-001</code>، استدعاءا LLM في <code>AG-IMP-004</code>، والاختبارات في <code>AG-IMP-005</code>.</p>
<h2 dir="rtl">المفاهيم</h2><ul dir="rtl"><li>Structured extraction يفصل اللغة عن القرار.</li><li>Python validation يحمي من أخطاء النموذج.</li><li>Partial state update يعيد الحقول المتغيرة فقط.</li><li>Fail closed يعني أن النقص لا يتحول إلى نجاح.</li></ul>
