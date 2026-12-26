"""The PIN code in a hospital's address is not a price."""

import pytest

from kadi.line_items import parse_line_items


@pytest.mark.parametrize("line", [
    "City Hospital, Pune 411001", "City Hospital, Pune - 411001", "Pune 411001", "Pune-411 001", "MUMBAI 400001", "Mumbai 400 001",
    "New Delhi 110016", "Sunrise Hospital, Nashik 422001", "Lakeview Clinic, Bengaluru 560034", "Thane (W) 400601", "Hyderabad, Telangana 500034",
    "Pune, Maharashtra 411001", "Kolhapur Maharashtra 416001", "Sunrise Hospital 411001", "Pin Code 411001", "Pincode: 411001", "Pin - 411001", "Shivaji Path, Pin 411001",
    "Dist. Satara 415001", "Maharashtra, India 411001", "Pune, India - 411001",
])
def test_an_address_line_is_not_a_charge(line):
    assert parse_line_items(line) == []


@pytest.mark.parametrize("line, charged", [
    ("Hospital Charges 150000", 150000), ("Total Knee Replacement 250000", 250000), ("Pune 1,50,000", 150000), ("Air Ambulance Pune Rs. 150000", 150000),
    ("Surgery Package 411001", 411001), ("Hospitalisation 411001", 411001), ("Delhi Belly Treatment 110001", 110001), ("Ambulance Mumbai 4500", 4500),
    ("ICU charges 400001", 400001),
    ("Ambulance to Mumbai 150500", 150500), ("Air Ambulance Nagpur 440500", 440500), ("Doctor visit from Mumbai 100500", 100500),
    ("Schanz Pin 450 900", 900), ("Steinmann Pin 125500", 125500), ("K Wire Pin - 450 900", 900), ("Diet from hospital 150 300", 300),
    ("Oxygen Pune 200 400", 400),
    ("City Hospital 250000", 250000), ("Room at City Hospital 125500", 125500), ("Tests at Sunrise Hospital 125500", 125500),
])
def test_a_price_of_six_digits_is_still_a_charge(line, charged):
    assert [i["charged"] for i in parse_line_items(line)] == [charged]
