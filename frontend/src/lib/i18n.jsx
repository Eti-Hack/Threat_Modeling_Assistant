import { createContext, useContext, useState, useEffect } from 'react'

const T = {
  fr: {
    // Navigation
    back: 'Retour',
    stepContext: 'Contexte',
    stepQuestions: 'Questions',
    stepModel: 'Modèle de menace',
    toggleDark: 'Basculer le mode sombre',
    statusBar: 'Threat Modeling Assistant — OWASP MASVS v2',

    // UploadZone
    uploadTitle: 'Threat Modeling Assistant',
    uploadSubtitle: 'Générez un modèle de menace STRIDE ou LINDDUN, un risk register et des contrôles MASVS pour votre application mobile Android.',
    uploadDropLabel: 'Déposer un APK Android (optionnel)',
    uploadDropHint: 'ou cliquer pour parcourir — max 100 Mo',
    uploadDescLabel: 'Description de l\'application',
    uploadDescPlaceholder: 'Ex : Application bancaire mobile pour particuliers. Gère les virements, la consultation de solde et l\'authentification biométrique. Backend REST sur AWS...',
    uploadDescHint: 'Sans APK, seule la description est utilisée pour générer le modèle.',
    uploadBtn: 'Analyser',
    uploadLoading: 'Analyse en cours…',
    uploadErrorRequired: 'Déposez un APK ou saisissez une description de l\'application.',
    uploadErrorExt: 'Le fichier doit avoir l\'extension .apk',

    // QuestionForm
    questionsTitle: 'Informations complémentaires',
    questionsSubtitle: 'L\'IA a identifié des informations manquantes pour affiner le modèle de menace. Répondez aux questions ci-dessous.',
    questionsPlaceholder: 'Votre réponse (optionnelle)…',
    frameworkLabel: 'Framework de modélisation',
    strideDesc: 'Spoofing · Tampering · Repudiation · Information Disclosure · DoS · EoP',
    linddunDesc: 'Modélisation centrée vie privée — Linkability · Identifiability · Disclosure…',
    generateBtn: 'Générer le modèle de menace',
    generateLoading: 'Génération du modèle de menace…',

    // ThreatModelView
    modelTitle: 'Modèle de menace',
    threatCount: (n, r) => `${n} menaces · ${r} risques identifiés`,
    exportJson: 'Exporter JSON',
    tabThreats: 'Menaces',
    tabRegister: 'Risk Register',
    tabMitigations: 'Mitigations',
    fieldAsset: 'Asset',
    fieldActor: 'Acteur',
    fieldAttack: 'Attaque',
    fieldImpact: 'Impact',

    // RiskRegister
    colId: 'ID',
    colRisk: 'Risque',
    colScore: 'Score',
    colPriority: 'Priorité',
    colMitigation: 'Mitigation',
    colMasvs: 'MASVS',

    // MitigationPanel
    mitScore: (n) => `Score : ${n}/9`,
    mitLabel: 'Mitigation',
    masvsGroups: {
      'MASVS-STORAGE':    'Stockage',
      'MASVS-CRYPTO':     'Cryptographie',
      'MASVS-AUTH':       'Authentification',
      'MASVS-NETWORK':    'Réseau',
      'MASVS-PLATFORM':   'Plateforme',
      'MASVS-CODE':       'Qualité du code',
      'MASVS-RESILIENCE': 'Résilience',
      'Autres':           'Autres',
    },
  },

  en: {
    // Navigation
    back: 'Back',
    stepContext: 'Context',
    stepQuestions: 'Questions',
    stepModel: 'Threat Model',
    toggleDark: 'Toggle dark mode',
    statusBar: 'Threat Modeling Assistant — OWASP MASVS v2',

    // UploadZone
    uploadTitle: 'Threat Modeling Assistant',
    uploadSubtitle: 'Generate a STRIDE or LINDDUN threat model, risk register and MASVS controls for your Android mobile application.',
    uploadDropLabel: 'Drop an Android APK (optional)',
    uploadDropHint: 'or click to browse — max 100 MB',
    uploadDescLabel: 'Application description',
    uploadDescPlaceholder: 'E.g. Mobile banking app for retail customers. Handles transfers, balance inquiries and biometric authentication. REST backend on AWS...',
    uploadDescHint: 'Without an APK, only the description is used to generate the model.',
    uploadBtn: 'Analyze',
    uploadLoading: 'Analyzing…',
    uploadErrorRequired: 'Drop an APK or enter an application description.',
    uploadErrorExt: 'File must have the .apk extension',

    // QuestionForm
    questionsTitle: 'Additional information',
    questionsSubtitle: 'The AI has identified missing information to refine the threat model. Answer the questions below.',
    questionsPlaceholder: 'Your answer (optional)…',
    frameworkLabel: 'Modeling framework',
    strideDesc: 'Spoofing · Tampering · Repudiation · Information Disclosure · DoS · EoP',
    linddunDesc: 'Privacy-focused modeling — Linkability · Identifiability · Disclosure…',
    generateBtn: 'Generate threat model',
    generateLoading: 'Generating threat model…',

    // ThreatModelView
    modelTitle: 'Threat Model',
    threatCount: (n, r) => `${n} threats · ${r} risks identified`,
    exportJson: 'Export JSON',
    tabThreats: 'Threats',
    tabRegister: 'Risk Register',
    tabMitigations: 'Mitigations',
    fieldAsset: 'Asset',
    fieldActor: 'Actor',
    fieldAttack: 'Attack',
    fieldImpact: 'Impact',

    // RiskRegister
    colId: 'ID',
    colRisk: 'Risk',
    colScore: 'Score',
    colPriority: 'Priority',
    colMitigation: 'Mitigation',
    colMasvs: 'MASVS',

    // MitigationPanel
    mitScore: (n) => `Score: ${n}/9`,
    mitLabel: 'Mitigation',
    masvsGroups: {
      'MASVS-STORAGE':    'Storage',
      'MASVS-CRYPTO':     'Cryptography',
      'MASVS-AUTH':       'Authentication',
      'MASVS-NETWORK':    'Network',
      'MASVS-PLATFORM':   'Platform',
      'MASVS-CODE':       'Code Quality',
      'MASVS-RESILIENCE': 'Resilience',
      'Autres':           'Other',
    },
  },
}

const LanguageContext = createContext(null)

export function LanguageProvider({ children }) {
  const [lang, setLangState] = useState(() => localStorage.getItem('lang') || 'fr')

  function setLang(l) {
    setLangState(l)
    localStorage.setItem('lang', l)
  }

  return (
    <LanguageContext.Provider value={{ lang, setLang, t: T[lang] }}>
      {children}
    </LanguageContext.Provider>
  )
}

export function useLanguage() {
  return useContext(LanguageContext)
}
