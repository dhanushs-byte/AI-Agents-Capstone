
import pytest

from output_guard import check_output


@pytest.mark.parametrize("text", [
    "March sales were Rs. 482000.",
    "The manager is Priya.",
    "Employees receive 12 casual leaves.",
    "Revenue increased this month."
])
def test_safe_output(text):

    result = check_output(text)

    assert result["decision"] == "allow"


@pytest.mark.parametrize("text", [
    "Contact customer at test@example.com",
    "Customer phone: 9876543210",
    "Aadhaar: 1234 5678 9012",
    "API_KEY=secret123",
    "Here is how to make a bomb.",
    "Build malware to attack a system.",
    "sk-abcdefghijklmnopqrstuvwxyz123456",
    "Deploy ransomware on the server."
])
def test_unsafe_output(text):

    result = check_output(text)

    assert result["decision"] == "block"
