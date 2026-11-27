# RG-08 — Source Evidence Review

Date: 2026-11-26 | Internal pilot only | Course 0114150

## Scope and provenance
AI-assisted review separate from the local Qwen model, not independent human approval or a blind benchmark. Inputs: original five-page university-branded syllabus, `rg08_final_live_e2e_diagnostic.json`, `rg08_final_quality_gap_trace.json`, and fresh audit. Original PDF SHA-256 verified: `2befce79dbd0073c8f29448634c75467d1ccf1dd1fa66ca727ce89b0572e3aba`, matching audit. Source program is Software Engineering; plan year unspecified. Adapted PDF and index bytes were not supplied for this review; exact indexed-span verification remains pending.

## Case review
| Case | Source evidence / finding | Assessment |
|---|---|---|
| pos_en_privacy | p1: privacy and electronic surveillance | Draft supported |
| pos_en_prof_codes | p1: professional codes of ethics; p2 K4 | Draft supported |
| pos_ar_cyber | p1: cyberattacks and cybersecurity; p3–4 week 4: Computer and Internet Crime | Meaning supported; English answer to Arabic question |
| pos_ar_ip | p1 protection of intellectual property; p2 K3; p3–4 weeks 9–10 | False abstention; trace selected unrelated week 1 quote despite relevant rank-1 chunk |
| negative_en_cloud | p4 week 12 software ethics / project task, no cloud provider | Correct abstention |
| negative_en_gdpr | p3–4 week 7 privacy and law; no six specified articles | Correct abstention |
| negative_ar_neural | p3–4 week 9 intellectual property, no activation equation | Correct abstention |
| negative_ar_law | p3–4 week 7 privacy and law; no named Jordanian statute | Correct abstention |
| core_en, core_ar | Registration authority belongs to Core | Expected routing (2 cases) |
| operational_en, operational_ar | p1 division information blank; p4–5 week 16 final exam, no current time/room | Correct abstention (2 cases) |
| outage simulation | Diagnostic reports URLError and abstention | Expected behavior; simulated only |

## Findings and release boundary
Three of four positive questions generated drafts; all three are semantically supported by the original source in this small sample. Four unsupported questions abstained; two registration questions routed to Core; two operational questions abstained. No execution errors reported. The adapted course-description excerpt is a paraphrase, not a verbatim university quotation. Preserve adapted and original source provenance separately. Same-model judges and this non-blind AI review do not establish general semantic reliability.

Keep student_facing, human_verified and deployment_approved false. Evidence-only integration is an internal experiment; never promote a draft to an approved answer. Only 0114150 is locally approved for indexing; 60 courses remain blocked. Fresh audit reports 51 matching active PDF hashes, six recorded mismatches and four missing/legacy hash records; do not overwrite hashes or broaden ingestion without source review. Redistribution permission is unverified. Known quality issues (quote selection and Arabic language mismatch) deferred for pilot handoff, not fixed.

## Human review gate
Before student-facing activation, a human reviewer must independently inspect exact spans against the adapted PDF and original source, confirm source identity and usage permissions, label a genuinely blind evaluation set, assess unsupported and partially supported answers, and approve release explicitly. This report does not satisfy that gate. Core/Agent modifications remain their owners' responsibility.
