from app.models.app_context import AppContext

# --- MASVS v2 reference included in every prompt ---
_MASVS_REF = """
Contrôles MASVS v2 disponibles (utilise les IDs exacts) :
MASVS-STORAGE-1 : Les données sensibles ne sont pas conservées inutilement
MASVS-STORAGE-2 : Les données sensibles sont chiffrées au repos
MASVS-CRYPTO-1  : Cryptographie forte et algorithmes à jour
MASVS-CRYPTO-2  : Gestion sécurisée des clés cryptographiques
MASVS-AUTH-1    : Authentification forte côté serveur
MASVS-AUTH-2    : Gestion sécurisée des sessions (tokens, expiration)
MASVS-AUTH-3    : Protection contre force brute et credential stuffing
MASVS-NETWORK-1 : TLS 1.2+ configuré correctement, certificat valide
MASVS-NETWORK-2 : Certificate pinning implémenté
MASVS-PLATFORM-1: Composants Android exportés protégés (permissions, intents)
MASVS-PLATFORM-2: WebView sécurisée (JS désactivé si inutile, pas d'accès fichier)
MASVS-PLATFORM-3: IPC sécurisé (content providers, intents implicites)
MASVS-CODE-1    : Validation et assainissement de toutes les entrées
MASVS-CODE-2    : Dépendances tierces à jour, sans CVE connue
MASVS-CODE-3    : Mode débogage désactivé en production
MASVS-CODE-4    : Gestion des erreurs sans fuite d'informations
MASVS-RESILIENCE-1: Détection de root/jailbreak
MASVS-RESILIENCE-2: Prévention du débogage dynamique (anti-debug)
MASVS-RESILIENCE-3: Détection de tampering et intégrité du code
MASVS-RESILIENCE-4: Obfuscation du code sensible
"""

_LANG_OVERRIDE_EN = (
    "\nIMPORTANT: Write ALL generated text (questions, asset names, actor descriptions, "
    "attack descriptions, impact descriptions, risk descriptions, mitigations) in ENGLISH."
)


def _lang_suffix(lang: str) -> str:
    return _LANG_OVERRIDE_EN if lang == "en" else ""


def _ctx_summary(ctx: AppContext) -> str:
    answers_txt = "\n".join(f"  - {q}: {a}" for q, a in ctx.answers.items()) or "  (aucune)"
    return f"""Package         : {ctx.package_name or 'inconnu'}
Version         : {ctx.version or 'inconnue'}
Permissions     : {', '.join(ctx.permissions) or 'aucune'}
Activités       : {', '.join(ctx.exported_activities) or 'aucune'}
Services        : {', '.join(ctx.exported_services) or 'aucun'}
Récepteurs      : {', '.join(ctx.exported_receivers) or 'aucun'}
Fournisseurs    : {', '.join(ctx.exported_providers) or 'aucun'}
Endpoints API   : {', '.join(ctx.endpoints) or 'aucun détecté'}
Description     : {ctx.description or 'non fournie'}
Réponses complémentaires :
{answers_txt}"""


def build_missing_questions_prompt(ctx: AppContext, lang: str = "fr") -> str:
    return f"""Tu es un expert en modélisation de menaces pour applications mobiles Android (OWASP MASVS/MSTG).

Contexte extrait de l'APK :
{_ctx_summary(ctx)}

En te basant sur ce contexte, génère exactement 6 questions essentielles pour compléter le modèle de menace.
Les questions doivent porter sur des informations MANQUANTES et CRITIQUES pour la sécurité, par exemple :
- Nature des données sensibles manipulées (PII, financières, médicales, géolocalisation…)
- Mécanisme d'authentification et gestion des sessions
- Architecture backend (type de serveur, cloud provider, base de données)
- Profil des utilisateurs (grand public, entreprise, enfants…)
- Chiffrement des données stockées localement
- Intégrations tierces (analytics, paiement, SSO, Firebase…)

Réponds UNIQUEMENT avec un tableau JSON valide de 6 chaînes, sans texte avant ni après :
["Question 1 ?", "Question 2 ?", "Question 3 ?", "Question 4 ?", "Question 5 ?", "Question 6 ?"]{_lang_suffix(lang)}"""


