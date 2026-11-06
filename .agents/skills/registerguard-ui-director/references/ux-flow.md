# UX scope and user journeys

## Product truth
RegisterGuard is a student-facing **course prerequisite eligibility advisor**, not a registration portal. Pilot: independently reviewed subset of AI-specialization courses at Al-Zaytoonah University of Jordan. Synthetic student data only. RAG explains evidence; deterministic Python decides statuses. A blank prerequisite field is **not** proof of no prerequisites.

## Minimum journey
1. Landing: explain tool and limits; clear primary CTA.
2. Course selection: completed courses; desired courses; search by Arabic name and seven-character course code; remove/edit; optional free-text question.
3. Validation: block empty desired-course submission; clarify ambiguous course names; avoid duplicates and misleading results.
4. Results: group decisions with per-course explanation, prerequisite codes, citations, review status, clear retry/edit action.
5. Alternatives/explanation: up to 3 safe eligible alternatives only where the backend provides them; cite and explain. Explicitly state that seat availability is not verified.

## Required UI states
- First visit / empty selection, loading, successful result, multiple statuses, unknown or unreviewed rule, missing prerequisite, already completed, no alternatives, ambiguous name, missing data/source, backend failure, optional AI unavailable, repeat check.
- Never suppress core results when AI explanation fails; preserve fallback text.
- Every status must use descriptive text, not color only. Check readability in Arabic RTL, and display numeric course IDs as LTR isolated tokens.

## Screen decisions
Recommend a restrained 4-view UX (landing, select, results, alternatives/evidence), but do not force separate pages when a better single results page fits the current implementation. Prefer fewer clicks and visible progress to an artificial wizard.

## Questions before design work
- What is the exact student action here?
- Which backend fields are actually available?
- What must be visible before users can trust the outcome?
- What happens if sources or the AI are unavailable?
- Can a first-time user finish without needing explanation?
