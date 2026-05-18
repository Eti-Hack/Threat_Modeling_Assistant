import json
from app.services.llm.base import LLMMessage, LLMProvider, LLMResponse

_MOCK_QUESTIONS = json.dumps([
    "Quels types de données sensibles l'application manipule-t-elle (PII, données financières, médicales, géolocalisation) ?",
    "Quel mécanisme d'authentification est utilisé (mot de passe, OAuth, biométrie, JWT) ?",
    "L'application communique-t-elle avec un backend ? Quel type d'API (REST, GraphQL) et quel cloud provider ?",
    "Les données sont-elles stockées localement ? Si oui, sont-elles chiffrées (SQLCipher, EncryptedSharedPreferences) ?",
    "Quel est le profil des utilisateurs (grand public, enfants, employés d'entreprise) ?",
    "L'application intègre-t-elle des SDK tiers (Firebase, analytics, paiement, publicité) ?"
])

_MOCK_STRIDE = json.dumps({
    "threats": [
        {"id": "S1", "category": "Spoofing", "asset": "Identité utilisateur", "actor": "Attaquant externe",
         "attack": "Réutilisation de token JWT intercepté via réseau non chiffré pour se faire passer pour un utilisateur légitime.",
         "impact": "Usurpation d'identité, accès complet aux données de la victime.", "likelihood": "HIGH",
         "risk_score": 8, "masvs_controls": ["MASVS-AUTH-1", "MASVS-NETWORK-1"]},
        {"id": "S2", "category": "Spoofing", "asset": "Serveur backend API", "actor": "Attaquant de type Man-in-the-Middle",
         "attack": "Absence de certificate pinning permettant de présenter un certificat frauduleux et intercepter les communications.",
         "impact": "Interception de l'ensemble des données échangées avec le serveur.", "likelihood": "MEDIUM",
         "risk_score": 7, "masvs_controls": ["MASVS-NETWORK-1", "MASVS-NETWORK-2"]},
        {"id": "T1", "category": "Tampering", "asset": "Base de données locale", "actor": "Utilisateur malveillant (accès physique ou root)",
         "attack": "Modification directe des fichiers de base de données SQLite non chiffrée via accès root au système de fichiers.",
         "impact": "Corruption des données, contournement des contrôles applicatifs, escalade de privilèges.", "likelihood": "MEDIUM",
         "risk_score": 6, "masvs_controls": ["MASVS-STORAGE-2", "MASVS-RESILIENCE-1"]},
        {"id": "T2", "category": "Tampering", "asset": "Code applicatif (APK)", "actor": "Repackager malveillant",
         "attack": "Décompilation, modification et repackaging de l'APK pour injecter du code malveillant ou contourner les contrôles de licence.",
         "impact": "Distribution de version malveillante, vol de données utilisateurs.", "likelihood": "MEDIUM",
         "risk_score": 7, "masvs_controls": ["MASVS-RESILIENCE-3", "MASVS-RESILIENCE-4"]},
        {"id": "R1", "category": "Repudiation", "asset": "Actions utilisateur critiques", "actor": "Utilisateur interne malveillant",
         "attack": "Absence de journalisation côté serveur des transactions sensibles permettant de nier avoir effectué une action.",
         "impact": "Impossibilité de prouver l'imputabilité d'actions frauduleuses.", "likelihood": "MEDIUM",
         "risk_score": 5, "masvs_controls": ["MASVS-AUTH-2", "MASVS-CODE-4"]},
        {"id": "I1", "category": "Information Disclosure", "asset": "Données personnelles (PII)", "actor": "Application tierce malveillante",
         "attack": "Exposition de données sensibles via logs Android lisibles par d'autres applications ou via IPC non protégé.",
         "impact": "Fuite de données personnelles, violation RGPD.", "likelihood": "HIGH",
         "risk_score": 8, "masvs_controls": ["MASVS-STORAGE-1", "MASVS-PLATFORM-3", "MASVS-CODE-4"]},
        {"id": "I2", "category": "Information Disclosure", "asset": "Clés API et secrets", "actor": "Analyse statique de l'APK",
         "attack": "Hardcoding de clés API, tokens ou mots de passe directement dans le code source ou les ressources.",
         "impact": "Compromission de comptes backend, accès non autorisé à des services tiers.", "likelihood": "HIGH",
         "risk_score": 9, "masvs_controls": ["MASVS-STORAGE-2", "MASVS-CODE-3"]},
        {"id": "D1", "category": "Denial of Service", "asset": "API backend", "actor": "Attaquant externe",
         "attack": "Envoi massif de requêtes vers les endpoints API sans limitation de débit (rate limiting) côté serveur.",
         "impact": "Indisponibilité du service pour tous les utilisateurs légitimes.", "likelihood": "MEDIUM",
         "risk_score": 6, "masvs_controls": ["MASVS-NETWORK-1", "MASVS-AUTH-3"]},
        {"id": "E1", "category": "Elevation of Privilege", "asset": "Composants Android exportés", "actor": "Application malveillante installée",
         "attack": "Envoi d'Intent malveillant vers une Activity exportée sans vérification de permission pour accéder à des fonctionnalités réservées.",
         "impact": "Accès non autorisé à des fonctions privilégiées de l'application.", "likelihood": "HIGH",
         "risk_score": 8, "masvs_controls": ["MASVS-PLATFORM-1", "MASVS-PLATFORM-3"]},
        {"id": "E2", "category": "Elevation of Privilege", "asset": "Mécanisme d'authentification", "actor": "Attaquant local",
         "attack": "Contournement de l'écran de verrouillage biométrique via débogage ADB ou injection de résultat d'authentification.",
         "impact": "Accès complet à l'application sans authentification.", "likelihood": "LOW",
         "risk_score": 7, "masvs_controls": ["MASVS-AUTH-1", "MASVS-RESILIENCE-2"]}
    ],
    "risk_register": [
        {"threat_id": "I2", "risk": "Exposition de secrets hardcodés dans l'APK", "score": 9, "priority": "CRITICAL",
         "mitigation": "Supprimer tous les secrets du code source. Utiliser Android Keystore, variables d'environnement CI/CD, ou un vault (HashiCorp Vault, AWS Secrets Manager).",
         "masvs_ref": "MASVS-STORAGE-2, MASVS-CODE-3"},
        {"threat_id": "S1", "risk": "Usurpation d'identité via token intercepté", "score": 8, "priority": "CRITICAL",
         "mitigation": "Forcer HTTPS avec TLS 1.2+. Implémenter des tokens JWT à courte durée de vie avec refresh token rotatif. Activer certificate pinning.",
         "masvs_ref": "MASVS-AUTH-1, MASVS-AUTH-2, MASVS-NETWORK-1"},
        {"threat_id": "I1", "risk": "Fuite de données personnelles via logs ou IPC", "score": 8, "priority": "CRITICAL",
         "mitigation": "Désactiver les logs verbose en production (ProGuard). Protéger tous les composants exportés avec des permissions custom. Chiffrer les données sensibles.",
         "masvs_ref": "MASVS-STORAGE-1, MASVS-PLATFORM-3, MASVS-CODE-4"},
        {"threat_id": "E1", "risk": "Accès non autorisé via composants exportés", "score": 8, "priority": "CRITICAL",
         "mitigation": "Ajouter android:exported='false' sur tous les composants non destinés à être accessibles. Valider les Intents entrants. Utiliser des permissions personnalisées.",
         "masvs_ref": "MASVS-PLATFORM-1, MASVS-PLATFORM-3"},
        {"threat_id": "S2", "risk": "Interception des communications (MitM)", "score": 7, "priority": "HIGH",
         "mitigation": "Implémenter certificate pinning avec OkHttp/TrustKit. Configurer Network Security Config pour bloquer HTTP clair.",
         "masvs_ref": "MASVS-NETWORK-1, MASVS-NETWORK-2"},
        {"threat_id": "T2", "risk": "Repackaging malveillant de l'APK", "score": 7, "priority": "HIGH",
         "mitigation": "Activer la vérification d'intégrité (Google Play Integrity API). Utiliser ProGuard/R8 pour l'obfuscation. Vérifier la signature à l'exécution.",
         "masvs_ref": "MASVS-RESILIENCE-3, MASVS-RESILIENCE-4"},
        {"threat_id": "E2", "risk": "Contournement de l'authentification biométrique", "score": 7, "priority": "HIGH",
         "mitigation": "Utiliser BiometricPrompt avec CryptoObject lié au Keystore. Détecter le débogage ADB en production.",
         "masvs_ref": "MASVS-AUTH-1, MASVS-RESILIENCE-2"},
        {"threat_id": "T1", "risk": "Tampering de la base de données locale", "score": 6, "priority": "MEDIUM",
         "mitigation": "Chiffrer la base SQLite avec SQLCipher. Stocker les données critiques dans Android Keystore.",
         "masvs_ref": "MASVS-STORAGE-2, MASVS-RESILIENCE-1"},
        {"threat_id": "D1", "risk": "Déni de service sur l'API backend", "score": 6, "priority": "MEDIUM",
         "mitigation": "Implémenter rate limiting côté serveur (ex: 100 req/min/IP). Utiliser un WAF. Ajouter des mécanismes de backoff côté client.",
         "masvs_ref": "MASVS-NETWORK-1, MASVS-AUTH-3"},
        {"threat_id": "R1", "risk": "Non-imputabilité des actions critiques", "score": 5, "priority": "MEDIUM",
         "mitigation": "Journaliser côté serveur toutes les actions sensibles avec timestamp et identifiant utilisateur. Implémenter une piste d'audit immuable.",
         "masvs_ref": "MASVS-AUTH-2, MASVS-CODE-4"}
    ]
})

