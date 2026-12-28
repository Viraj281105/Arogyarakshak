import io

import pytest
from reportlab.pdfgen import canvas

from daavisetu.fill_validation import validate_filled_pdf
from daavisetu.form_filler import MalformedPdfError, fill_pdf_form


def _fillable_pdf(fields, font_size=12, max_len=None) -> bytes:
    """Minimal AcroForm fixture: {name: width_pt}. Not any real insurer's form."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    y = 700
    for name, width in fields.items():
        kwargs = dict(name=name, tooltip=name, x=100, y=y, width=width, height=20, fontSize=font_size,
                      borderStyle="inset", forceBorder=True)
        if max_len and name in max_len:
            kwargs["maxlen"] = max_len[name]
        c.acroForm.textfield(**kwargs)
        y -= 40
    c.save()
    return buffer.getvalue()


def _status(result, name):
    return next(c.status for c in result.checks if c.field_name == name)


def test_clean_fill_passes():
    tpl = _fillable_pdf({"patient_name": 250, "policy_number": 250})
    values = {"patient_name": "Sunita Deshmukh", "policy_number": "POL-STAR-774411"}
    result = validate_filled_pdf(fill_pdf_form(tpl, values), values)
    assert result.passed
    assert all(c.status == "ok" for c in result.checks)
    assert result.header_value() == "passed"


def test_field_missing_from_template_is_an_error():
    tpl = _fillable_pdf({"patient_name": 250})
    values = {"patient_name": "A B", "policy_number": "P-1"}
    result = validate_filled_pdf(fill_pdf_form(tpl, values), values)
    assert not result.passed
    assert _status(result, "policy_number") == "missing_field"
    assert result.header_value() == "failed; missing_field=policy_number"


def test_value_that_did_not_land_is_a_mismatch():
    tpl = _fillable_pdf({"patient_name": 250})
    filled = fill_pdf_form(tpl, {"patient_name": "Someone Else"})
    result = validate_filled_pdf(filled, {"patient_name": "Sunita Deshmukh"})
    assert not result.passed and _status(result, "patient_name") == "value_mismatch"


def test_maxlen_shorter_than_value_is_truncation():
    tpl = _fillable_pdf({"policy_number": 250}, max_len={"policy_number": 5})
    values = {"policy_number": "POL-STAR-774411"}
    result = validate_filled_pdf(fill_pdf_form(tpl, values), values)
    assert not result.passed and _status(result, "policy_number") == "truncated"


def test_long_value_in_narrow_box_is_an_overflow_warning():
    tpl = _fillable_pdf({"hospital_name": 60})
    values = {"hospital_name": "Deenanath Mangeshkar Hospital and Research Centre, Pune"}
    result = validate_filled_pdf(fill_pdf_form(tpl, values), values)
    assert result.passed  # warning, not error
    assert _status(result, "hospital_name") == "overflows_box"
    assert result.header_value().startswith("warnings; overflows_box=hospital_name")


def test_devanagari_value_is_flagged_as_unprintable():
    tpl = _fillable_pdf({"patient_name": 300})
    values = {"patient_name": "सुनीता देशमुख"}
    result = validate_filled_pdf(fill_pdf_form(tpl, values), values)
    assert result.passed and _status(result, "patient_name") == "unprintable_characters"


def test_header_never_contains_field_values():
    tpl = _fillable_pdf({"patient_name": 40})
    values = {"patient_name": "Sunita Deshmukh Very Long Name"}
    header = validate_filled_pdf(fill_pdf_form(tpl, values), values).header_value()
    assert "Sunita" not in header
    header.encode("latin-1")


def test_unparseable_file_raises_malformed():
    with pytest.raises(MalformedPdfError):
        validate_filled_pdf(b"not a pdf", {"patient_name": "x"})


def test_a_value_that_is_wrong_or_cut_off_on_paper_makes_the_file_unfit():
    for name, value, width, max_len in (("hospital_name", "Deenanath Mangeshkar Hospital and Research Centre", 60, None),
                                        ("patient_name", "सुनीता", 300, None), ("policy_number", "POL-STAR-774411", 250, {"policy_number": 5})):
        tpl = _fillable_pdf({name: width}, max_len=max_len)
        result = validate_filled_pdf(fill_pdf_form(tpl, {name: value}), {name: value})
        assert [c.field_name for c in result.unfit_fields] == [name]


def test_a_form_without_a_box_for_a_value_is_told_apart_from_a_form_with_none_of_them():
    tpl = _fillable_pdf({"patient_name": 250})
    one = {"patient_name": "A B", "policy_number": "P-1"}
    result = validate_filled_pdf(fill_pdf_form(tpl, one), one)
    assert result.unfit_fields == [] and not result.nothing_filled
    assert validate_filled_pdf(tpl, {"policy_number": "P-1"}).nothing_filled
