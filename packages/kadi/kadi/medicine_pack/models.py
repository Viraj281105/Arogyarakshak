"""
What was read from a medicine strip, box or bottle (ADR-078).

Each value is a ``LetterFact``: found with the words it came from, unclear with the readings to choose from, or not found. The name is
the ingredients, not the brand. If one ingredient cannot be read there is no name at all: half of a combination is another medicine.
"""

from typing import List

from pydantic import BaseModel, Field

from kadi.denial_letter.models import LetterFact


class PackReading(BaseModel):
    name: LetterFact = Field(default_factory=LetterFact.not_found)
    strength: LetterFact = Field(default_factory=LetterFact.not_found)
    contents: LetterFact = Field(default_factory=LetterFact.not_found, description="How much the printed price is for: '15 Tablets', '60 ml'.")
    price: LetterFact = Field(default_factory=LetterFact.not_found, description="The printed maximum retail price of the pack, in rupees.")
    form_words: List[str] = Field(default_factory=list, description="The words that say what kind of medicine it is, as printed.")
    unread: List[str] = Field(default_factory=list, description="Ingredient lines that could not be read.")
    several: bool = Field(False, description="More than one composition is printed. None is chosen.")