_MOCK_LINDDUN = json.dumps({
    "threats": [
        {"id": "L1", "category": "Linkability", "asset": "Historique de navigation / actions utilisateur",
         "actor": "SDK analytics tiers", "attack": "Corrélation de l'historique d'actions dans l'app avec d'autres sources de données pour créer un profil comportemental.",
         "impact": "Profilage des utilisateurs à leur insu.", "likelihood": "HIGH", "risk_score": 7,
         "masvs_controls": ["MASVS-STORAGE-1", "MASVS-NETWORK-1"]},
        {"id": "I1", "category": "Identifiability", "asset": "Identité réelle de l'utilisateur",
         "actor": "Serveur backend ou tiers", "attack": "Association d'un pseudonyme ou ID technique à une identité réelle via des données auxiliaires (email, numéro de téléphone).",
         "impact": "Réidentification d'utilisateurs supposément anonymes.", "likelihood": "HIGH", "risk_score": 8,
         "masvs_controls": ["MASVS-STORAGE-1", "MASVS-AUTH-1"]},
        {"id": "N1", "category": "Non-repudiation", "asset": "Actions utilisateur (achats, envois)",
         "actor": "Utilisateur / Fournisseur de service", "attack": "Journalisation excessive permettant de prouver des actions que l'utilisateur souhaitait garder privées.",
         "impact": "Atteinte au droit à l'oubli et à la vie privée.", "likelihood": "MEDIUM", "risk_score": 5,
         "masvs_controls": ["MASVS-STORAGE-1", "MASVS-CODE-4"]},
        {"id": "D1", "category": "Detectability", "asset": "Présence de l'utilisateur / utilisation de l'app",
         "actor": "Tiers observateur réseau", "attack": "Analyse du trafic chiffré (taille, timing, fréquence) pour déduire l'utilisation de l'application.",
         "impact": "Révélation d'informations sensibles par l'analyse de métadonnées réseau.", "likelihood": "LOW", "risk_score": 4,
         "masvs_controls": ["MASVS-NETWORK-1"]},
        {"id": "D2", "category": "Disclosure of information", "asset": "Données personnelles stockées",
         "actor": "Attaquant ayant accès au device", "attack": "Accès aux fichiers de l'application en clair (préférences, cache, base de données) via backup ADB ou accès root.",
         "impact": "Exposition de données personnelles sensibles.", "likelihood": "HIGH", "risk_score": 8,
         "masvs_controls": ["MASVS-STORAGE-2", "MASVS-RESILIENCE-1"]},
        {"id": "D3", "category": "Disclosure of information", "asset": "Communications réseau",
         "actor": "Attaquant MitM", "attack": "Interception du trafic réseau non chiffré ou avec certificat non validé exposant les données personnelles transmises.",
         "impact": "Divulgation de données sensibles en transit.", "likelihood": "MEDIUM", "risk_score": 7,
         "masvs_controls": ["MASVS-NETWORK-1", "MASVS-NETWORK-2"]},
        {"id": "U1", "category": "Unawareness", "asset": "Consentement utilisateur",
         "actor": "Éditeur de l'application", "attack": "Collecte de données personnelles sans information claire ni consentement explicite de l'utilisateur (permissions silencieuses, SDK cachés).",
         "impact": "Violation du RGPD, perte de confiance des utilisateurs.", "likelihood": "HIGH", "risk_score": 8,
         "masvs_controls": ["MASVS-PLATFORM-1", "MASVS-CODE-1"]},
        {"id": "U2", "category": "Unawareness", "asset": "Paramètres de confidentialité",
         "actor": "Éditeur / Design de l'app", "attack": "Interface trompeuse (dark patterns) rendant difficile la désactivation du suivi ou la suppression du compte.",
         "impact": "L'utilisateur ne peut pas exercer ses droits RGPD (accès, rectification, suppression).", "likelihood": "MEDIUM", "risk_score": 6,
         "masvs_controls": ["MASVS-PLATFORM-1"]},
        {"id": "NC1", "category": "Non-compliance", "asset": "Données de mineurs / données de santé",
         "actor": "Éditeur de l'application", "attack": "Traitement de données sensibles (santé, mineurs) sans base légale adéquate ni mesures de sécurité renforcées.",
         "impact": "Amendes RGPD (jusqu'à 4% du CA mondial), atteinte à l'image.", "likelihood": "MEDIUM", "risk_score": 9,
         "masvs_controls": ["MASVS-STORAGE-1", "MASVS-STORAGE-2", "MASVS-AUTH-1"]},
        {"id": "NC2", "category": "Non-compliance", "asset": "Politique de conservation des données",
         "actor": "Éditeur / Infrastructure backend", "attack": "Conservation des données personnelles au-delà de la durée nécessaire sans politique de purge automatique.",
         "impact": "Non-conformité RGPD, risque accru en cas de fuite.", "likelihood": "HIGH", "risk_score": 7,
         "masvs_controls": ["MASVS-STORAGE-1"]}
    ],
    "risk_register": [
        {"threat_id": "NC1", "risk": "Traitement non conforme de données sensibles", "score": 9, "priority": "CRITICAL",
         "mitigation": "Réaliser une analyse d'impact (DPIA). Définir une base légale pour chaque traitement. Mettre en place des mesures techniques renforcées pour les données sensibles.",
         "masvs_ref": "MASVS-STORAGE-1, MASVS-STORAGE-2, MASVS-AUTH-1"},
        {"threat_id": "I1", "risk": "Réidentification d'utilisateurs anonymisés", "score": 8, "priority": "CRITICAL",
         "mitigation": "Utiliser de vrais identifiants anonymes (UUID non réutilisables). Éviter de collecter des données permettant la triangulation d'identité.",
         "masvs_ref": "MASVS-STORAGE-1, MASVS-AUTH-1"},
        {"threat_id": "D2", "risk": "Exposition de données personnelles stockées", "score": 8, "priority": "CRITICAL",
         "mitigation": "Chiffrer toutes les données sensibles au repos avec EncryptedSharedPreferences ou SQLCipher. Désactiver les sauvegardes ADB pour les données sensibles.",
         "masvs_ref": "MASVS-STORAGE-2, MASVS-RESILIENCE-1"},
        {"threat_id": "U1", "risk": "Collecte de données sans consentement", "score": 8, "priority": "CRITICAL",
         "mitigation": "Implémenter une bannière de consentement conforme RGPD. Documenter tous les SDK tiers et les données qu'ils collectent. Permettre le refus granulaire.",
         "masvs_ref": "MASVS-PLATFORM-1, MASVS-CODE-1"},
        {"threat_id": "D3", "risk": "Divulgation de données en transit", "score": 7, "priority": "HIGH",
         "mitigation": "Forcer TLS 1.2+ sur toutes les connexions. Configurer Network Security Config. Implémenter certificate pinning.",
         "masvs_ref": "MASVS-NETWORK-1, MASVS-NETWORK-2"},
        {"threat_id": "L1", "risk": "Profilage comportemental par SDK tiers", "score": 7, "priority": "HIGH",
         "mitigation": "Auditer tous les SDK tiers et leurs permissions. Utiliser des SDK conformes RGPD. Minimiser les données envoyées aux analytics.",
         "masvs_ref": "MASVS-STORAGE-1, MASVS-NETWORK-1"},
        {"threat_id": "NC2", "risk": "Rétention excessive de données personnelles", "score": 7, "priority": "HIGH",
         "mitigation": "Définir et implémenter une politique de conservation (TTL). Mettre en place des jobs de purge automatique. Permettre la suppression du compte.",
         "masvs_ref": "MASVS-STORAGE-1"},
        {"threat_id": "U2", "risk": "Impossibilité d'exercer ses droits RGPD", "score": 6, "priority": "MEDIUM",
         "mitigation": "Ajouter un écran de paramètres de confidentialité clair. Implémenter les endpoints RGPD (accès, rectification, suppression, portabilité).",
         "masvs_ref": "MASVS-PLATFORM-1"},
        {"threat_id": "N1", "risk": "Journalisation excessive attentatoire à la vie privée", "score": 5, "priority": "MEDIUM",
         "mitigation": "Minimiser les données journalisées. Anonymiser les logs. Définir une durée de conservation des logs.",
         "masvs_ref": "MASVS-STORAGE-1, MASVS-CODE-4"},
        {"threat_id": "D1", "risk": "Détection d'utilisation de l'app par analyse réseau", "score": 4, "priority": "LOW",
         "mitigation": "Utiliser du padding de trafic ou un tunnel VPN pour les cas à haute sensibilité. Normaliser la taille des requêtes.",
         "masvs_ref": "MASVS-NETWORK-1"}
    ]
})


class MockProvider(LLMProvider):
    """Mock provider for testing — returns realistic pre-defined threat modeling data."""

    async def complete(self, messages, max_tokens=2048, temperature=0.2, response_format=None) -> LLMResponse:
        last = messages[-1].content if messages else ""

        if "questions" in last.lower() or "manquantes" in last.lower():
            content = _MOCK_QUESTIONS
        elif "linddun" in last.lower():
            content = _MOCK_LINDDUN
        else:
            content = _MOCK_STRIDE

        return LLMResponse(content=content, model="mock", input_tokens=0, output_tokens=0)
