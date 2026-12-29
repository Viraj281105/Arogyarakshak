"""
Which Insurance Ombudsman's office belongs to a state or union territory (plan item I6, ADR-076).

The Council for Insurance Ombudsmen fixes the places and areas (rule 11 of the Insurance Ombudsman Rules, 2017). Every row was
copied from its page OFFICIAL_PAGE on READ_ON, as the page showed it that day. The page's source also holds an older, hidden list
with other addresses (Bhopal, Kochi, Chandigarh): do not copy that one. Areas keep the page's own words and spelling. The names of
the ombudsmen are left out: they change, and a complaint does not need them.

A row covers a whole state (``part_of_state`` None) or the part the list names. When a state has several rows, or only a part of it
is covered, the answer is "split": the person looks for the district and nothing is chosen. The page is undated and offices move,
so the screen always links to it.
"""

from datetime import date
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple, get_args
from urllib.parse import urlparse

from bimanyay.dispute_models import OfficeAnswer, OfficeStatus, OmbudsmanOffice, State
from bimanyay.dispute_wording import OFFICE, say

OFFICIAL_PAGE = "https://www.cioins.co.in/ombudsman"
READ_ON = "2026-12-29"
_MUMBAI_WARDS = "https://www.cioins.co.in/notification/Mumbai%20jurisdiction-%20Annexure%20B.pdf"
_THANE_WARDS = "https://www.cioins.co.in/notification/Thane%20jurisdiction%20-Annexure%20A.pdf"
_OFFICIAL_SITES = ("cioins.co.in", "irdai.gov.in")
STATES: Tuple[str, ...] = get_args(State)


class OfficeRow(NamedTuple):
    state: str
    office: OmbudsmanOffice


class _Centre(NamedTuple):
    address: str
    phone: str
    email: str
    covers: Dict[str, Optional[str]]  # state -> the part the list names, or None for all of it
    area_list_url: Optional[str] = None


