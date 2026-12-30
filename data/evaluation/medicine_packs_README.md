# Invented medicine strips, boxes and bottles (M4)

| File | Packs | Use |
|---|---|---|
| `medicine_packs_dev_synthetic.jsonl` | 12 | The rules were built on these |
| `medicine_packs_test_synthetic.jsonl` | 22 | Scored once on 2026-12-30 with commit `c2455eb`. **Spent** |
| `medicine_packs_test2_synthetic.jsonl` | 22 | Scored once on 2026-12-30 with commit `b485115`. **Spent** |

Every brand, maker, batch and price is invented. All packs were written by the author of the reader.

One pack on each line: `id`, `text`, and `gold` with `name`, `strength`, `form`, `contents` and `price`. A key that is not there means that
the pack does not state the value, or states two: a value filled in there counts as wrong. The name is the ingredient the strength belongs
to; a preservative or a buffer is no part of it. Contents are what the price is for.

## Pass mark, written before the first score, the same for both sets

1. Typed text: at least 80% of the stated values read, and no pack with a wrong name or strength filled in.
2. Drawn pictures through the real text recognition: at least 65% read, and at most one pack with a wrong name or strength.
