
import pytest
from pydantic import ValidationError

from backend.schemas import TicketInput, TriageSuggestion, FinalTriage


def test_valid_ticket_input():
    ticket = TicketInput(
        subject="Unable to access VPN",
        description="VPN connection fails whenever I try to log in."
    )

    assert ticket.subject == "Unable to access VPN"
    assert "VPN connection fails" in ticket.description


def test_valid_triage_suggestion():
    suggestion = TriageSuggestion(
        category="Network",
        priority="High",
        suggested_reply="Our team will investigate your VPN connection."
    )

    assert suggestion.category == "Network"
    assert suggestion.priority == "High"


def test_valid_final_triage():
    result = FinalTriage(
        category="Network",
        priority="High",
        final_reply="We are investigating your VPN connectivity issue.",
        accepted_ai_suggestion=True
    )

    assert result.category == "Network"
    assert result.priority == "High"
    assert result.accepted_ai_suggestion is True


def test_invalid_category_rejected():
    with pytest.raises(ValidationError):
        TriageSuggestion(
            category="Invalid",
            priority="High",
            suggested_reply="We will investigate this issue."
        )


def test_invalid_priority_rejected():
    with pytest.raises(ValidationError):
        TriageSuggestion(
            category="Network",
            priority="Invalid",
            suggested_reply="We will investigate this issue."
        )