def build_stride_prompt(ctx: AppContext, lang: str = "fr") -> str:
    return f"""Tu es un expert en modélisation de menaces STRIDE pour applications mobiles Android.
Tu maîtrises OWASP MASVS v2, MSTG et les vecteurs d'attaque Android.

Contexte de l'application :
{_ctx_summary(ctx)}

{_MASVS_REF}

Génère un modèle de menace STRIDE complet. STRIDE = Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege.
Chaque catégorie doit avoir au moins 1 menace. Génère au minimum 10 menaces réalistes basées sur le contexte.

Règles de scoring :
- risk_score : entier 1-9
- likelihood / priority : "CRITICAL" (8-9), "HIGH" (6-7), "MEDIUM" (4-5), "LOW" (1-3)

Réponds UNIQUEMENT avec ce JSON valide (aucun texte avant ni après, aucun markdown) :
{{
  "threats": [
    {{
      "id": "S1",
      "category": "Spoofing",
      "asset": "nom de l'asset ciblé",
      "actor": "type d'acteur malveillant",
      "attack": "description de l'attaque en 1-2 phrases concrètes",
      "impact": "impact sur la CIA (confidentialité, intégrité, disponibilité)",
      "likelihood": "HIGH",
      "risk_score": 8,
      "masvs_controls": ["MASVS-AUTH-1", "MASVS-NETWORK-1"]
    }}
  ],
  "risk_register": [
    {{
      "threat_id": "S1",
      "risk": "description du risque métier",
      "score": 8,
      "priority": "CRITICAL",
      "mitigation": "mesures de mitigation concrètes et applicables",
      "masvs_ref": "MASVS-AUTH-1, MASVS-NETWORK-1"
    }}
  ]
}}{_lang_suffix(lang)}"""


def build_linddun_prompt(ctx: AppContext, lang: str = "fr") -> str:
    return f"""Tu es un expert en modélisation de menaces vie privée avec LINDDUN pour applications mobiles Android.
Tu maîtrises OWASP MASVS v2, GDPR, et les vecteurs d'atteinte à la vie privée.

Contexte de l'application :
{_ctx_summary(ctx)}

{_MASVS_REF}

Génère un modèle de menace LINDDUN complet. LINDDUN = Linkability, Identifiability, Non-repudiation, Detectability, Disclosure of information, Unawareness, Non-compliance.
Chaque catégorie doit avoir au moins 1 menace. Génère au minimum 10 menaces réalistes.

Règles de scoring :
- risk_score : entier 1-9
- likelihood / priority : "CRITICAL" (8-9), "HIGH" (6-7), "MEDIUM" (4-5), "LOW" (1-3)

Réponds UNIQUEMENT avec ce JSON valide (aucun texte avant ni après, aucun markdown) :
{{
  "threats": [
    {{
      "id": "L1",
      "category": "Linkability",
      "asset": "nom de l'asset ou donnée concernée",
      "actor": "entité qui exploite la menace",
      "attack": "description de la menace vie privée en 1-2 phrases concrètes",
      "impact": "impact sur la vie privée des utilisateurs",
      "likelihood": "HIGH",
      "risk_score": 7,
      "masvs_controls": ["MASVS-STORAGE-1", "MASVS-NETWORK-1"]
    }}
  ],
  "risk_register": [
    {{
      "threat_id": "L1",
      "risk": "description du risque vie privée",
      "score": 7,
      "priority": "HIGH",
      "mitigation": "mesures de mitigation concrètes (minimisation, pseudonymisation, consentement…)",
      "masvs_ref": "MASVS-STORAGE-1, MASVS-NETWORK-1"
    }}
  ]
}}{_lang_suffix(lang)}"""
