# Student Advisor Agent

## Purpose

Student Advisor هو مسار LangGraph يشرح للطالب معلومات المواد ونتائج الأهلية بطريقة آمنة. هو ليس نظام تسجيل رسمي، ولا يقرر المقاعد أو التسجيل الفعلي.

المبدأ الأساسي: **Core الحتمي هو المصدر الوحيد لقرار الأهلية**. GPT-6 Luna يفهم الطلب، يطلب أدوات القراءة، ويقترح مسودة شرح؛ لكنه لا يستطيع تحويل `needs_review` إلى `eligible`.

## التنفيذ الحالي

المسار الإنتاجي هو:

```text
HumanMessage
  → understand_request
  → resolve_request
  → core أو catalog_operations
  → advisor_agent
  → advisor_tools (اختياري)
  → capture_advisor_draft
  → validate_advisor
  → render_advisor أو advisor_fallback
```

يبدأ [graph.py](graph.py) من `understand_request`. مسار Intake القديم محفوظ للتوافق داخل [intake.py](intake.py)، بينما `workflow.py` يعمل كواجهة توافقية لـ`build_advisor_graph()` وCore.

## الملفات والمسؤوليات

| الملف | المسؤولية |
|---|---|
| `state.py` | `AdvisorState` المشترك، رسائل LangGraph، الطلب الحالي، نتائج Core، fingerprints، عمليات Advisor والأخطاء. Reducer `add_messages` يحافظ على سجل المحادثة. |
| `llm.py` | واجهة توافقية تنشئ عميل GPT-6 Luna المشترك من OpenAI Responses API عند الحاجة. اختيار النموذج والاعتماد والمهل مركزية في `src/openai_provider.py`. |
| `intake.py` | Intake القديم، تطبيع IDs، Matcher resolution، grounding للـAcademicContext، حدود الطلب، structured extraction، وfail-closed errors. `build_intake_graph()` يبني Intake graph بدون توليد ملفات أو اتصال Mermaid. |
| `request_understanding.py` | Structured Request Understanding، العمليات لكل مادة، request relation، clarification، mapping إلى intent القديم، وحل المراجع deterministic لاحقاً. |
| `advisor_context.py` | `ADVISOR_SYSTEM_PROMPT` و`build_advisor_context()` لبناء Trusted Context من الحالة. |
| `advisor_models.py` | Pydantic schemas: `AdvisorDraft`, `EligibilityClaim`, `CourseInformationClaim`. النماذج ترفض الحقول الزائدة. |
| `advisor_tools.py` | `lookup_course_details_tool` للقراءة من Catalog و`submit_advisor_answer_tool` لالتقاط مسودة LLM. Submit لا يقرر الأهلية. |
| `advisor_nodes.py` | استدعاء Advisor LLM، tool routing، حد أدوات القراءة، التقاط Submit، وربط `tool_call_id`. |
| `advisor_validation.py` | التحقق من Draft مقابل Core وCatalog وfreshness، ورفض claims غير الموثوقة. |
| `advisor_rendering.py` | الرد النهائي deterministic بالعربي، أسماء المواد، ترجمة أسباب Core، prerequisite warnings، وfallback. |
| `freshness.py` | request/catalog fingerprints والتحقق من صلاحية Core context. |
| `core_adapter.py` | تشغيل Core الحقيقي وتحويل النتيجة إلى حالة LangGraph مع الحفاظ على `AuditReport`. |
| `graph.py` | تجميع الـnodes والـedges و`ToolNode` و`InMemorySaver` والـrecursion limit. |
| `student_advisor.py` | Compatibility facade لاستيرادات Advisor القديمة، وlegacy deterministic intent helpers. |
| `workflow.py` | Compatibility facade لـ`run_advisor()` و`run_core_for_ready_intake()` و`build_advisor_graph()`. |

## Request Understanding وOpenAI

`understand_student_request()` يستعمل structured Pydantic output غير موثوق من GPT-6 Luna. المخرج لا يعتبر Course ID موثقاً؛ كل `course_reference` يمر بعد ذلك عبر Matcher.

العمليات تحفظ بشكل مستقل، مثلاً:

```text
eligibility → 0142231
course_information → 0142240
```

