"""The official place to check the AB PM-JAY list. Kept out of `thresholds`, whose records support rules: this one only
supports an address. It is recorded in the project's report (reference 11); the page itself was not opened for ADR-068."""

from schemesetu.thresholds import Citation

OFFICIAL_LIST_CHECK = Citation(
    url="https://beneficiary.nha.gov.in",
    document="PM-JAY beneficiary identification portal",
    publisher="National Health Authority, Government of India",
    date=None,
    retrieved_on="not opened; address as cited in the project report",
    supports="The address of the official PM-JAY beneficiary identification portal. No rule rests on it.",
)
