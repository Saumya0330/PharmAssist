from unittest.mock import Mock

from app.agents.news_agent.tools.relevance_matcher import extract_keywords_from_intel


def test_extracts_keywords_with_gemini_client():
    client = Mock()
    client.call.return_value = "Semaglutide, Pfizer, recall"

    assert extract_keywords_from_intel("Pfizer recalls semaglutide", client) == [
        "semaglutide", "pfizer", "recall"
    ]
    client.call.assert_called_once()


def test_extracts_keywords_when_provider_is_unavailable():
    client = Mock()
    client.call.side_effect = RuntimeError("Provider unavailable")

    keywords = extract_keywords_from_intel("Semaglutide recall warning", client)

    assert {"semaglutide", "recall", "warning"}.issubset(keywords)


def test_empty_intel_does_not_call_provider():
    client = Mock()

    assert extract_keywords_from_intel("   ", client) == []
    client.call.assert_not_called()