يمكن أن تحمل المادة نفسها العمليتين. `relation_suggestion` من LLM مجرد اقتراح؛ القرار النهائي بين `new_request` و`clarification` و`uncertain` deterministic.

Structured tool calls تستخدم scoped `thinking=disabled` حيث يلزم forced structured/tool calling. لا يتم تغيير `get_llm()` على مستوى النظام في هذا المسار.

## Matcher وCore وCatalog

### Matcher

`intake.py` يستعمل `src.knowledge.course_matcher.match_course()` لحل الاسم العربي أو الإنجليزي أو alias إلى Course ID canonical. الحالات `ambiguous` و`not_found` لا تنتج ID مخترعاً؛ بل تؤدي إلى clarification.

### Core

`core_adapter.py` يستعمل عقود `AuditRequest` و`AuditReport` من `src/contracts.py`، ويستدعي Core الحقيقي. الحالات المعتمدة هي `eligible`, `ineligible`, `already_completed`, و`needs_review`.

`needs_review` تعني أن التغطية أو القاعدة غير مكتملة، ولا يجوز عرضها كأهلية مؤكدة.

### Catalog

`lookup_course_details_tool` يقرأ `Course` من Catalog فقط. معلومات الاسم، الساعات، التصنيف، review status، وprerequisite review status يجب أن تطابق Catalog الحالي. Catalog لا يتخذ قرار الطالب.

## Validation وFallback وRendering

قبل العرض:

1. يجب وجود Submit واحد صالح.
2. يجب مطابقة claims لمخرجات Core أو Catalog الحالية.
3. يجب أن يكون Core context حديثاً حسب fingerprints عند الحاجة.
4. أي claim غير مدعوم يؤدي إلى fallback آمن.

`advisor_rendering.py` يبني الجواب من النتائج الموثوقة، وليس من `proposed_answer`. لذلك يمكنه عرض اسم المادة بالعربي مع ID، وشرح deterministic لأسباب Core، مع إبقاء المراجع والتحذيرات وعدم اختراع citations.

إذا فشل Intake أو Advisor، تبقى النتائج fail-closed ولا ينفذ Core على طلب غير مكتمل.

## Mixed requests وMulti-turn

في الطلب المختلط، كل عملية لها outcome مستقل. يجب أن ينجح مصدر Eligibility من Core ومصدر Course Information من Catalog حتى يمر Mixed validation.

`AdvisorState` يستخدم `thread_id` من LangGraph checkpointer. عند طلب جديد يتم مسح `resolved_request`, checks, alternatives, fingerprints وAdvisor state الخاصة بالطلب السابق. clarification فقط تستمر إذا أثبتت الحدود deterministic أنها مرتبطة بالطلب النشط.

لا يجوز استخدام نتيجة Core قديمة بعد تغيّر الطلب أو Catalog.

## Public entry points

```python
from src.agent.graph import build_advisor_graph
from src.agent.workflow import build_advisor_graph as build_compatible_graph
from src.agent.core_adapter import run_advisor
from src.agent.intake import build_intake_graph

graph = build_advisor_graph()
result = graph.invoke(
    {"messages": [{"role": "user", "content": "شو اسم المادة 0142231؟"}]},
    {"configurable": {"thread_id": "demo-thread"}},
)
```

`run_advisor(request)` هو adapter deterministic لـCore، وليس مسار LLM. `build_intake_graph()` موجود في `src.agent.intake`; لا تفترض وجوده من `src.agent.workflow` إلا بعد اعتماد compatibility contract من الفريق.

## البيئة

المشروع يستخدم Python 3.11 والـvirtual environment الخاصة بالـintegration worktree. الحزم المطلوبة تشمل LangGraph، LangChain Core، LangChain OpenAI، Pydantic، وpython-dotenv. يعتمد Agent الإنتاجي على GPT-6 Luna من OpenAI فقط. لا توجد حزمة DeepSeek ضمن اعتماديات التشغيل؛ أدوات Ollama القديمة تخص التشخيص المحلي والتجارب التاريخية فقط ولا تعمل كبديل إنتاجي.

