<h1 dir="rtl">LLM Configuration</h1>
<p dir="rtl"><code>src/agent/llm.py</code> هو factory واحد لإنشاء <code>ChatDeepSeek</code> حتى لا تكرر العقد إعداد العميل ويمكن استبداله في الاختبارات.</p>
<h2 dir="rtl"><code>get_llm() → ChatDeepSeek</code></h2><p dir="rtl">لا توجد parameters. يحمّل <code>.env</code>، يقرأ <code>DEEPSEEK_API_KEY</code>، يختار <code>DEEPSEEK_MODEL</code> أو <code>deepseek-flash</code>، ثم ينشئ العميل بـtemperature=0 وtimeout=60 وmax_retries=2. غياب المفتاح يرفع RuntimeError. المستدعيان: <code>call_intake_model()</code> و<code>extract_intake_data()</code>.</p>
```text
DEEPSEEK_API_KEY=***
DEEPSEEK_MODEL=deepseek-flash
```
<p dir="rtl">المثال شكلي؛ لا تحفظ مفتاحاً حقيقياً. secret scanning في <code>AG-IMP-008</code>، واستدعاءا LLM في <code>AG-IMP-004</code>، وفصل diagnostic في <code>AG-IMP-006</code>.</p>
