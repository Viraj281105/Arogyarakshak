"""BillNyay's agents send prompts built from document text: identifiers are masked first."""

from app.services import billnyay_llm


def test_billnyay_prompt_is_masked(monkeypatch):
    seen = {}

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        def complete(self, request):
            seen["prompt"] = request.prompt

            class Response:
                text = "{}"

            return Response()

    monkeypatch.setattr(billnyay_llm, "ResilientLlmClient", FakeClient)
    billnyay_llm.GroqClient(api_key="test", model="m").generate(
        "Patient Name: Asha Rao\nPolicy No: 774411\nDenial code: DEN-402", system="You are the auditor agent."
    )
    assert "Asha Rao" not in seen["prompt"]
    assert "774411" not in seen["prompt"]
    assert "DEN-402" in seen["prompt"]
