"""One call that reads the text of a medicine strip, box or bottle (ADR-078). Rules only: no model, no network, nothing kept."""

import re
from typing import List

from kadi.denial_letter.fields import normalise_digits
from kadi.denial_letter.models import MAX_QUOTE_CHARS, LetterFact, fact_from
from kadi.medicine_pack.composition import Composition, Title, only_the_medicine, read_compositions, read_titles, same_strength
from kadi.medicine_pack.models import PackReading
from kadi.medicine_pack.price import read_contents, read_price
from kadi.medicine_pack.words import OTHER_FORM, with_strokes

# A strip repeats its print. More text than this is another kind of paper.
MAX_CHARS = 20_000
MAX_UNREAD = 10


def _key(composition: Composition) -> tuple:
    return tuple((name.casefold(), re.sub(r"\s", "", strength).casefold()) for name, strength in zip(composition.names, composition.strengths))


def _unique(words: List[str]) -> List[str]:
    return list({w.casefold(): w for w in reversed(words)}.values())[::-1]


def _from_compositions(found: List[Composition], titles: List[Title]) -> PackReading:
    unread = _unique([line for one in found for line in one.unread])[:MAX_UNREAD]
    read = {_key(one): one for one in reversed(found) if one.names}
    if len(read) > 1:
        return PackReading(several=True, unread=unread)
    if unread or not read:
        return PackReading(unread=unread)
    one = next(iter(read.values()))
    if one.bare and titles and not any(t.name.split()[0].casefold() in " ".join(one.names).casefold() for t in titles):
        return PackReading(unread=[one.quote[:MAX_QUOTE_CHARS]])  # "Contains: Lactose 50 mg" under "Paracetamol Tablets IP"
    if more := [t.quote for t in titles if len(t.name.split(" + ")) > len(one.names)]:
        return PackReading(unread=_unique(more)[:MAX_UNREAD])  # the title names an ingredient that the photo does not show
    quote = one.quote[:MAX_QUOTE_CHARS]
    strength = LetterFact.found(" + ".join(one.strengths), quote)
    if len(one.names) == 1:
        others = [t.strength for t in titles if t.strength and t.name.split()[0].casefold() == one.names[0].split()[0].casefold()]
        other = next((s for s in others if not same_strength(one.strengths[0], s)), None)
        if other:
            strength = LetterFact.unclear([one.strengths[0], other])
    return PackReading(name=LetterFact.found(" + ".join(one.names), quote), strength=strength)


def _from_titles(titles: List[Title]) -> PackReading:
    names = {t.name.casefold(): (t.name, t.quote) for t in reversed(titles)}
    if len(names) > 1:
        return PackReading(several=True)
    strengths: List[tuple] = []
    for title in titles:
        if title.strength and not any(same_strength(title.strength, s) for s, _ in strengths):
            strengths.append((title.strength, title.quote))
    return PackReading(name=fact_from(list(names.values())), strength=fact_from(strengths))


def read_pack(printed: str) -> PackReading:
    if len(printed) > MAX_CHARS:
        return PackReading()  # cut there, the list of ingredients could lose one
    original = printed
    text = only_the_medicine(with_strokes(normalise_digits(original)))
    titles, compositions = read_titles(text, original), read_compositions(text, original)
    reading = _from_compositions(compositions, titles) if compositions else _from_titles(titles)
    contents = read_contents(text, original)
    forms = [t.form for t in titles] + [c.form for c in compositions if c.form]
    if not forms:
        forms = [m.group() for m in OTHER_FORM.finditer(original)] or ([contents.value] if contents.value else [])
    return reading.model_copy(update={"price": read_price(text, original), "contents": contents, "form_words": _unique(forms)[:MAX_UNREAD]})