يتطلب استدعاء Luna مفتاح `OPENAI_API_KEY` في بيئة الخادم أو ملف `.env` المحلي غير المتعقب. `OPENAI_MODEL` ثابت على `gpt-6-luna`. يضبط `OPENAI_REQUEST_DEADLINE_SECONDS` المهلة الشاملة حتى 30 ثانية، وتحدد متغيرات `OPENAI_*_MAX_*_TOKENS` حدود السياق والإخراج. لا تضع المفتاح في Git أو frontend ولا تطبع قيمته. تعرض readiness وجود الإعداد فقط ولا تختبر الاتصال.

الاختبارات الافتراضية لا تستدعي OpenAI؛ تستخدم Fake LLM حيث يلزم. عند غياب المفتاح أو تعذر المزود، تبقى نتائج Core deterministic وتعرض مسارات fallback الآمنة.

## الاختبارات والتحقق

تشغيل الاختبارات المتاحة:

```bash
cd /home/abdullah/Projects/registerguard-abdullah-agent-integration
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 \
  .venv/bin/python -B -m pytest -q -p no:cacheprovider \
  tests/agent tests src/knowledge/test_course_matcher.py tests/test_special_rules.py
```

في آخر تحقق محلي تم تشغيل 195 اختباراً: 148 Agent temporary tests، 2 focused blocker tests، و45 Team tests، وكلها `passed`. هذه نتيجة محلية وليست بديلاً عن suite Rakan الدائمة؛ بعض الاختبارات ما زالت محفوظة خارج المستودع في `/tmp`.

للتأكد من سلامة المصدر:

```bash
.venv/bin/python -B -m compileall -q src/agent
git diff --check
```

## Completed / Pending / Unverified

### Completed locally

- LangGraph Student Advisor workflow.
- Request Understanding والعمليات لكل مادة.
- Matcher/Core/Catalog integration.
- Core-only eligibility authority.
- Structured Advisor draft، validation، fallback، وArabic deterministic rendering.
- Freshness وthread request boundaries.
- إزالة Mermaid/file-writing side effects من `build_intake_graph()`.
- Offline regression and selected controlled live evaluations.

### Pending

- نقل الاختبارات المؤقتة إلى `tests/agent/` بواسطة Rakan.
- تأكيد public compatibility path لـ`build_intake_graph()` مع Ammar.
- مراجعة aliases في RG-07 مع Khaled.
- تأكيد prerequisite coverage وcredits وsource review من ملاك البيانات الأكاديمية.

### Unverified or unavailable

- لا ندّعي ضمان natural-language accuracy من أمثلة Fake LLM أو عدد محدود من live scenarios.
- Scenario 7 أظهر limitation: النظام يحافظ على `needs_review` عند نقص التغطية الأكاديمية، لكن clarification policy ليست مكتملة لكل حالة نقص معلومات الطالب مقابل نقص rule coverage.
- RG-08 RAG غير مدمج. لا توجد `SearchHit` retrieval results مصطنعة، ولا يملك RAG أي سلطة على Eligibility.

## RG-08 boundary

عندما يسلّم Khaled contract حقيقياً لـRG-08، يجب أن يحدد شكل `SearchHit`، طريقة retrieval، source references، review status، وحدود الفشل. التكامل المستقبلي يجب أن يضيف evidence للشرح فقط؛ لا يسمح لـRAG بتعديل Core decision.

## Team integration guidance

- **Ammar:** راجع target branch، State keys، Public APIs، وCore adapter قبل الدمج.
- **Khaled:** راجع canonical names وaliases في RG-07، وقدّم RG-08 API الحقيقي لاحقاً. لا يتم تعديل ملفات `src/knowledge/` من هذا المسار.
- **Rakan:** حوّل الاختبارات المؤقتة إلى permanent tests تغطي operations، E2E، validation، freshness، failure paths، وMatcher ambiguity.
- **Abdullah:** لا يضيف أي academic rule داخل Agent؛ أي تغيير في Contracts أو Core يحتاج تنسيقاً منفصلاً.

هذا المستند يصف التنفيذ الحالي فقط؛ لا يعني أن PR مدموج أو أن النظام جاهز للإنتاج الرسمي أو التسجيل الجامعي.
