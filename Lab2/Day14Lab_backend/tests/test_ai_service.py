
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from backend.ai_service import (
    generate_triage,
    prepare_prompt,
    parse_response,
    is_retryable_error,
)
from backend.schemas import TicketInput, TriageSuggestion


@pytest.fixture
def ticket():
    return TicketInput(
        subject="VPN connection failure",
        description=(
            "I cannot connect to the company VPN. "
            "My email is rahul@gmail.com and phone is 9876543210."
        ),
    )


@pytest.fixture
def mock_response():
    suggestion = TriageSuggestion(
        category="Network",
        priority="High",
        suggested_reply=(
            "Thank you for reporting this issue. "
            "Our team will investigate your VPN connection."
        ),
    )

    return SimpleNamespace(
        parsed=suggestion,
        text=suggestion.model_dump_json(),
        usage_metadata=SimpleNamespace(
            prompt_token_count=100,
            candidates_token_count=50,
            total_token_count=150,
        ),
    )


def test_prepare_prompt_masks_pii(ticket):
    prompt = prepare_prompt(ticket)

    assert "rahul@gmail.com" not in prompt
    assert "9876543210" not in prompt
    assert "[EMAIL_MASKED]" in prompt
    assert "[PHONE_MASKED]" in prompt


def test_generate_triage_success(ticket, mock_response):
    with patch(
        "backend.ai_service.generate_with_retry",
        return_value=mock_response,
    ) as mock_generate:

        suggestion, metrics = generate_triage(ticket)

    mock_generate.assert_called_once()

    assert suggestion.category.value == "Network"
    assert suggestion.priority.value == "High"
    assert "investigate" in suggestion.suggested_reply

    assert metrics["model"] == "gemini-3.5-flash"
    assert metrics["input_tokens"] == 100
    assert metrics["output_tokens"] == 50
    assert metrics["total_tokens"] == 150
    assert metrics["latency_seconds"] >= 0


def test_parse_response_from_json(mock_response):
    mock_response.parsed = None

    suggestion = parse_response(mock_response)

    assert isinstance(suggestion, TriageSuggestion)
    assert suggestion.category.value == "Network"


def test_parse_response_rejects_invalid_json():
    response = SimpleNamespace(
        parsed=None,
        text='{"category": "Invalid", "priority": "High"}',
    )

    with pytest.raises(Exception):
        parse_response(response)


def test_retryable_timeout_error():
    assert is_retryable_error(TimeoutError())


def test_non_retryable_value_error():
    assert not is_retryable_error(ValueError("Invalid input"))

def test_generate_triage_returns_expected_structure(ticket, mock_response):
    with patch(
        "backend.ai_service.generate_with_retry",
        return_value=mock_response,
    ):
        result = generate_triage(ticket)

    assert isinstance(result, tuple)
    assert len(result) == 2

    suggestion, metrics = result

    assert isinstance(suggestion, TriageSuggestion)
    assert set(metrics.keys()) == {
        "model",
        "latency_seconds",
        "input_tokens",
        "output_tokens",
        "total_tokens",
    }


def test_generate_triage_handles_missing_usage_metadata(ticket, mock_response):
    mock_response.usage_metadata = None

    with patch(
        "backend.ai_service.generate_with_retry",
        return_value=mock_response,
    ):
        suggestion, metrics = generate_triage(ticket)

    assert isinstance(suggestion, TriageSuggestion)
    assert metrics["input_tokens"] is None
    assert metrics["output_tokens"] is None
    assert metrics["total_tokens"] is None


def test_retryable_api_error_status_codes():
    from google.genai import errors

    assert is_retryable_error(errors.APIError(429, {"message": "Rate limit"}))
    assert is_retryable_error(errors.APIError(500, {"message": "Server error"}))
    assert not is_retryable_error(errors.APIError(400, {"message": "Bad request"}))


def test_non_retryable_errors():
    from google.genai import errors

    assert not is_retryable_error(errors.APIError(400, {"message": "Bad request"}))
    assert not is_retryable_error(ValueError("Invalid input"))



def test_generate_with_retry_retries_timeout():
    from unittest.mock import Mock
    from backend.ai_service import generate_with_retry

    mock_client = Mock()
    mock_client.models.generate_content.side_effect = [
        TimeoutError("Temporary timeout"),
        TimeoutError("Second timeout"),
    ]

    with patch(
        "backend.ai_service.create_client",
        return_value=mock_client,
    ) as mock_create_client:

        with pytest.raises(TimeoutError):
            generate_with_retry("Test prompt")

    # Two attempts: initial request + one retry
    assert mock_client.models.generate_content.call_count == 2
    assert mock_create_client.call_count == 2

def test_generate_with_retry_preserves_gemini_configuration():
    from unittest.mock import Mock
    from backend.ai_service import generate_with_retry, MODEL

    mock_client = Mock()
    mock_client.models.generate_content.return_value = "mock response"

    with patch(
        "backend.ai_service.create_client",
        return_value=mock_client,
    ):
        result = generate_with_retry("Test prompt")

    assert result == "mock response"

    call_kwargs = mock_client.models.generate_content.call_args.kwargs

    assert call_kwargs["model"] == MODEL
    assert call_kwargs["contents"] == "Test prompt"

    config = call_kwargs["config"]
    assert config.response_mime_type == "application/json"
    assert config.response_schema is TriageSuggestion
    assert config.temperature == 0.2
