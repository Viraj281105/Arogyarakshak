# Invented policy schedules, discharge summaries and prescriptions (K4)

| File | Papers | Use |
|---|---|---|
| `case_documents_dev_synthetic.jsonl` | 20 | The rules were built on these |
| `case_documents_test_synthetic.jsonl` | 21 | Scored once on 2026-12-29 with commit `cfcdaea`. **Spent** |
| `case_documents_test2_synthetic.jsonl` | 21 | Scored once on 2026-12-29 with commit `486ea01`. **Spent** |

Every paper, person, hospital, insurer and number is invented. All were written by the author of the readers. The Hindi and Marathi papers are
unreviewed. Results and limits: `docs/evaluation/case-documents.md`.

One paper on each line: `id`, `type` (`policy_schedule`, `discharge_summary`, `prescription`), `language`, `text`, `fields` (each with `state`
`found` or `not_found`, and `value`), and `lines` (limits of a policy, or the medicines and unread lines of a prescription).
A field that the paper does not state is labelled `not_found`: a value read there counts as wrong.

`u-ps` papers of the second set leave one cataract limit unlabelled. The file stays as it was scored.
