# Academic Plan Data

Owner: Khaled

This directory stores manually collected and source-verified academic catalog data.

Planned files:
- courses.csv: Course IDs, names, credits, and review status.
- prerequisites.csv: Official course prerequisites.
- source_refs.csv: References to official academic sources.
- plan_metadata.json: Study plan information and source version.

All course IDs must be stored as strings to preserve leading zeros. Unverified or ambiguous data must remain marked as needs_review.

The eligibility checker uses the verified academic rules. No registration decisions are made here.