_CENTRES: Dict[str, _Centre] = {
    "Ahmedabad": _Centre(
        "Jeevan Prakash Building, 6th Floor, Tilak Marg, Relief Road, Ahmedabad 380 001", "079-25501201 / 02", "oio.ahmedabad@cioins.co.in",
        {"Gujarat": None, "Dadra and Nagar Haveli and Daman and Diu": None},
    ),
    "Bengaluru": _Centre(
        "Jeevan Soudha Building, PID No. 57-27-N-19, Ground Floor, 19/19, 24th Main Road, JP Nagar, 1st Phase, Bengaluru 560 078",
        "080-26652048 / 26652049", "oio.bengaluru@cioins.co.in", {"Karnataka": None},
    ),
    "Bhopal": _Centre(
        "1st Floor, Jeevan Shikha, 60-B, Hoshangabad Road, Opp. Gayatri Mandir, Arera Hills, Bhopal 462 011",
        "0755-2769201 / 2769202 / 2769203", "oio.bhopal@cioins.co.in", {"Madhya Pradesh": None, "Chhattisgarh": None},
    ),
    "Bhubaneswar": _Centre(
        "62, Forest Park, Bhubaneswar 751 009", "0674-2596461 / 2596455 / 2596429 / 2596003", "oio.bhubaneswar@cioins.co.in", {"Odisha": None},
    ),
    "Chandigarh": _Centre(
        "Jeevan Deep Building, SCO 20-27, Ground Floor, Sector 17 A, Chandigarh 160 017", "0172-2706468", "oio.chandigarh@cioins.co.in",
        {
            "Punjab": None, "Haryana": "Haryana (excluding Gurugram, Faridabad, Sonepat and Bahadurgarh)", "Himachal Pradesh": None,
            "Jammu and Kashmir": None, "Ladakh": None, "Chandigarh": None,
        },
    ),
    "Chennai": _Centre(
        "Fatima Akhtar Court, 4th Floor, 453, Anna Salai, Teynampet, Chennai 600 018", "044-24333668 / 24333678", "oio.chennai@cioins.co.in",
        {"Tamil Nadu": None, "Puducherry": "Puducherry Town and Karaikal"},
    ),
    "Delhi": _Centre(
        "2/2 A, Universal Insurance Building, Asaf Ali Road, New Delhi 110 002", "011-46013992 / 23213504 / 23232481", "oio.delhi@cioins.co.in",
        {"Delhi": None, "Haryana": "Gurugram, Faridabad, Sonepat & Bahadurgarh"},
    ),
    "Guwahati": _Centre(
        "Jeevan Nivesh, 5th Floor, Near Pan Bazar, S.S. Road, Guwahati 781 001", "0361-2632204 / 2602205 / 2631307", "oio.guwahati@cioins.co.in",
        {"Assam": None, "Meghalaya": None, "Manipur": None, "Mizoram": None, "Arunachal Pradesh": None, "Nagaland": None, "Tripura": None},
    ),
    "Hyderabad": _Centre(
        "6-2-46, 1st Floor, Moin Court, Lane Opp. Hyundai Showroom, A. C. Guards, Lakdi-Ka-Pool, Hyderabad 500 004",
        "040-23312122 / 23376991 / 23376599 / 23328709 / 23325325", "oio.hyderabad@cioins.co.in",
        {"Andhra Pradesh": None, "Telangana": None, "Puducherry": "Yanam and part of Union Territory of Puducherry"},
    ),
    "Jaipur": _Centre(
        "Jeevan Nidhi - II Bldg., Gr. Floor, Bhawani Singh Marg, Jaipur 302 005", "0141-2740363", "oio.jaipur@cioins.co.in", {"Rajasthan": None},
    ),
    "Kochi": _Centre(
        "10th Floor, Jeevan Prakash, LIC Building, Opp. Maharaja's College Ground, M.G. Road, Kochi 682 011", "0484-2358759",
        "oio.ernakulam@cioins.co.in", {"Kerala": None, "Lakshadweep": None, "Puducherry": "Mahe"},
    ),
    "Kolkata": _Centre(
        "Hindustan Bldg. Annexe, 7th Floor, 4, C.R. Avenue, Kolkata 700 072", "033-22124339 / 22124341", "oio.kolkata@cioins.co.in",
        {"West Bengal": None, "Sikkim": None, "Andaman and Nicobar Islands": None},
    ),
    "Lucknow": _Centre(
        "6th Floor, Jeevan Bhawan, Phase-II, Nawal Kishore Road, Hazratganj, Lucknow 226 001", "0522-4002082 / 3500613", "oio.lucknow@cioins.co.in",
        {
            "Uttar Pradesh": "Lalitpur, Jhansi, Mahoba, Hamirpur, Banda, Chitrakoot, Allahabad, Mirzapur, Sonbhabdra, Fatehpur, Pratapgarh, Jaunpur, "
            "Varanasi, Gazipur, Jalaun, Kanpur, Lucknow, Unnao, Sitapur, Lakhimpur, Bahraich, Barabanki, Raebareli, Sravasti, Gonda, Faizabad, "
            "Amethi, Kaushambi, Balrampur, Basti, Ambedkarnagar, Sultanpur, Maharajgang, Santkabirnagar, Azamgarh, Kushinagar, Gorkhpur, Deoria, "
            "Mau, Ghazipur, Chandauli, Ballia, Sidharathnagar",
        },
    ),
    "Mumbai": _Centre(
        "3rd Floor, Jeevan Seva Annexe, S. V. Road, Santacruz (W), Mumbai 400 054", "022-69038800 / 27 / 29 / 31 / 32 / 33", "oio.mumbai@cioins.co.in",
        {
            "Maharashtra": "Wards under Mumbai Metropolitan Region excluding wards in Mumbai, i.e. M/E, M/W, N, S and T covered under Office of "
            "Insurance Ombudsman Thane, and excluding areas of Navi Mumbai",
        },
        _MUMBAI_WARDS,
    ),
    "Noida": _Centre(
        "Bhagwan Sahai Palace, 4th Floor, Main Road, Naya Bans, Sector 15, Distt. Gautam Buddh Nagar, U.P. 201 301", "0120-4027589",
        "oio.noida@cioins.co.in",
        {
            "Uttarakhand": None,
            "Uttar Pradesh": "Agra, Aligarh, Bagpat, Bareilly, Bijnor, Budaun, Bulandshehar, Etah, Kannauj, Mainpuri, Mathura, Meerut, Moradabad, "
            "Muzaffarnagar, Oraiyya, Pilibhit, Etawah, Farrukhabad, Firozbad, Gautam Buddh nagar, Ghaziabad, Hardoi, Shahjahanpur, Hapur, Shamli, "
            "Rampur, Kashganj, Sambhal, Amroha, Hathras, Kanshiramnagar, Saharanpur",
        },
    ),
    "Patna": _Centre(
        "2nd Floor, Lalit Bhawan, Bailey Road, Patna 800 001", "0612-2547068", "oio.patna@cioins.co.in", {"Bihar": None, "Jharkhand": None},
    ),
    "Pune": _Centre(
        "Jeevan Darshan Bldg., 3rd Floor, C.T.S. Nos. 195 to 198, N.C. Kelkar Road, Narayan Peth, Pune 411 030", "020-24471175", "oio.pune@cioins.co.in",
        {
            "Goa": None,
            "Maharashtra": "Maharashtra excluding areas of Navi Mumbai, Thane district, Palghar District, Raigad district & Mumbai Metropolitan Region",
        },
    ),
    "Thane": _Centre(
        "Jeevan Chintamani Building, 2nd Floor, Near New RTO Office, Louis Wadi, Vasantrao Naik Mahamarg, Thane (West) 400 604", "022-20812868 / 69",
        "oio.thane@cioins.co.in",
        {"Maharashtra": "Area of Navi Mumbai, Thane District, Raigad District, Palghar District and wards of Mumbai, M/East, M/West, N, S and T"},
        _THANE_WARDS,
    ),
}

