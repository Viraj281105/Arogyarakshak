# ADR-086: When two alike names are joined without asking

- **Status:** Accepted (2027-01-02). Plan item K7.
- **Date:** 2027-01-02
- **Builds on:** ADR-006 (entity resolution). It changes decision 4 there. Issues 29, 62, 63 and 85 stay experiments.

## Context
"No false merges" was true for the 100 pairs the matcher was built on. On 131 harder pairs of two different things, written before scoring, it joined 20: dysphagia / dysphasia, colostomy / colotomy, perineal / peroneal,
"Type 1" / "Type II" diabetes, Patil / Patel Hospital. In the CGHS list it joined 24 pairs of entries, among them ectropion / entropion surgery and "with" / "without" a device.

The cause is the score. It measures how alike two names look, and a long name that differs in one short word, or two real words one letter apart, look as alike as a typing error.

Three more faults came up:
- "Paracetamol 650 mg" and "Paracetamol" were joined, and then "Paracetamol 500 mg" joined them too, because it was compared with each name alone.
- "Dolo 650" did not find "Dolo 650 mg" when "Dolo 500" was in the case as well.
- "City Care Hospital" was "City Hospital", because "care" counted as a word without meaning.

A wrong join hides a medicine or a diagnosis from the case. A question costs one tap.

## Decision
1. **The score alone joins nothing.** Every identifying word needs its partner in the other name, and the numbers must agree. Otherwise the person is asked (`same_name.py`).
2. **Another spelling of a word** sounds the same ("Crosin" / "Crocin", "haemo-" / "hemo-"), or begins alike with the same consonants in the same order and few other letters changed ("Clopidogral"). A consonant more, less or
   different is asked. Eleven pairs of real words that only a vowel keeps apart are listed; ten of them came out of the official lists.
3. **Across scripts** the consonants must agree; the vowels prove nothing. For hospitals the vowels count too, because Patil and Patel are two families.
4. **A hospital is not a clinic.** Two different kinds of facility are asked about. "Care" and "health" are part of a name.
5. **"Type II" is "Type 2"**, after the words type, grade, stage, class, phase and factor only.
6. **A conflict with any name already joined counts.** A conflict or a doubt about one entity no longer hides the right one.
7. **Answers to such questions do not move the thresholds.** They would push the merge threshold up for everybody, although no threshold would have joined these pairs.

## Consequences
- False merges: 0 of 60 on a second unseen set (the matcher before: 8). On the first unseen half 1 of 65 (before: 10); that one was fixed, and the second set was written for the check. See `docs/evaluation/entity-resolution.md`.
- The CGHS list gives one joined pair and the Maharashtra list 18. Twelve of these are one treatment written twice. Seven are entries whose name is incomplete by itself ("Lap" / "Left- Lap", "Biopsy" / "With biopsy").
  NPPA's list gives none, before and after.
- **More questions.** A typing error in a consonant ("Typhoid Fevar" too, a short word) is asked. On the old set the share of true pairs joined without asking fell from 72.9% to 67.8%. No true pair is lost silently that was not lost before.
- Cases already stored are not looked at again.
- A missing detail is still not a difference: "Paracetamol" joins "Paracetamol 650 mg", and "Knee replacement" joins "Left knee replacement".
- Translations ("बुखार" / "Fever") are still missed without the optional model.

## Alternatives
- *A higher merge threshold.* The wrong pairs scored up to 0.97, as high as the right ones.
- *A list of all known medicines and diagnoses, to tell a typing error from a real word.* A word missing in the list (dysphasia) would be joined, and that is the error to avoid.
- *Ask the language model.* It costs a call per pair, needs the network, and cannot be checked by rule.
