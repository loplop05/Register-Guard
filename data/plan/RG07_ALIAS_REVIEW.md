# RG-07 Alias Review — 2026-11-02

**Scope:** Student-confirmed informal names plus assistant-proposed English translations, all matching IDs in `data/plan/courses.csv`. This is **project alias terminology**, not a claim of official English catalog titles.

**Review statuses:** All entries are currently `verified` for the RegisterGuard project (as authorized by the student). `source_ref` distinguishes `project_confirmed_student_aliases`, `project_suggested_english_translation`, and `project_suggested_aliases`.

**Important:** Arabic canonical course names already resolve from `courses.csv` and are not redundantly duplicated in the alias CSV. The matcher accepts exact full references/aliases, not sentences. Generic short terms (e.g. `مقدمة`, `مبادئ`, `نظم`, `أمن`) are student-confirmed but should be monitored as the catalog expands; if they become ambiguous, add the conflicting mapping or mark an alias `needs_review` rather than guessing.

**Data snapshot:** 61 courses, 194 normalized-unique alias rows, 61 English full-name translation proposals, zero cross-course normalized collisions at time of generation.

## Proposed English full-name matches

| Course ID | Official Arabic catalog title | English matching name (project proposal) |
|---|---|---|
| `0420101` | العلوم العسكرية | Military Science |
| `0420115` | الاتصال والتواصل باللغة العربية | Arabic Language Communication |
| `0420123` | الاتصال والتواصل باللغة الإنجليزية | English Language Communication |
| `0420151` | التربية الوطنية | National Education |
| `0420171` | مهارات حياتية | Life Skills |
| `0420241` | القيادة والمسؤولية المجتمعية | Leadership and Community Responsibility |
| `0420261` | الريادة والابتكار | Entrepreneurship and Innovation |
| `0420112` | الثقافة الإسلامية | Islamic Culture |
| `0420134` | الرياضة والصحة | Sports and Health |
| `0420142` | الحضارة الإنسانية | Human Civilization |
| `0420155` | القانون في حياتنا | Law in Our Lives |
| `0420172` | الثقافة الرقمية | Digital Culture |
| `0420201` | الإسعافات الأولية | First Aid |
| `0420253` | التنمية والبيئة | Development and Environment |
| `0420341` | أساسيات اللغة الألمانية | Fundamentals of the German Language |
| `0420392` | أساسيات علم النفس | Fundamentals of Psychology |
| `0101101` | تفاضل وتكامل (1) | Calculus I |
| `0101140` | إحصاء واحتمالات | Statistics and Probability |
| `0112110` | رياضيات متقطعة | Discrete Mathematics |
| `0112120` | مبادئ البرمجة | Principles of Programming |
| `0112220` | برمجة كينونية | Object-Oriented Programming |
| `0114150` | مهارات الاتصال وأخلاقيات المهنة | Communication Skills and Professional Ethics |
| `0125130` | مقدمة في تكنولوجيا المعلومات | Introduction to Information Technology |
| `0125220` | برمجة تطبيقات الإنترنت (HTML) | Internet Application Programming (HTML) |
| `0142314` | بحوث العمليات | Operations Research |
| `0142334` | تنقيب البيانات | Data Mining |
| `0142335` | مبادئ استرجاع المعلومات | Principles of Information Retrieval |
| `0142340` | علم الإدراك والمعرفة | Cognitive Science and Knowledge |
| `0142351` | الروبوتات | Robotics |
| `0142436` | تطبيقات التعلم الآلي | Machine Learning Applications |
| `0142441` | معالجة اللغات الطبيعية | Natural Language Processing |
| `0142442` | الشبكات العصبونية والتعلم العميق | Neural Networks and Deep Learning |
| `0142443` | الرؤية الحاسوبية | Computer Vision |
| `0142490` | تدريب ميداني | Field Training |
| `0142491` | منهجية بناء مشروع | Project Development Methodology |
| `0142492` | مشروع التخرج | Graduation Project |
| `0112212` | تراكيب البيانات | Data Structures |
| `0112313` | الخوارزميات | Algorithms |
| `0142210` | نظم الحوسبة لعلم البيانات والذكاء الاصطناعي | Computing Systems for Data Science and Artificial Intelligence |
| `0142211` | الإحصاء والاحتمالات في الذكاء الاصطناعي | Statistics and Probability in Artificial Intelligence |
| `0142220` | برمجة علوم البيانات والذكاء الاصطناعي (1) | Programming for Data Science and Artificial Intelligence I |
| `0142230` | أساسيات علم البيانات | Fundamentals of Data Science |
| `0142231` | أساسيات الذكاء الاصطناعي | Fundamentals of Artificial Intelligence |
| `0142232` | التعلم الآلي | Machine Learning |
| `0142251` | قواعد البيانات | Databases |
| `0142321` | برمجة علوم البيانات والذكاء الاصطناعي (2) | Programming for Data Science and Artificial Intelligence II |
| `0142433` | البيانات الضخمة | Big Data |
| `0101221` | جبر خطي (1) | Linear Algebra I |
| `0101272` | تحليل عددي (1) | Numerical Analysis I |
| `0142337` | أمن البيانات | Data Security |
| `0142338` | معالجة الصور الرقمية | Digital Image Processing |
| `0142339` | قواعد البيانات المتقدمة | Advanced Databases |
| `0142410` | نظرية الألعاب | Game Theory |
| `0142411` | تطبيقات إنترنت الأشياء | Internet of Things Applications |
| `0142431` | النظم المبنية على الموقع | Location-Based Systems |
| `0142450` | تحليلات البيانات المتقدمة | Advanced Data Analytics |
| `0142451` | مواضيع مختارة في الذكاء الاصطناعي (1) | Selected Topics in Artificial Intelligence I |
| `0142453` | مواضيع مختارة في الذكاء الاصطناعي (2) | Selected Topics in Artificial Intelligence II |
| `0120001` | مهارات الحاسوب الاستدراكية | Remedial Computer Skills |
| `0420001` | اللغة العربية الاستدراكية | Remedial Arabic Language |
| `0420002` | اللغة الإنجليزية الاستدراكية | Remedial English Language |

## Local validation

- 61 canonical course IDs + 61 canonical Arabic names + 194 alias CSV rows + 61 full English translations: **377 individual matching checks passed** using the patched matcher and final CSV.
- **30 `unittest` test methods passed** with the actual aliases CSV present (the test file has three additional coverage methods).
- A compatibility issue was found in the original matcher when a custom test `catalog_path` was combined with the newly present default alias file. The included patched matcher isolates custom catalogs from default aliases unless `aliases_path` is passed explicitly.
- After copying the three files, re-run `python -m unittest src.knowledge.test_course_matcher -v` in the user repo. Container results do not substitute for validation on the user computer.

## Files for the repository

- `data/plan/course_aliases.csv`
- `src/knowledge/course_matcher.py` (fix for custom catalog + default aliases)
- `src/knowledge/test_course_matcher.py` (30 methods, adds alias coverage and custom catalog checks)

Keep the feature branch `feat/khaled-course-matcher-rag`; do not add these files to the existing academic-data PR #5.
