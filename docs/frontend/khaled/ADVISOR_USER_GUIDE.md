# RegisterGuard Advisor guide

Open **AI Advisor** from the workspace. General mode keeps your plan private. You can ask in English or Arabic, use a reviewed course name or alias, or include the seven-digit course ID. Try “What are the prerequisites of Machine Learning and Deep Learning?”, “What does Programming Principles unlock?”, or “كيف أخطط لمواد الفصل الجاي إذا أنا طالب جديد؟”.

Choose a course in the Advisor or use **Ask AI Advisor** from CourseTree. A course named in your question takes precedence. A follow-up with a pronoun can use the last course you explicitly discussed. If the name is ambiguous, supply the exact name or ID. “No prerequisites are recorded” means the reviewed catalog has complete prerequisite coverage for that course. Where coverage is incomplete, the reply says so.

## Personalized planning

Enable **Share my current plan with the Advisor** to use your selections and entered academic facts. Open **Review shared information** to inspect the fields. Ask “Which courses did I select?”, “Which prerequisites am I missing?”, or “What if I complete Programming Principles?”. The server checks the snapshot against the current catalog and recomputes through Core. The snapshot is omitted when sharing is off, and it stays out of the model request and conversation memory. Changing the shared inputs or selected course clears the visible conversation and starts a new thread. Returning to Advisor starts in General mode. Threads are held in server memory for up to 30 minutes of inactivity and 20 turns.

The hypothetical checks a named completion without changing the saved plan or adding credit hours. Choose documented exemptions separately from completed courses. Use **Planner → Check eligibility** to see the full deterministic result, including positive eligibility and exact conditions. Any status is advisory. Actual enrollment, seats, timetable conflicts, and official decisions remain outside the application.

## Academic content

Advisor messaging availability and academic publication are separate. The system may retrieve course-content evidence privately and return a review notice. Academic answers, excerpts, and citations remain gated at `review_pending`. If the reviewed catalog can answer part of a question, that part can still be shown. A connector failure keeps the draft available for retry. Use **Clear conversation** to reset the active thread.

## Start the combined local candidate

Use the local workspace runtime with Python 3.11, the existing ignored project-root `.env`, the authorized evaluated RG08 index, and Ollama serving `qwen3:4b`. The workspace runtime includes the verified sentence-transformers 5.7.0 and multilingual E5 dependencies. Keep the DeepSeek credential in the backend environment.

From the final worktree, use two PowerShell terminals:

```powershell
# Terminal 1 — backend
$python = (Resolve-Path '..\RegisterGuard-Runtime\Scripts\python.exe').Path
$env:RG08_INDEX = (Resolve-Path '..\RG08_Backups\RG08_Full_Index_20261127_145013_381330\rg08_full_index.json').Path
$env:RG08_PREWARM = '1'
$env:RG_ADVISOR_MESSAGING = 'local'
$env:RG_ADVISOR_ORIGIN = 'http://127.0.0.1:4180'
& $python -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000 --no-proxy-headers --no-access-log
```

```powershell
# Terminal 2 — frontend
npm --prefix frontend run build
npm --prefix frontend run preview -- --host 127.0.0.1 --port 4180 --strictPort
```

Visit [the local workspace](http://127.0.0.1:4180/). Check `/api/v1/health` and `/api/v1/advisor/readiness` on the same origin. Expect `configured`, `knowledge=verified`, `messaging=available`, and `content_release=review_pending`. Public activation and Pages behavior remain governed by the [frontend runtime documentation](../../../frontend/README.md) and [joint acceptance record](../../AM51_JOINT_ACCEPTANCE.md). Stop each terminal with Ctrl+C. The Ollama service can stay running if another project uses it.

`RG08_PREWARM=1` initializes the verified retrieval encoder in the background
once per API worker. It does not send a question, call the generator, or
publish evidence. Readiness still describes configuration. A syllabus
question sent before warm-up completes can still wait for initialization.

## Hands-on acceptance

| Ask or do | Expected result |
| --- | --- |
| “I’m new. How do I plan my first semester?” | Planning steps and questions about placement or documented exemptions. |
| Ask for Machine Learning prerequisites, then “طيب شو المواد اللي بتعتمد عليها مباشرة؟” | `0142210` first. The follow-up lists four direct dependents with a single Machine Learning heading. |
| Ask the follow-up in a fresh thread, then reply “مشين ون” | One clarification, followed by the same dependents. |
| Opt in to a synthetic plan with 12 passed hours, then ask “قديش معي ساعات ناجحة؟” | The reply uses 12 only while the plan is shared. The Planner remains the source of eligibility decisions. |
| Select Machine Learning and ask “شو رح أدرس بهاي المادة؟” | A review, unsupported, or temporary failure message depending on the private result. The browser displays no academic evidence. |
| Ask about intellectual property in the learning outcomes of `0114150`. Then ask “Which of those topics involve intellectual property?” | The first request targets the stated course. The second uses the same course and checks the named topic. |
| Ask for a syllabus comparison between OOP and Data Structures | The Advisor asks for separate content questions to keep source scopes separate. |
| Ask whether Data Structures covers violin tuning | No supporting evidence. |
| Ask an authorized reviewer to inspect the `0114150` candidate | Use the restricted [Knowledge review command](../../../data/knowledge/RG08_WORKLOG.md#restricted-review-and-release-handoff) to inspect the exact quotation, active page, and section. |

## Advisor architecture acceptance

In General mode, ask what Professional Ethics covers, then ask in Arabic about intellectual property. The two requests should resolve to 0114150. Ask for Linear Algebra topics in English and Arabic. Both should resolve to 0101221 and use the same overview operation. Ask what skills you develop in the course to test outcomes routing. Use the private reviewer for the actual content and source pages.

For a compound request, ask “How many credits is Linear Algebra, and what does the syllabus cover?” Expect the recorded Catalog credits and a separate academic content status. Ask whether Information Retrieval teaches violin tuning and expect abstention. Two-course comparisons require separate course questions. Share the synthetic plan with 12 passed hours and final semester No to check the plan boundary, then turn sharing off and clear the conversation.
