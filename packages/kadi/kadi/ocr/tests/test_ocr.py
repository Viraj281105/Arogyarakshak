from kadi.ocr.ocr_parser import parse_document


class _MockDocBase:
    """Minimal stand-in for fitz.Document: iterable, indexable, a context manager."""

    pages: list = []

    def __iter__(self):
        return iter(self.pages)

    def __getitem__(self, index):
        return self.pages[index]

    @property
    def page_count(self):
        return len(self.pages)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class _MockPageBase:
    """A typed page without pictures."""

    def get_xobjects(self):
        return []

    def get_images(self, full=False):
        return []

    def get_image_info(self):
        return []


def test_parse_document_unreadable_pdf_reports_failure():
    """An unreadable PDF must be reported as a failure, not silently substituted.

    The parser previously returned a fixed placeholder sentence as though it were the
    document body, so the pipeline reported success on a document it never read.
    """
    mock_pdf_bytes = b"%PDF-1.4 ... mock pdf content ..."
    result = parse_document(file_bytes=mock_pdf_bytes, filename="test_bill.pdf")

    assert result["filename"] == "test_bill.pdf"
    assert result["extraction_ok"] is False
    assert result["extraction_error"]
    assert result["full_text_content"] == ""
    assert result["line_items"] == []
    # The old placeholder must never reappear.
    assert "Hospital Bill / Clinical Document text extraction" not in result["full_text_content"]


def test_parse_document_flags_success_on_readable_text():
    body = "Consultation: 900\nICU: 18500\n".encode("utf-8")
    result = parse_document(file_bytes=body, filename="bill.txt")
    assert result["extraction_ok"] is True
    assert result["extraction_error"] is None
    assert {i["item"] for i in result["line_items"]} == {"Consultation", "ICU"}


def test_parse_document_empty_text_is_a_failure():
    result = parse_document(file_bytes="   \n  \n".encode("utf-8"), filename="bill.txt")
    assert result["extraction_ok"] is False
    assert "no readable text" in result["extraction_error"].lower()


def test_parse_document_line_items_regex(monkeypatch):
    mock_text = (
        "Consultation Fee : 1500.00\n"
        "Pharmacy Charges 2450\n"
        "Total Bill: 3950.00\n"
    )

    class MockPage(_MockPageBase):
        def get_text(self, option=None):
            return mock_text

    class MockDoc(_MockDocBase):
        pages = [MockPage()]

    import fitz
    monkeypatch.setattr(fitz, "open", lambda *args, **kwargs: MockDoc())

    result = parse_document(file_bytes=b"dummy", filename="test.pdf")
    assert result["filename"] == "test.pdf"
    assert len(result["line_items"]) == 2

    # Exact item names and parsed float amounts
    items_by_name = {item["item"]: item["charged"] for item in result["line_items"]}
    assert "Consultation Fee" in items_by_name
    assert items_by_name["Consultation Fee"] == 1500.0
    assert "Pharmacy Charges" in items_by_name
    assert items_by_name["Pharmacy Charges"] == 2450.0

    # Stopwords like 'total' should be excluded from line items
    assert not any("Total" in item["item"] for item in result["line_items"])


def test_parse_document_rupee_formatting_and_exclusions(monkeypatch):
    mock_text = (
        "Surgeon Fees: ₹12500.50\n"
        "Oxygen Cylinder ₹750\n"
        "Subtotal: ₹13250.50\n"
        "Tax: ₹250\n"
    )

    class MockPage(_MockPageBase):
        def get_text(self, option=None):
            return mock_text

    class MockDoc(_MockDocBase):
        pages = [MockPage()]

    import fitz
    monkeypatch.setattr(fitz, "open", lambda *args, **kwargs: MockDoc())

    result = parse_document(file_bytes=b"dummy", filename="hospital_invoice.pdf")
    items_by_name = {item["item"]: item["charged"] for item in result["line_items"]}

    assert "Surgeon Fees" in items_by_name
    assert items_by_name["Surgeon Fees"] == 12500.50
    assert "Oxygen Cylinder" in items_by_name
    assert items_by_name["Oxygen Cylinder"] == 750.0

    # Exclusions for Subtotal and Tax
    assert "Subtotal" not in items_by_name
    assert "Tax" not in items_by_name


def test_parse_document_noise_filtering(monkeypatch):
    mock_text = (
        "AB: 100\n"  # Too short (<= 3 chars)
        "Dr: 500\n"  # Too short
        "ICU Day Tariff: 8500\n"  # Valid item
    )

    class MockPage(_MockPageBase):
        def get_text(self, option=None):
            return mock_text

    class MockDoc(_MockDocBase):
        pages = [MockPage()]

    import fitz
    monkeypatch.setattr(fitz, "open", lambda *args, **kwargs: MockDoc())

    result = parse_document(file_bytes=b"dummy", filename="test_noise.pdf")
    assert len(result["line_items"]) == 1
    assert result["line_items"][0]["item"] == "ICU Day Tariff"
    assert result["line_items"][0]["charged"] == 8500.0


def test_parse_document_multipage_pdf(monkeypatch):
    class MockPage1(_MockPageBase):
        def get_text(self, option=None):
            return "Room Rent Deluxe: 6500.00\n"

    class MockPage2(_MockPageBase):
        def get_text(self, option=None):
            return "Nursing Charges: 1200.00\n"

    class MockDoc(_MockDocBase):
        pages = [MockPage1(), MockPage2()]

    import fitz
    monkeypatch.setattr(fitz, "open", lambda *args, **kwargs: MockDoc())

    result = parse_document(file_bytes=b"dummy", filename="multipage.pdf")
    assert len(result["line_items"]) == 2
    items_by_name = {item["item"]: item["charged"] for item in result["line_items"]}
    assert items_by_name["Room Rent Deluxe"] == 6500.0
    assert items_by_name["Nursing Charges"] == 1200.0
    assert "Room Rent Deluxe" in result["full_text_content"]
    assert "Nursing Charges" in result["full_text_content"]


def test_parse_document_image_fallback():
    mock_img_bytes = b"\xff\xd8\xff\xe0\x00\x10JFIF"
    result = parse_document(file_bytes=mock_img_bytes, filename="prescription.jpg")
    assert result["filename"] == "prescription.jpg"
    assert "full_text_content" in result
    assert isinstance(result["line_items"], list)


