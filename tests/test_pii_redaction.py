from banking_agent.guardrails.pii_redaction import redact


def test_redacts_email_and_pan():
    out = redact("mail a@b.com PAN ABCDE1234F")
    assert "a@b.com" not in out and "ABCDE1234F" not in out