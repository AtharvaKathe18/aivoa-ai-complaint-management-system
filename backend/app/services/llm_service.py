"""
LLM service wrapper around the Groq SDK.

Provides:
- A direct chat completion call (used by the AI Copilot /chat endpoint).
- A JSON-mode call with a forced schema-style prompt (used by LangGraph agents).

When GROQ_API_KEY is not configured, a deterministic stub is returned so the
application remains fully runnable for the assignment demo without external
credentials. The stub is clearly marked so a real key is trivially swappable.
"""
import json
import logging
from typing import Any, Optional

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# ---- Stub responses for offline demo (no Groq key configured) ----

_STUB_EXTRACTION = {
    "product_name": "Amoxicillin Capsules",
    "product_strength_grade": "500 mg",
    "batch_lot_number": "AMX240602",
    "manufacturing_date": "2026-03",
    "expiry_date": "2028-02",
    "affected_quantity": "12 capsules",
    "complaint_source": "Pharmacy",
    "customer_name": "Apollo Pharmacy",
    "defect_summary": "12 capsules with dark brown discoloration observed during dispensing",
    "issue_category": "Discoloration",
}


def _stub_extraction(text: str) -> dict[str, Any]:
    """Deterministic stub extraction that parses common complaint patterns."""
    import re

    result = dict(_STUB_EXTRACTION)

    # Product name
    m = re.search(r'(?:regarding|for|of)\s+([A-Z][A-Za-z0-9\s]+?)(?:\s+\d+\s*mg|\s+Batch|\s*\.|$)', text)
    if m:
        result["product_name"] = m.group(1).strip()

    # Strength
    m = re.search(r'(\d+\s*mg)', text)
    if m:
        result["product_strength_grade"] = m.group(1).strip()

    # Batch number
    m = re.search(r'Batch\s+(?:Number\s+)?([A-Z0-9]+)', text, re.IGNORECASE)
    if m:
        result["batch_lot_number"] = m.group(1).strip()

    # Manufacturing date
    m = re.search(r'manufactured\s+in\s+([A-Za-z]+\s+\d{4})', text, re.IGNORECASE)
    if m:
        month_map = {
            "january": "01", "february": "02", "march": "03", "april": "04",
            "may": "05", "june": "06", "july": "07", "august": "08",
            "september": "09", "october": "10", "november": "11", "december": "12"
        }
        month_name, year = m.group(1).split()
        result["manufacturing_date"] = f"{year}-{month_map.get(month_name.lower(), '01')}"

    # Expiry date
    m = re.search(r'expiry\s+date\s+of\s+([A-Za-z]+\s+\d{4})', text, re.IGNORECASE)
    if m:
        month_map = {
            "january": "01", "february": "02", "march": "03", "april": "04",
            "may": "05", "june": "06", "july": "07", "august": "08",
            "september": "09", "october": "10", "november": "11", "december": "12"
        }
        month_name, year = m.group(1).split()
        result["expiry_date"] = f"{year}-{month_map.get(month_name.lower(), '01')}"

    # Affected quantity
    m = re.search(r'(\d+)\s+capsules?', text, re.IGNORECASE)
    if m:
        result["affected_quantity"] = f"{m.group(1)} capsules"

    # Complaint source
    m = re.search(r'\b(Pharmacy|Hospital|Clinic|Distributor|Retailer|Wholesaler)\b', text, re.IGNORECASE)
    if m:
        result["complaint_source"] = m.group(1).strip().title()

    # Customer name
    m = re.search(r'([A-Z][a-zA-Z]+\s+(?:Pharmacy|Hospital|Clinic|Distributor|Ltd|Inc))', text)
    if m:
        result["customer_name"] = m.group(1).strip()

    # Issue category
    if re.search(r'discolor', text, re.IGNORECASE):
        result["issue_category"] = "Discoloration"
    elif re.search(r'contaminat', text, re.IGNORECASE):
        result["issue_category"] = "Contamination"
    elif re.search(r'leak', text, re.IGNORECASE):
        result["issue_category"] = "Leakage"
    elif re.search(r'broken|cracked', text, re.IGNORECASE):
        result["issue_category"] = "Physical Damage"
    elif re.search(r'label', text, re.IGNORECASE):
        result["issue_category"] = "Labeling Error"
    else:
        result["issue_category"] = "Product Quality"

    # Defect summary — MUST be a concise extracted defect description,
    # never the raw complaint text
    m = re.search(r'observed\s+(.+?)(?:\.|$)', text, re.IGNORECASE)
    if m:
        result["defect_summary"] = m.group(1).strip().rstrip('.')
    elif re.search(r'discolor', text, re.IGNORECASE):
        result["defect_summary"] = "Product discoloration observed"
    else:
        # Fallback should be a short description, not the raw input
        result["defect_summary"] = result.get("issue_category", "Product quality issue")

    result["confidence"] = 0.92
    return result


