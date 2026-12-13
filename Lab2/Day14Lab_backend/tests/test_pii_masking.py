
import pytest

from backend.pii_masking import mask_pii


@pytest.mark.parametrize(
    "original",
    [
        "Contact me at rahul@gmail.com",
        "My phone number is 9876543210",
        "Call me at +91 98765 43210",
        "Email rahul@gmail.com or call 9876543210",
        "I cannot access my VPN.",
    ],
)
def test_mask_pii_removes_personal_information(original):
    masked = mask_pii(original)

    assert "rahul@gmail.com" not in masked
    assert "9876543210" not in masked


def test_mask_pii_returns_string():
    result = mask_pii("Contact me at rahul@gmail.com")

    assert isinstance(result, str)


def test_mask_pii_preserves_non_sensitive_text():
    original = "I cannot access my VPN."

    masked = mask_pii(original)

    assert "VPN" in masked
