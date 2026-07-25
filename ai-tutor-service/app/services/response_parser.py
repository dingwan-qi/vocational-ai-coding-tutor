import json
import re
from typing import Any


FULL_CODE_PATTERNS = (
    r"^\s*(def|class|public\s+class|import\s+|#include|SELECT\s+.+\s+FROM)\b",
    r"if\s+__name__\s*==\s*['\"]__main__['\"]",
    r"<html[\s>].*</html>",
)


def parse_json_object(raw_text: str, fallback: dict[str, Any]) -> dict[str, Any]:
    try:
        parsed = json.loads(raw_text)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", raw_text, flags=re.S)
    if match:
        try:
            parsed = json.loads(match.group(0))
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

    return fallback


def looks_like_full_code(text: str | None) -> bool:
    if not text:
        return False
    line_count = len([line for line in text.splitlines() if line.strip()])
    if line_count >= 6:
        return True
    return any(re.search(pattern, text, flags=re.I | re.S) for pattern in FULL_CODE_PATTERNS)


def enforce_hint_safety(data: dict[str, Any], hint_level: int) -> dict[str, Any]:
    cleaned = dict(data)
    cleaned["hintLevel"] = hint_level

    if hint_level < 5:
        cleaned["shouldShowCode"] = False
        cleaned.pop("referenceCode", None)

    if hint_level <= 3:
        cleaned.pop("codeFragment", None)
        if looks_like_full_code(cleaned.get("hint")):
            cleaned["hint"] = "请先根据提示定位问题，不直接查看完整代码。"

    if hint_level == 4:
        cleaned["shouldShowCode"] = False
        fragment = cleaned.get("codeFragment")
        if looks_like_full_code(fragment):
            cleaned["codeFragment"] = None
            cleaned["hint"] = cleaned.get("hint") or "请只修改与当前错误直接相关的一小段代码。"

    return cleaned


def enforce_chat_safety(data: dict[str, Any], hint_level: int) -> dict[str, Any]:
    cleaned = dict(data)
    cleaned["hintLevel"] = hint_level
    if hint_level < 5:
        cleaned["containsCode"] = False
        cleaned["shouldShowCode"] = False
        if looks_like_full_code(cleaned.get("answer")):
            cleaned["answer"] = "这个阶段先不直接给完整答案。请根据当前错误继续定位关键逻辑。"
    return cleaned