OFFICES: Tuple[OfficeRow, ...] = tuple(
    OfficeRow(state, OmbudsmanOffice(
        centre=centre, part_of_state=part, address=c.address, phone=c.phone, email=c.email, area_list_url=c.area_list_url,
        source_url=OFFICIAL_PAGE, read_on=READ_ON,
    ))
    for centre, c in _CENTRES.items() for state, part in c.covers.items()
)


def row_problems(rows: Sequence[OfficeRow]) -> List[str]:
    """What is wrong with the table. A test keeps it empty of problems, so a row without its official source cannot be shipped."""
    problems = []
    for state, office in rows:
        site = (urlparse(office.source_url).hostname or "").removeprefix("www.")
        if state not in STATES:
            problems.append(f"{office.centre}: {state} is not a state or union territory")
        if not office.source_url.startswith("https://") or not any(site == s or site.endswith("." + s) for s in _OFFICIAL_SITES):
            problems.append(f"{office.centre}, {state}: the source is not an official page")
        try:
            date.fromisoformat(office.read_on)
        except ValueError:
            problems.append(f"{office.centre}, {state}: no day on which the source was read")
    whole = [state for state, office in rows if office.part_of_state is None]
    parts = {state for state, office in rows if office.part_of_state is not None}
    problems += [f"{state}: more than one office for the whole state" for state in sorted({s for s in whole if whole.count(s) > 1})]
    problems += [f"{state}: one office for the whole state and another for a part" for state in sorted(parts & set(whole))]
    return problems


def office_for(state: Optional[str], language: str = "en", rows: Optional[Sequence[OfficeRow]] = None) -> OfficeAnswer:
    found = [office for name, office in (OFFICES if rows is None else rows) if name == state]
    status: OfficeStatus
    if state is None:
        status = "STATE_NOT_GIVEN"
    elif not found:
        status = "NOT_ON_LIST"
    elif len(found) == 1 and found[0].part_of_state is None:
        status = "ONE_OFFICE"
    else:
        status = "SPLIT"
    text = say(OFFICE, status, language)
    if state is not None:
        text = " ".join([text, say(OFFICE, "either_office", language), say(OFFICE, "how_to_send", language)])
    return OfficeAnswer(status=status, text=text, offices=found, official_page=OFFICIAL_PAGE, read_on=READ_ON)
