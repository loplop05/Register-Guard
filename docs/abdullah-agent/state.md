<h1 dir="rtl">AdvisorState</h1>
<p dir="rtl">TypedDict يصف قاموس الحالة المشترك. <code>total=False</code> يسمح بغياب المفتاح في partial update، بينما <code>| None</code> يسمح بقيمة None إذا وُجد المفتاح.</p>
```python
class AdvisorState(TypedDict, total=False):
    resolved_request: AuditRequest | None
    intake_status: Literal["ready", "needs_clarification", "error"]
    messages: Annotated[list[AnyMessage], add_messages]
    checks: list[CourseCheck]
    alternatives: list[Alternative]
    warnings: list[str]
```
<h2 dir="rtl">الحقول</h2>
<table dir="rtl"><tr><th>Field</th><th>المعنى</th><th>المستهلك</th></tr><tr><td>request</td><td>الطلب الأصلي.</td><td>التطبيق.</td></tr><tr><td>resolved_request</td><td>طلب مطبّع أو None.</td><td>Intake ثم Core.</td></tr><tr><td>intake_status</td><td>ready/needs_clarification/error.</td><td>routing.</td></tr><tr><td>checks</td><td>قرارات Core.</td><td>Advisor/UI.</td></tr><tr><td>alternatives</td><td>بدائل Core فقط.</td><td>UI.</td></tr><tr><td>retrieved_evidence</td><td>SearchHit؛ فارغة قبل RAG.</td><td>Evidence.</td></tr><tr><td>messages</td><td>تاريخ الحوار مع add_messages.</td><td>كل العقد.</td></tr><tr><td>warnings</td><td>تراكمية؛ لا reducer.</td><td>كل node.</td></tr></table>
<p dir="rtl"><strong>الدورة:</strong> الرسالة تدخل messages، Intake يكتب الحالة، وCore يقرأ resolved_request فقط عند ready. TypedDict لا يفرض runtime validation؛ reducers تختلف من field لآخر. عدم وضوح ownership موثق في <code>AG-IMP-007</code>، والاختبارات في <code>AG-IMP-005</code>.</p>
