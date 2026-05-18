import json
import re

from app.models.app_context import AppContext
from app.models.threat import ThreatFramework, ThreatModel, ThreatEntry, RiskEntry
from app.services.llm.factory import get_llm_provider
from app.services.llm.base import LLMMessage
from app.services.llm import prompts


async def generate_missing_questions(ctx: AppContext, lang: str = "fr") -> list[str]:
    llm = get_llm_provider()
    prompt = prompts.build_missing_questions_prompt(ctx, lang=lang)
    resp = await llm.complete([LLMMessage(role="user", content=prompt)], max_tokens=800)
    return _parse_json_list(resp.content, lang=lang)


async def generate_threat_model(ctx: AppContext, framework: ThreatFramework, lang: str = "fr") -> ThreatModel:
    llm = get_llm_provider()
    if framework == ThreatFramework.STRIDE:
        prompt = prompts.build_stride_prompt(ctx, lang=lang)
    else:
        prompt = prompts.build_linddun_prompt(ctx, lang=lang)

    resp = await llm.complete(
        [LLMMessage(role="user", content=prompt)],
        max_tokens=4096,
        response_format={"type": "json_object"},
    )
    return _parse_threat_model(resp.content, framework)


# --- Internal parsers ---

_FALLBACK_QUESTIONS = {
    "fr": [
        "Quelles données sensibles l'application traite-t-elle ?",
        "Quel mécanisme d'authentification est utilisé ?",
        "Les données sont-elles chiffrées localement ?",
        "L'application communique-t-elle avec un backend ?",
        "Quel est le profil des utilisateurs ?",
        "Quels SDK tiers sont intégrés ?",
    ],
    "en": [
        "What sensitive data does the application handle?",
        "What authentication mechanism is used?",
        "Is locally stored data encrypted?",
        "Does the application communicate with a backend?",
        "What is the target user profile?",
        "Which third-party SDKs are integrated?",
    ],
}


def _parse_json_list(content: str, lang: str = "fr") -> list[str]:
    try:
        match = re.search(r'\[[\s\S]+\]', content)
        if match:
            data = json.loads(match.group(0))
            if isinstance(data, list):
                return [str(x) for x in data]
    except Exception:
        pass
    return _FALLBACK_QUESTIONS.get(lang, _FALLBACK_QUESTIONS["en"])


def _parse_threat_model(content: str, framework: ThreatFramework) -> ThreatModel:
    try:
        match = re.search(r'\{[\s\S]+\}', content)
        if match:
            data = json.loads(match.group(0))
        else:
            data = json.loads(content)
    except Exception:
        return ThreatModel(framework=framework)

    threats = []
    for t in data.get("threats", []):
        try:
            threats.append(ThreatEntry(**t))
        except Exception:
            pass

    risk_register = []
    for r in data.get("risk_register", []):
        try:
            risk_register.append(RiskEntry(**r))
        except Exception:
            pass

    return ThreatModel(framework=framework, threats=threats, risk_register=risk_register)
