"""Reading the words of a medicine strip, box or bottle (plan item M4, ADR-078). Shared Kadi layer: import from here."""

from kadi.medicine_pack.models import PackReading
from kadi.medicine_pack.reader import read_pack

__all__ = ["PackReading", "read_pack"]
