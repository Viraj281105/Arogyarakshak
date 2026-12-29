"""The official place to check the AB PM-JAY list. Kept out of `thresholds`, whose records support rules: this one only
supports an address."""

from schemesetu.thresholds import ORDERS_READ_ON, Citation

OFFICIAL_LIST_CHECK = Citation(
    url="https://beneficiary.nha.gov.in",
    document="PM-JAY beneficiary identification portal",
    publisher="National Health Authority, Government of India",
    date=None,
    retrieved_on=ORDERS_READ_ON,
    supports=(
        "The address of the official PM-JAY beneficiary identification portal. The page names the National Health Authority as "
        "its manager and nha.gov.in links to it; nobody signed in. No rule rests on it."
    ),
)
