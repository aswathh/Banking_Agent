from langfuse import Langfuse

from banking_agent.config import settings
from banking_agent.guardrails.pii_redaction import redact


def _mask(*, data, **kwargs):
    if isinstance(data, str):
        return redact(data)
    if isinstance(data, dict):
        return {k: _mask(data=v) for k, v in data.items()}
    if isinstance(data, (list, tuple)):
        return [_mask(data=v) for v in data]
    return data


langfuse = Langfuse(
    public_key=settings.langfuse_public_key,
    secret_key=settings.langfuse_secret_key.get_secret_value(),
    base_url=settings.langfuse_base_url,
    mask=_mask,
)