# ADR-056: Letters are checked figure by figure, against drafts of the real model

- **Status:** Accepted (2026-12-26). Item B8 of the module plan.

## Context
Until now the letter pipeline had only been tested with stand-ins for the language model. On 2026-12-26 invented cases were drafted for the first time by the real one
(`openai/gpt-oss-120b`). The recorded drafts showed:
- Nearly every draft ended with "[Your Name]" or "[Contact Information]" and was refused for it, so most people would have received the standard letter.
- The medical step invented figures ("within 72 hours of symptom onset") and unnamed studies, and the letter repeated them as facts.
- An **approved** letter said clinical evidence was "annexed hereto as Annexure A". Nothing was attached.
- For a hospital bill alone, the model wrote an appeal against "the recent denial". Nobody had denied anything.
- A word-for-word quote was not recognised, because the model writes narrow no-break spaces and no-break hyphens.

Separately, the letter to the hospital, which uses no model, rounded amounts: ₹899.75 on the bill became ₹900 in the letter. The judge never compared that letter with the audit.

## Decision
1. **Every number in an AI draft must be in a source**, whatever stands around it. Before, only numbers next to a known word (Rs, days, Section) were checked. The numbering
   of a list is not a figure.
2. **An attachment, an unnamed study and an unnamed guideline count as invented**, like an amount without a source.
3. **The letter to the hospital is checked line by line.** `billnyay/letter_points.py` holds, for each line, the names and the only numbers it may state, taken from the audit
   and not from the text. A right figure on the wrong line blocks the letter, and the API answers 502 instead of handing it over. Amounts are printed with their paise.
4. **The closing and signature are written by code.** The model does not know the person's name. A blank anywhere else still blocks the letter.
5. **The medical step loses each sentence with a figure, a study or a guideline** before the letter is drafted.
6. **The model is asked for an appeal only when the documents say that an insurer decided something, and both the treatment and the insurer's reason were read.** A hospital bill alone
   gets the letter with questions for the hospital, or the standard letter when there is nothing to ask. A letter that names no treatment gets the standard letter, which asks for the reason:
   the model had argued for "the proposed therapeutic intervention" of a patient it knew nothing about.
7. **A fact that was not read is left out of the prompt**, and its internal wording ("Not specified in the supplied documents") blocks a letter that contains it.
8. **The model quotes the law in English in every language.** Put into Hindi or Marathi, the rule "must be specific and unambiguous" became "must not be clear and unspecified" in 4 of 5 letters. That wording now also
   blocks a letter, and so does a period in Hindi or Marathi words without a source.
9. **The judge recognises the sections of a Hindi or Marathi letter.** It knew only the English headings, so no such letter could pass and each cost three drafts.

## Consequences
- The model still gets no amounts beyond those in the insurer's reason and clause, so an AI letter does not list the deductions.
- A true sentence such as "surgical guidelines recommend repair" is refused too, because nobody could check which guideline is meant.
- The check finds details without a source. It does not judge the argument, and an invented statement without a number, name or attachment can still pass.
- Results and limits: `docs/evaluation/letter-figures.md`.

## Alternatives rejected
- **Asking a second model to judge the first.** It can invent as well, and costs requests: the free Groq tier allows 100 a day, and one letter takes 3 to 5.
- **Removing the sentence with the invented detail from the letter.** The rest may depend on it. The model is asked again, up to twice, and then the standard letter is used.