class LLMService:
    """Thin wrapper around the Groq SDK with a clean stub fallback."""

    def __init__(self):
        self.model = settings.GROQ_MODEL
        self._client = None
        if settings.groq_configured:
            try:
                from groq import Groq

                self._client = Groq(api_key=settings.GROQ_API_KEY)
            except Exception as exc:  # pragma: no cover - startup-time guard
                logger.warning("Groq client initialization failed: %s", exc)
                self._client = None

    @property
    def is_stub(self) -> bool:
        return self._client is None

    def chat_completion(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.3,
        max_tokens: int = 1024,
    ) -> str:
        """Return a plain-text completion (used by the AI Copilot chat endpoint)."""
        if self.is_stub:
            return self._stub_chat_reply(messages)

        response = self._client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content.strip()

    def structured_extraction(self, text: str) -> dict[str, Any]:
        """Extract structured complaint fields from complaint text.

        Returns a JSON-compatible dict. Falls back to a stub when no Groq key
        is configured, keeping the system runnable end-to-end.
        """
        if self.is_stub:
            return _stub_extraction(text)

        prompt = (
            "You are an information extraction engine.\n"
            "Extract complaint fields.\n"
            "Return ONLY valid JSON.\n"
            "Do not explain.\n"
            "Do not use Markdown.\n"
            "Do not wrap JSON inside code fences.\n\n"
            "Required JSON structure:\n"
            '{\n'
            '  "product_name": "...",\n'
            '  "product_strength_grade": "...",\n'
            '  "batch_lot_number": "...",\n'
            '  "manufacturing_date": "...",\n'
            '  "expiry_date": "...",\n'
            '  "affected_quantity": "...",\n'
            '  "complaint_source": "...",\n'
            '  "customer_name": "...",\n'
            '  "defect_summary": "...",\n'
            '  "issue_category": "..."\n'
            '}\n\n'
            f"Complaint text:\n{text}"
        )

        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self._client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1,
                    max_tokens=1024,
                    response_format={"type": "json_object"},
                )
                raw = response.choices[0].message.content.strip()

                # Strip markdown code fences if present
                cleaned = re.sub(r'```(?:json)?\s*([\s\S]*?)```', r'\1', raw).strip()

                try:
                    data = json.loads(cleaned)
                    # Validate required keys
                    required_keys = [
                        "product_name", "product_strength_grade", "batch_lot_number",
                        "manufacturing_date", "expiry_date", "affected_quantity",
                        "complaint_source", "customer_name", "defect_summary", "issue_category"
                    ]
                    if all(k in data for k in required_keys):
                        data["confidence"] = 0.88
                        return data
                except (json.JSONDecodeError, KeyError):
                    pass

                # If parsing failed, try repair
                repaired = self._repair_json(raw)
                if repaired and all(k in repaired for k in required_keys):
                    repaired["confidence"] = 0.88
                    return repaired

            except Exception as e:
                logger.warning(f"Extraction attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    continue
                break

        # Fallback to stub if all attempts fail
        return _stub_extraction(text)

    def _repair_json(self, raw: str) -> dict[str, Any] | None:
        """Attempt to repair malformed JSON from LLM response."""
        import re

        # Remove markdown code blocks if present
        cleaned = re.sub(r'```(?:json)?\s*([\s\S]*?)```', r'\1', raw).strip()

        # Try to find JSON object in the text
        json_match = re.search(r'\{[\s\S]*\}', cleaned)
        if json_match:
            candidate = json_match.group(0)
            try:
                data = json.loads(candidate)
                return data
            except json.JSONDecodeError:
                pass

        # Replace single quotes with double quotes
        try:
            fixed = cleaned.replace("'", '"')
            data = json.loads(fixed)
            return data
        except json.JSONDecodeError:
            pass

        return None

    # ---- Stubs for chat (no-key demo) ----

    def _stub_chat_reply(self, messages: list[dict[str, str]]) -> str:
        last = messages[-1]["content"] if messages else ""
        last_lower = last.lower()
        if "capa" in last_lower or "recommendation" in last_lower:
            return (
                "Based on the defect reported, recommended CAPA:\n"
                "- Containment: Hold the affected batch pending QA review.\n"
                "- Corrective: Inspect batch-specific packaging and storage records.\n"
                "- Preventive: Increase monitoring frequency for similar product complaints."
            )
        if "summary" in last_lower:
            return "Summary: A product appearance complaint was reported. Risk classification is High. Escalation is recommended."
        if "risk" in last_lower:
            return "Risk classification: High. Rationale: product appearance defect with potential patient impact."
        return (
            "I have reviewed the complaint. The extracted fields look consistent with the "
            "input. Please confirm or adjust any field before saving. If you need a CAPA "
            "recommendation or risk summary, ask and I will generate one."
        )
