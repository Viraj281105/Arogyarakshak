import type { Language } from '../shared/i18n/types';
import { common as sharedCommon } from '../shared/i18n/common';

// Single definition lives in packages/i18n; re-exported so existing import paths keep working.
export type { Language };

export interface MobileTranslations {
  appName: string;
  tagline: string;
  byodBadge: string;
  byodDescription: string;
  offlineNotice: string;
  offlineSubtext: string;
  // UNREVIEWED: hi/mr home strings are machine translated.
  home: {
    promise: string;
    scanTitle: string;
    scanDescription: string;
    journeyTitle: string;
    journey: string[];
    journeyNote: string;
    modulesTitle: string;
  };
  // UNREVIEWED: hi/mr auth strings are machine translated.
  auth: {
    signInTitle: string;
    registerTitle: string;
    lede: string;
    email: string;
    password: string;
    passwordHint: string;
    signIn: string;
    createAccount: string;
    haveAccount: string;
    noAccount: string;
    signOut: string;
    expired: string;
    unreachable: string;
    checking: string;
  };
  tabs: {
    home: string;
    billnyay: string;
    daavisetu: string;
    bimanyay: string;
    schemesetu: string;
    dawacheck: string;
  };
  scanner: {
    title: string;
    subtitle: string;
    instruction: string;
    billMode: string;
    denialMode: string;
    prescriptionMode: string;
    capture: string;
    retake: string;
    process: string;
    cameraPermissionTitle: string;
    cameraPermissionMsg: string;
    grantPermission: string;
    transientMemoryNotice: string;
    consentText: string;
    consentRequired: string;
    scanFirst: string;
  };
  resolution: {
    title: string;
    intro: string;
    mentionLabel: string;
    existingLabel: string;
    confidenceLabel: string;
    confirmBtn: string;
    rejectBtn: string;
    unavailable: string;
    uncalibratedNote: string;
  };
  modules: {
    billnyay: {
      title: string;
      desc: string;
      statutory: string;
      cta: string;
      cardTitle: string;
      cardBody: string;
      auditing: string;
      auditResults: string;
      charged: string;
      cghsCap: string;
      flagged: string;
      fair: string;
      notBenchmarked: string;
      unmatchedNotice: string;
      scanBillBtn: string;
      activeCaseReady: string;
      deleteCaseBtn: string;
      deleteCaseConfirmTitle: string;
      deleteCaseConfirmBody: string;
      draftAppealBtn: string;
      drafting: string;
      appealTitle: string;
      appealApprove: string;
      appealNeedsRevision: string;
      appealLlmBacked: string;
      appealTemplateNotice: string;
      appealFactsNotExtracted: string;
      downloadAppealPdf: string;
      shareAppealBtn: string;
    };
    daavisetu: {
      title: string;
      desc: string;
      statutory: string;
      cta: string;
      cardTitle: string;
      patientName: string;
      policyId: string;
      hospitalName: string;
      treatmentPlan: string;
      generating: string;
      generateBtn: string;
      scanFirstPrompt: string;
      generatedTitle: string;
      patient: string;
      policy: string;
      hospital: string;
      diagnosis: string;
      treatment: string;
      cost: string;
      status: string;
      readyForReview: string;
      downloadPdf: string;
      downloadPackage: string;
    };
    bimanyay: {
      title: string;
      desc: string;
      statutory: string;
      cta: string;
      cardTitle: string;
      policyNumber: string;
      insurerName: string;
      policyAge: string;
      claimedAmount: string;
      deniedAmount: string;
      denialCategoryLabel: string;
      denialCategoryPedNonDisclosure: string;
      denialCategoryRoomRentCapping: string;
      denialCategoryInvestigationOnly: string;
      denialCategoryDelayedIntimation: string;
      denialReason: string;
      diagnosis: string;
      auditBtn: string;
      auditing: string;
      copyDraft: string;
      violationsTitle: string;
      groTab: string;
      bharosaTab: string;
      ombudsmanTab: string;
      timelineTitle: string;
    };
    schemesetu: {
      title: string;
      desc: string;
      statutory: string;
      cta: string;
      cardTitle: string;
      income: string;
      state: string;
      category: string;
      medicalNeed: string;
      checkBtn: string;
      checking: string;
      provisionallyEligible: string;
      needsVerification: string;
      notEligible: string;
      howToClaim: string;
      howToVerify: string;
      nonDeterminative: string;
      officialSources: string;
      noMatches: string;
      criteriaEvaluated: string;
      criteriaNotEvaluated: string;
      provisionalNotice: string;
    };
    dawacheck: {
      title: string;
      desc: string;
      statutory: string;
      cta: string;
      cardTitle: string;
      brandOrGeneric: string;
      chargedMrp: string;
      quickSamples: string;
      checkBtn: string;
      checking: string;
      scanStrip: string;
      activeApi: string;
      overcharged: string;
      fairPrice: string;
      nppaCap: string;
      deviation: string;
      genericAvailable: string;
      statutoryNoticeTitle: string;
      statutoryNoticeBody: string;
      dataSourceNotice: string;
      prescriptionTranslatorTitle: string;
      prescriptionInputPlaceholder: string;
      translateBtn: string;
      unrecognizedNotice: string;
    };
  };
  common: {
    language: string;
    theme: string;
    light: string;
    dark: string;
    cancel: string;
    close: string;
    loading: string;
    delete: string;
    deleteCaseBtn: string;
    deleteCaseConfirmTitle: string;
    deleteCaseConfirmBody: string;
  };
}

export const translations: Record<Language, MobileTranslations> = {
  en: {
    appName: sharedCommon.en.appName,
    tagline: 'Healthcare Protection, Claim Justice & Welfare Access',
    byodBadge: 'Your file is not kept',
    byodDescription: 'Processed in transient memory. No permanent medical document storage.',
    home: {
      promise: 'Understand your healthcare. Know your next step.',
      scanTitle: 'Scan a hospital bill or claim letter',
      scanDescription: 'The document is read, compared with published CGHS and NPPA reference prices where a match exists, and then discarded.',
      journeyTitle: 'How a case moves',
      journey: ['Add your document', 'See what was read from it', 'Check what may be worth questioning', 'Prepare a draft and note what happens next'],
      journeyNote: 'Nothing is sent to a hospital or insurer for you.',
      modulesTitle: 'What you can check',
    },
    offlineNotice: 'No Internet Connection',
    offlineSubtext: 'Some features may be limited until connection is restored.',
    auth: {
      signInTitle: 'Sign in',
      registerTitle: 'Create an account',
      lede: 'Your cases and every check need an account, so that only you can open them.',
      email: 'Email',
      password: 'Password',
      passwordHint: 'Use 12 to 128 characters. Do not use your email address.',
      signIn: 'Sign in',
      createAccount: 'Create account',
      haveAccount: 'I already have an account',
      noAccount: 'Create an account',
      signOut: 'Sign out',
      expired: 'You were signed out. Sign in again to continue.',
      unreachable: 'The server cannot be reached. Check your connection and try again.',
      checking: 'Checking your sign-in…',
    },
    tabs: {
      home: 'Home',
      billnyay: 'BillNyay',
      daavisetu: 'DaaviSetu',
      bimanyay: 'BimaNyay',
      schemesetu: 'SchemeSetu',
      dawacheck: 'DawaCheck',
    },
    scanner: {
      title: 'Document Scanner',
      subtitle: 'Align bill, prescription, or denial letter within the frame',
      instruction: 'Hold camera steady with good lighting',
      billMode: 'Hospital Bill',
      denialMode: 'Denial Letter',
      prescriptionMode: 'Prescription',
      capture: 'Capture Document',
      retake: 'Retake',
      process: 'Analyze Document',
      cameraPermissionTitle: 'Camera Permission Needed',
      cameraPermissionMsg: 'ArogyaRakshak uses your camera to scan medical bills and denial letters. Images are processed transiently without permanent storage.',
      grantPermission: 'Allow Camera',
      transientMemoryNotice: 'BYOD Guard: Images expunged immediately after OCR extraction.',
      consentText: 'I agree that this document is read to find its details. The file is not kept; the details (such as the policy number and the illness) and a short masked excerpt are kept for up to 90 days, or until I delete the case. If AI reading is on, text with names and numbers masked is sent to Groq, which stores data in the United States. Masking can miss some.',
      consentRequired: 'Please give consent before scanning.',
      scanFirst: 'Scan a document first — consent is captured during the scan.',
    },
    resolution: {
      ...sharedCommon.en.resolution,
      unavailable: 'not available',
    },
    modules: {
      billnyay: {
        title: 'BillNyay',
        desc: 'Audit hospital discharge bills line-by-line against CGHS government benchmark rates.',
        statutory: "CGHS rates, 13 October 2025",
        cta: 'Audit Discharge Bill',
        cardTitle: 'Hospital Discharge Bill Audit',
        cardBody: "Scan a hospital bill to compare lines that name an exact procedure with the CGHS rates of 13 October 2025. Other lines are shown as not compared.",
        auditing: 'Auditing Line-Items...',
        auditResults: 'CGHS Tariff Audit Results',
        charged: 'Charged',
        cghsCap: 'CGHS reference',
        flagged: 'Flagged',
        fair: '✓ Fair',
        notBenchmarked: 'Not benchmarked',
        unmatchedNotice: '{count} item(s) totalling ₹{amount} have no CGHS benchmark and were NOT verified.',
        scanBillBtn: 'Scan Bill with Camera',
        activeCaseReady: 'Active case loaded from camera scan.',
        deleteCaseBtn: 'Delete case',
        deleteCaseConfirmTitle: 'Delete this case?',
        deleteCaseConfirmBody: 'This permanently deletes this case and everything derived from it — extracted entities, audits, and any generated documents. This cannot be undone.',
        draftAppealBtn: 'Draft IRDAI Appeal Letter',
        drafting: 'Running 5-Agent Appeal Pipeline...',
        appealTitle: 'Appeal Letter Drafted',
        appealApprove: '✓ Passed automated quality check',
        appealNeedsRevision: 'Flagged for Revision',
        appealLlmBacked: 'Grounded by a live LLM analysis of this case\'s documents.',
        appealTemplateNotice: 'Standard letter: no AI draft was available, so this letter says nothing specific about your case. Add your own facts before sending.',
        appealFactsNotExtracted: 'Denial details could not be extracted from your document. Fill in the denial code, insurer reason, and policy clause yourself before sending.',
        downloadAppealPdf: 'Download Appeal PDF with Tamper-check Code',
        shareAppealBtn: 'Share Appeal Letter',
      },
      daavisetu: {
        title: 'DaaviSetu',
        desc: "Checks which documents an insurer usually asks for, then puts your details on an information sheet for the hospital's insurance desk. It is not an official form, and it does not predict approval.",
        statutory: 'Not an official form',
        cta: 'Prepare Claim Form',
        cardTitle: 'Details for the hospital desk',
        patientName: 'Patient Full Name',
        policyId: 'Health Policy / TPA Card ID',
        hospitalName: 'Network Hospital Name',
        treatmentPlan: 'Planned Clinical Treatment / Procedure',
        generating: 'Filling the form…',
        generateBtn: 'Fill the pre-authorisation form',
        scanFirstPrompt: 'Tip: Scan your admission slip or policy first for instant extraction.',
        generatedTitle: '✓ Generated Pre-Auth Package',
        patient: 'Patient:',
        policy: 'Policy:',
        hospital: 'Hospital:',
        diagnosis: 'Diagnosis:',
        treatment: 'Treatment:',
        cost: 'Estimated Cost:',
        status: 'Status:',
        readyForReview: 'Ready for Review',
        downloadPdf: 'Download information sheet (PDF)',
        downloadPackage: 'Download Full Claim Package (ZIP)',
      },
      bimanyay: {
        ...sharedCommon.en.modules.bimanyay,
        title: 'BimaNyay',
        desc: 'Audit insurance repudiations and draft 3-tier appeals (GRO, Bima Bharosa, Ombudsman).',
        statutory: 'IRDAI circulars and regulations',
        cta: 'Dispute Insurance Denial',
        cardTitle: 'Claim Repudiation Dossier',
        insurerName: 'Insurer / TPA Name',
        policyAge: 'Policy Age (Years)',
        claimedAmount: 'Claimed Amount (₹)',
        deniedAmount: 'Denied / Deducted Amount (₹)',
        denialCategoryLabel: 'Denial Category',
        denialReason: 'Reason for Denial (from rejection letter)',
        diagnosis: 'Clinical Diagnosis',
        auditBtn: 'Audit Grounds & Draft 3-Tier Appeals',
        auditing: 'Auditing Regulatory Precedents...',
        copyDraft: 'Copy Selected Appeal Draft',
        violationsTitle: 'Provisions this rests on',
        groTab: 'Tier 1: GRO',
        bharosaTab: 'Tier 2: Bima Bharosa',
        ombudsmanTab: 'Tier 3: Ombudsman',
        timelineTitle: 'IRDAI Statutory SLA Timeline',
      },
      schemesetu: {
        ...sharedCommon.en.modules.schemesetu,
        title: 'SchemeSetu',
        desc: 'Assess eligibility for PMJAY (National) and MJPJAY (Maharashtra) welfare schemes.',
        statutory: 'AB-PMJAY & MJPJAY 2024 Rules',
        cta: 'Check Scheme Eligibility',
        cardTitle: 'Government Welfare Eligibility Assessment',
        income: 'Annual Family Income (₹)',
        state: 'State of Residence',
        category: 'Social Category (General / SC / ST / OBC)',
        medicalNeed: 'Required Medical Procedure / Specialty',
        checkBtn: 'Check Government Health Schemes',
        checking: 'Assessing Scheme Guidelines...',
        needsVerification: 'Verification needed',
        notEligible: 'Not Eligible',
        howToClaim: 'How to Claim at Empaneled Hospital:',
        noMatches: 'No government health scheme matches found for the given criteria.',
      },
      dawacheck: {
        ...sharedCommon.en.modules.dawacheck,
        title: 'DawaCheck',
        desc: "Compare a medicine price with the NPPA ceiling and see whether a generic may be stocked at Jan Aushadhi Kendras.",
        statutory: 'NPPA Schedule-I DPCO 2013',
        cta: 'Check Medicine Pricing',
        cardTitle: 'NPPA Schedule-I Ceiling Rate Check',
        brandOrGeneric: 'Brand / Generic Formulation Name',
        chargedMrp: 'Charged MRP / Unit Price (₹)',
        quickSamples: 'Quick verification samples:',
        checkBtn: 'Verify NPPA Price Compliance',
        checking: 'Verifying NPPA Gazettes...',
        scanStrip: 'Scan Medicine Packaging / Strip',
        activeApi: 'Active Ingredient:',
        overcharged: 'Overcharged Above Ceiling',
        fairPrice: 'Fair Price Compliant',
        nppaCap: 'NPPA Ceiling Cap',
        deviation: 'Deviation',
        genericAvailable: 'Low-Cost Generic Substitute Available (Jan Aushadhi)',
        statutoryNoticeTitle: 'Statutory Consumer Right (DPCO 2013)',
        statutoryNoticeBody: "Under the Drugs (Prices Control) Order, 2013, a scheduled medicine may not be sold above its notified ceiling price plus applicable tax. You can report suspected overcharging to NPPA on 1800 111 255.",
        dataSourceNotice: "Checked against a curated subset of {count} NPPA Schedule-I formulations, not the full national list. A medicine absent from this tool is not confirmed uncontrolled. These are NPPA ceilings effective 1 April 2026. They exclude GST, so a price up to 5% above is not flagged. NPPA revises them every April; confirm on Pharma Sahi Daam before disputing a price.",
        translateBtn: 'Translate Instructions',
      },
    },
    common: {
      language: 'Language',
      theme: 'Theme',
      light: 'Light',
      dark: 'Dark',
      cancel: 'Cancel',
      close: 'Close',
      loading: 'Loading...',
      delete: 'Delete',
      deleteCaseBtn: 'Delete case',
      deleteCaseConfirmTitle: 'Delete this case?',
      deleteCaseConfirmBody: 'This permanently deletes this case and everything derived from it — extracted entities, audits, and any generated documents. This cannot be undone.',
    },
  },
  hi: {
    appName: sharedCommon.hi.appName,
    tagline: 'स्वास्थ्य सुरक्षा, दावा न्याय एवं योजना सहायता',
    byodBadge: 'आपकी फ़ाइल नहीं रखी जाती',
    byodDescription: 'अस्थायी मेमोरी में संसाधित। कोई स्थायी मेडिकल दस्तावेज़ संचित नहीं होता।',
    home: {
      promise: 'अपनी स्वास्थ्य सेवा समझें। अगला कदम जानें।',
      scanTitle: 'अस्पताल का बिल या दावा पत्र स्कैन करें',
      scanDescription: 'दस्तावेज़ पढ़ा जाता है, जहाँ मिलान हो वहाँ प्रकाशित CGHS और NPPA संदर्भ मूल्यों से तुलना होती है, फिर उसे हटा दिया जाता है।',
      journeyTitle: 'केस कैसे आगे बढ़ता है',
      journey: ['अपना दस्तावेज़ जोड़ें', 'देखें कि उससे क्या पढ़ा गया', 'जाँचें कि किस पर प्रश्न करना उचित हो सकता है', 'मसौदा तैयार करें और आगे क्या हुआ, लिखें'],
      journeyNote: 'आपकी ओर से किसी अस्पताल या बीमा कंपनी को कुछ नहीं भेजा जाता।',
      modulesTitle: 'आप क्या जाँच सकते हैं',
    },
    offlineNotice: 'इंटरनेट कनेक्शन नहीं है',
    offlineSubtext: 'कनेक्शन बहाल होने तक कुछ सुविधाएं सीमित हो सकती हैं।',
    auth: {
      signInTitle: 'साइन इन करें',
      registerTitle: 'खाता बनाएँ',
      lede: 'आपके केस और हर जाँच के लिए खाता ज़रूरी है, ताकि उन्हें केवल आप खोल सकें।',
      email: 'ईमेल',
      password: 'पासवर्ड',
      passwordHint: '12 से 128 अक्षर रखें। अपना ईमेल पता पासवर्ड न बनाएँ।',
      signIn: 'साइन इन करें',
      createAccount: 'खाता बनाएँ',
      haveAccount: 'मेरा खाता पहले से है',
      noAccount: 'खाता बनाएँ',
      signOut: 'साइन आउट',
      expired: 'आप साइन आउट हो गए। जारी रखने के लिए फिर से साइन इन करें।',
      unreachable: 'सर्वर तक पहुँच नहीं हो रही। अपना कनेक्शन जाँचें और फिर कोशिश करें।',
      checking: 'आपका साइन-इन जाँचा जा रहा है…',
    },
    tabs: {
      home: 'मुख्य',
      billnyay: 'बिलन्याय',
      daavisetu: 'दावेसेतू',
      bimanyay: 'बीमान्याय',
      schemesetu: 'योजनासेतू',
      dawacheck: 'दवाचेक',
    },
    scanner: {
      title: 'दस्तावेज़ स्कैनर',
      subtitle: 'फ्रेम के भीतर बिल, नुस्खा या अस्वीकृति पत्र रखें',
      instruction: 'अच्छी रोशनी में कैमरा स्थिर रखें',
      billMode: 'अस्पताल बिल',
      denialMode: 'अस्वीकृति पत्र',
      prescriptionMode: 'दवा का पर्चा',
      capture: 'दस्तावेज़ कैप्चर करें',
      retake: 'पुनः लें',
      process: 'दस्तावेज़ का विश्लेषण करें',
      cameraPermissionTitle: 'कैमरा अनुमति आवश्यक',
      cameraPermissionMsg: 'आरोग्यरक्षक मेडिकल बिलों को स्कैन करने के लिए कैमरे का उपयोग करता है। छवियां बिना स्थायी संचयन के अस्थायी रूप से संसाधित होती हैं।',
      grantPermission: 'अनुमति दें',
      transientMemoryNotice: 'BYOD सुरक्षा: ओसीआर निष्कर्षण के बाद छवियां तुरंत हटा दी जाती हैं।',
      consentText: 'मैं सहमत हूँ कि विवरण निकालने के लिए यह दस्तावेज़ पढ़ा जाए। फ़ाइल नहीं रखी जाती; विवरण (जैसे पॉलिसी नंबर और बीमारी) और छिपाए गए नामों वाला छोटा अंश 90 दिन तक, या मेरे केस हटाने तक, रखा जाता है। AI पठन चालू होने पर नाम और नंबर छिपाकर पाठ Groq को भेजा जाता है, जो अमेरिका में डेटा रखती है। कुछ नाम या नंबर छूट सकते हैं।',
      consentRequired: 'कृपया स्कैन करने से पहले सहमति दें।',
      scanFirst: 'पहले दस्तावेज़ स्कैन करें — सहमति स्कैन के समय ली जाती है।',
    },
    resolution: {
      ...sharedCommon.hi.resolution,
      unavailable: 'उपलब्ध नहीं',
    },
    modules: {
      billnyay: {
        title: 'बिलन्याय',
        desc: 'सीजीएचएस सरकारी दरों के विरुद्ध अस्पताल बिल की प्रत्येक मद की जांच करें।',
        statutory: "CGHS दरें, 13 अक्टूबर 2025",
        cta: 'अस्पताल बिल जांचें',
        cardTitle: 'अस्पताल डिस्चार्ज बिल ऑडिट',
        cardBody: "अस्पताल का बिल स्कैन करें: जो पंक्तियाँ सटीक प्रक्रिया का नाम बताती हैं, उनकी तुलना 13 अक्टूबर 2025 की CGHS दरों से होती है। बाकी पंक्तियाँ \"तुलना नहीं हुई\" दिखती हैं।",
        auditing: 'मदों का विश्लेषण हो रहा है...',
        auditResults: 'सीजीएचएस टैरिफ ऑडिट परिणाम',
        charged: 'वसूल किया गया',
        cghsCap: 'सीजीएचएस संदर्भ दर',
        flagged: 'संदिग्ध दरें',
        fair: '✓ उचित दर',
        notBenchmarked: 'जाँच नहीं हुई',
        unmatchedNotice: '{count} मदों (₹{amount}) के लिए CGHS मानक नहीं है, इनकी जाँच नहीं हुई।',
        scanBillBtn: 'कैमरे से बिल स्कैन करें',
        activeCaseReady: 'स्कैन से सक्रिय केस लोड हो गया है।',
        deleteCaseBtn: 'केस हटाएं',
        deleteCaseConfirmTitle: 'क्या यह केस हटाना है?',
        deleteCaseConfirmBody: 'यह इस केस और इससे प्राप्त सभी डेटा — निकाली गई जानकारी, ऑडिट, और जनरेट किए गए दस्तावेज़ — को स्थायी रूप से हटा देगा। इसे पूर्ववत नहीं किया जा सकता।',
        draftAppealBtn: 'इरडा अपील पत्र तैयार करें',
        drafting: '5-एजेंट अपील पाइपलाइन चल रही है...',
        appealTitle: 'अपील पत्र तैयार हुआ',
        appealApprove: '✓ स्वचालित गुणवत्ता जाँच में उत्तीर्ण', // needs native-speaker QA
        appealNeedsRevision: 'संशोधन हेतु चिह्नित',
        appealLlmBacked: 'इस केस के दस्तावेज़ों के लाइव एआई विश्लेषण पर आधारित।',
        appealTemplateNotice: 'मानक पत्र: AI मसौदा उपलब्ध नहीं था, इसलिए इस पत्र में आपके मामले की कोई खास बात नहीं है। भेजने से पहले अपने तथ्य जोड़ें।',
        appealFactsNotExtracted: 'आपके दस्तावेज़ से अस्वीकृति विवरण नहीं निकाला जा सका। भेजने से पहले अस्वीकृति कोड, बीमाकर्ता का कारण और पॉलिसी खंड स्वयं भरें।',
        downloadAppealPdf: 'छेड़छाड़-जाँच कोड के साथ अपील पीडीएफ डाउनलोड करें',
        shareAppealBtn: 'अपील पत्र साझा करें',
      },
      daavisetu: {
        title: 'दावेसेतू',
        desc: "देखता है कि बीमाकर्ता आम तौर पर कौन से दस्तावेज़ माँगते हैं, फिर आपका विवरण अस्पताल के बीमा डेस्क के लिए एक जानकारी पत्र पर रखता है। यह सरकारी या बीमाकर्ता का फ़ॉर्म नहीं है, और मंज़ूरी का अनुमान नहीं लगाता।",
        statutory: 'आधिकारिक फ़ॉर्म नहीं',
        cta: 'दावा प्रपत्र तैयार करें',
        cardTitle: 'अस्पताल डेस्क के लिए विवरण',
        patientName: 'मरीज़ का पूरा नाम',
        policyId: 'स्वास्थ्य बीमा / टीपीए कार्ड संख्या',
        hospitalName: 'अस्पताल का नाम',
        treatmentPlan: 'प्रस्तावित उपचार या सर्जरी',
        generating: 'फ़ॉर्म भरा जा रहा है…',
        generateBtn: 'पूर्व-प्राधिकरण प्रपत्र भरें',
        scanFirstPrompt: 'सुझाव: त्वरित विवरण निष्कर्षण के लिए पहले प्रवेश पर्ची स्कैन करें।',
        generatedTitle: '✓ तैयार पूर्व-प्राधिकरण पैकेज',
        patient: 'मरीज़:',
        policy: 'पॉलिसी:',
        hospital: 'अस्पताल:',
        diagnosis: 'निदान:',
        treatment: 'उपचार:',
        cost: 'अनुमानित लागत:',
        status: 'स्थिति:',
        readyForReview: 'समीक्षा हेतु तैयार',
        downloadPdf: 'जानकारी पत्र (PDF) डाउनलोड करें',
        downloadPackage: 'पूर्ण दावा पैकेज डाउनलोड करें (ZIP)',
      },
      bimanyay: {
        ...sharedCommon.hi.modules.bimanyay,
        title: 'बीमान्याय',
        desc: 'बीमा अस्वीकृति की जांच करें और 3-स्तरीय अपील (GRO, बीमा भरोसा, लोकपाल) तैयार करें।',
        statutory: 'IRDAI के परिपत्र और विनियम',
        cta: 'बीमा अस्वीकृति को चुनौती दें',
        cardTitle: 'दावा अस्वीकृति विवरण',
        insurerName: 'बीमा कंपनी / टीपीए का नाम',
        policyAge: 'पॉलिसी की अवधि (वर्ष)',
        claimedAmount: 'दावा की गई राशि (₹)',
        deniedAmount: 'अस्वीकृत / काटी गई राशि (₹)',
        denialCategoryLabel: 'अस्वीकृति श्रेणी',
        denialReason: 'अस्वीकृति का कारण (पत्र अनुसार)',
        diagnosis: 'रोग का निदान',
        auditBtn: 'अस्वीकृति की जांच करें व 3-स्तरीय अपील बनाएं',
        auditing: 'विधिक नियमों की जांच हो रही है...',
        copyDraft: 'चयनित अपील ड्राफ्ट कॉपी करें',
        violationsTitle: 'जिन प्रावधानों पर यह आधारित है',
        groTab: 'स्तर 1: जीआरओ (GRO)',
        bharosaTab: 'स्तर 2: बीमा भरोसा',
        ombudsmanTab: 'स्तर 3: लोकपाल',
        timelineTitle: 'इरडा वैधानिक समयसीमा (SLA)',
      },
      schemesetu: {
        ...sharedCommon.hi.modules.schemesetu,
        title: 'योजनासेतू',
        desc: 'पीएमजेएवाई (राष्ट्रीय) और महात्मा फुले (महाराष्ट्र) योजनाओं की पात्रता जांचें।',
        statutory: 'आयुष्मान भारत एवं एमजेपीजेएवाई नियम',
        cta: 'योजना पात्रता जांचें',
        cardTitle: 'सरकारी स्वास्थ्य योजना पात्रता मूल्यांकन',
        income: 'वार्षिक पारिवारिक आय (₹)',
        state: 'निवास का राज्य',
        category: 'सामाजिक श्रेणी (सामान्य / अजा / अजजा / अपिव)',
        medicalNeed: 'आवश्यक चिकित्सा उपचार / विशेषज्ञता',
        checkBtn: 'स्वास्थ्य योजना पात्रता जांचें',
        checking: 'योजना नियमों की समीक्षा हो रही है...',
        needsVerification: 'पुष्टि आवश्यक',
        notEligible: 'पात्र नहीं',
        howToClaim: 'अस्पताल में लाभ कैसे प्राप्त करें:',
        noMatches: 'दी गई जानकारी के आधार पर कोई योजना मेल नहीं खाई।',
      },
      dawacheck: {
        ...sharedCommon.hi.modules.dawacheck,
        title: 'दवाचेक',
        desc: "दवा की कीमत NPPA अधिकतम सीमा से मिलाएँ और देखें कि जन औषधि केंद्र पर जेनेरिक मिल सकता है या नहीं।",
        statutory: 'एनपीपीए अनुसूची-I डीपीसीओ 2013',
        cta: 'दवा की कीमत जांचें',
        cardTitle: 'एनपीपीए अनुसूची-I मूल्य सीमा जांच',
        brandOrGeneric: 'दवा या ब्रांड का नाम',
        chargedMrp: 'वसूल की गई एमआरपी / इकाई मूल्य (₹)',
        quickSamples: 'त्वरित परीक्षण नमूने:',
        checkBtn: 'एनपीपीए मूल्य अनुपालन जांचें',
        checking: 'सरकारी अधिसूचनाओं की जांच हो रही है...',
        scanStrip: 'दवा का पत्ता स्कैन करें',
        activeApi: 'सक्रिय घटक (API):',
        overcharged: 'अधिकतम सीमा से अधिक शुल्क',
        fairPrice: 'उचित वैधानिक मूल्य',
        nppaCap: 'एनपीपीए मूल्य सीमा',
        deviation: 'अंतर',
        genericAvailable: 'कम लागत वाला जेनेरिक विकल्प उपलब्ध (जन औषधि)',
        statutoryNoticeTitle: 'वैधानिक उपभोक्ता अधिकार (डीपीसीओ 2013)',
        statutoryNoticeBody: "ड्रग्स (प्राइस कंट्रोल) ऑर्डर, 2013 के तहत अनुसूचित दवा अपनी अधिसूचित अधिकतम कीमत और लागू कर से अधिक पर नहीं बेची जा सकती। अधिक वसूली का संदेह हो तो NPPA को 1800 111 255 पर बताएँ।",
        dataSourceNotice: "यह जांच NPPA अनुसूची-I की {count} चयनित दवाओं की सूची पर आधारित है, पूरी राष्ट्रीय सूची पर नहीं। इस सूची में न होने का अर्थ यह नहीं कि दवा मूल्य-नियंत्रण से मुक्त है। ये 1 अप्रैल 2026 से लागू NPPA अधिकतम मूल्य हैं। इनमें GST शामिल नहीं है, इसलिए इनसे 5% तक अधिक कीमत को चिह्नित नहीं किया जाता। NPPA हर अप्रैल इन्हें बदलता है; किसी कीमत पर आपत्ति से पहले Pharma Sahi Daam पर पुष्टि करें।",
        translateBtn: 'निर्देश अनुवाद करें',
      },
    },
    common: {
      language: 'भाषा',
      theme: 'थीम',
      light: 'लाइट',
      dark: 'डार्क',
      cancel: 'रद्द करें',
      close: 'बंद करें',
      loading: 'लोड हो रहा है...',
      delete: 'हटाएं',
      deleteCaseBtn: 'केस हटाएं',
      deleteCaseConfirmTitle: 'क्या यह केस हटाना है?',
      deleteCaseConfirmBody: 'यह इस केस और इससे प्राप्त सभी डेटा — निकाली गई जानकारी, ऑडिट, और जनरेट किए गए दस्तावेज़ — को स्थायी रूप से हटा देगा। इसे पूर्ववत नहीं किया जा सकता।',
    },
  },
  mr: {
    appName: sharedCommon.mr.appName,
    tagline: 'आरोग्य संरक्षण, दावा न्याय आणि योजना सहाय्य',
    byodBadge: 'तुमची फाइल ठेवली जात नाही',
    byodDescription: 'अल्पकालीन मेमरीमध्ये प्रक्रिया. वैद्यकीय दस्तऐवज कायमस्वरूपी साठवले जात नाहीत.',
    home: {
      promise: 'तुमची आरोग्य सेवा समजून घ्या. पुढचे पाऊल जाणा.',
      scanTitle: 'रुग्णालय बिल किंवा दावा पत्र स्कॅन करा',
      scanDescription: 'कागदपत्र वाचले जाते, जुळणी असेल तिथे प्रकाशित CGHS आणि NPPA संदर्भ किंमतींशी तुलना होते आणि मग ते टाकून दिले जाते.',
      journeyTitle: 'केस कशी पुढे जाते',
      journey: ['तुमचे कागदपत्र जोडा', 'त्यातून काय वाचले ते पाहा', 'कशावर प्रश्न विचारणे योग्य ठरेल ते तपासा', 'मसुदा तयार करा आणि पुढे काय झाले ते नोंदवा'],
      journeyNote: 'तुमच्या वतीने कोणत्याही रुग्णालयाला किंवा विमा कंपनीला काहीही पाठवले जात नाही.',
      modulesTitle: 'तुम्ही काय तपासू शकता',
    },
    offlineNotice: 'इंटरनेट कनेक्शन नाही',
    offlineSubtext: 'कनेक्शन पूर्ववत होईपर्यंत काही सुविधा मर्यादित असू शकतात.',
    auth: {
      signInTitle: 'साइन इन करा',
      registerTitle: 'खाते तयार करा',
      lede: 'तुमच्या केस आणि प्रत्येक तपासणीसाठी खाते आवश्यक आहे, जेणेकरून त्या फक्त तुम्हीच उघडू शकाल.',
      email: 'ईमेल',
      password: 'पासवर्ड',
      passwordHint: '12 ते 128 अक्षरे वापरा. तुमचा ईमेल पत्ता पासवर्ड म्हणून वापरू नका.',
      signIn: 'साइन इन करा',
      createAccount: 'खाते तयार करा',
      haveAccount: 'माझे खाते आधीच आहे',
      noAccount: 'खाते तयार करा',
      signOut: 'साइन आउट',
      expired: 'तुम्ही साइन आउट झाला आहात. पुढे जाण्यासाठी पुन्हा साइन इन करा.',
      unreachable: 'सर्व्हरशी संपर्क होत नाही. तुमचे कनेक्शन तपासा आणि पुन्हा प्रयत्न करा.',
      checking: 'तुमचे साइन-इन तपासले जात आहे…',
    },
    tabs: {
      home: 'मुख्य',
      billnyay: 'बिलन्याय',
      daavisetu: 'दावेसेतू',
      bimanyay: 'बीमान्याय',
      schemesetu: 'योजनासेतू',
      dawacheck: 'दवाचेक',
    },
    scanner: {
      title: 'दस्तऐवज स्कॅनर',
      subtitle: 'चौकटीत बिल, प्रिस्क्रिप्शन किंवा नकार पत्र व्यवस्थित ठेवा',
      instruction: 'चांगल्या प्रकाशात कॅमेरा स्थिर धरा',
      billMode: 'रुग्णालय बिल',
      denialMode: 'विमा नकार पत्र',
      prescriptionMode: 'डॉक्टरांचे प्रिस्क्रिप्शन',
      capture: 'दस्तऐवज फोटो घ्या',
      retake: 'पुन्हा घ्या',
      process: 'दस्तऐवज तपासा',
      cameraPermissionTitle: 'कॅमेरा परवानगी आवश्यक',
      cameraPermissionMsg: 'आरोग्यरक्षक वैद्यकीय बिले स्कॅन करण्यासाठी कॅमेरा वापरतो. चित्रे कायमस्वरूपी साठवणुकीशिवाय तात्पुरती तपासली जातात.',
      grantPermission: 'परवानगी द्या',
      transientMemoryNotice: 'BYOD सुरक्षा: ओसीआर प्रक्रियेनंतर चित्रे तात्काळ नष्ट केली जातात.',
      consentText: 'तपशील काढण्यासाठी हे कागदपत्र वाचले जाईल याला माझी संमती आहे. फाइल ठेवली जात नाही; तपशील (जसे पॉलिसी क्रमांक आणि आजार) आणि नावे झाकलेला छोटा उतारा 90 दिवसांपर्यंत, किंवा मी केस हटवेपर्यंत, ठेवला जातो. AI वाचन सुरू असल्यास नावे आणि क्रमांक झाकून मजकूर Groq कडे पाठवला जातो, जी अमेरिकेत डेटा ठेवते. काही नावे किंवा क्रमांक सुटू शकतात.',
      consentRequired: 'कृपया स्कॅन करण्यापूर्वी संमती द्या.',
      scanFirst: 'आधी दस्तऐवज स्कॅन करा — संमती स्कॅनवेळी घेतली जाते.',
    },
    resolution: {
      ...sharedCommon.mr.resolution,
      unavailable: 'उपलब्ध नाही',
    },
    modules: {
      billnyay: {
        title: 'बिलन्याय',
        desc: 'सीजीएचएस सरकारी दरांच्या आधारे रुग्णालयाच्या बिलाचे सखोल परीक्षण करा.',
        statutory: "CGHS दर, 13 ऑक्टोबर 2025",
        cta: 'रुग्णालय बिल तपासा',
        cardTitle: 'रुग्णालय डिस्चार्ज बिल परीक्षण',
        cardBody: "रुग्णालयाचे बिल स्कॅन करा: नेमक्या प्रक्रियेचे नाव सांगणाऱ्या ओळींची 13 ऑक्टोबर 2025 च्या CGHS दरांशी तुलना होते. इतर ओळी \"तुलना नाही\" अशा दिसतात.",
        auditing: 'दरांचे परीक्षण सुरू आहे...',
        auditResults: 'सीजीएचएस दर तपासणी निकाल',
        charged: 'आकारलेले शुल्क',
        cghsCap: 'सीजीएचएस संदर्भ दर',
        flagged: 'जादा आकारणी',
        fair: '✓ योग्य दर',
        notBenchmarked: 'पडताळणी झाली नाही',
        unmatchedNotice: '{count} नोंदींसाठी (₹{amount}) CGHS मानक नाही, त्यांची पडताळणी झाली नाही.',
        scanBillBtn: 'कॅमेऱ्याने बिल स्कॅन करा',
        activeCaseReady: 'स्कॅनवरून सक्रिय केस लोड झाली आहे.',
        deleteCaseBtn: 'केस हटवा',
        deleteCaseConfirmTitle: 'ही केस हटवायची आहे का?',
        deleteCaseConfirmBody: 'यामुळे ही केस आणि त्यातून मिळालेला सर्व डेटा — काढलेल्या नोंदी, ऑडिट्स, आणि तयार केलेली कागदपत्रे — कायमची हटवली जातील. ही क्रिया पूर्ववत करता येणार नाही.',
        draftAppealBtn: 'आयआरडीएआय अपील पत्र तयार करा',
        drafting: '5-एजंट अपील पाइपलाइन सुरू आहे...',
        appealTitle: 'अपील पत्र तयार झाले',
        appealApprove: '✓ स्वयंचलित गुणवत्ता तपासणी उत्तीर्ण', // needs native-speaker QA
        appealNeedsRevision: 'सुधारणेसाठी चिन्हांकित',
        appealLlmBacked: 'या केसच्या कागदपत्रांच्या थेट एआय विश्लेषणावर आधारित.',
        appealTemplateNotice: 'प्रमाणित पत्र: AI मसुदा उपलब्ध नव्हता, म्हणून या पत्रात तुमच्या प्रकरणाबद्दल काही विशेष नाही. पाठवण्यापूर्वी तुमची माहिती जोडा.',
        appealFactsNotExtracted: 'तुमच्या कागदपत्रातून नकाराचा तपशील काढता आला नाही. पाठवण्यापूर्वी नकार कोड, विमा कंपनीचे कारण आणि पॉलिसी कलम स्वतः भरा.',
        downloadAppealPdf: 'छेडछाड-तपासणी कोडसह अपील पीडीएफ डाउनलोड करा',
        shareAppealBtn: 'अपील पत्र सामायिक करा',
      },
      daavisetu: {
        title: 'दावेसेतू',
        desc: "विमा कंपन्या सहसा कोणती कागदपत्रे मागतात ते तपासते, मग तुमचा तपशील रुग्णालयाच्या विमा डेस्कसाठी माहिती पत्रकावर ठेवते. हा सरकारी किंवा विमा कंपनीचा फॉर्म नाही, आणि मंजुरीचा अंदाज देत नाही.",
        statutory: 'अधिकृत अर्ज नाही',
        cta: 'दावा अर्ज तयार करा',
        cardTitle: 'रुग्णालय डेस्कसाठी तपशील',
        patientName: 'रुग्णाचे पूर्ण नाव',
        policyId: 'आरोग्य विमा / टीपीए कार्ड क्रमांक',
        hospitalName: 'रुग्णालयाचे नाव',
        treatmentPlan: 'नियोजित उपचार किंवा शस्त्रक्रिया',
        generating: 'फॉर्म भरला जात आहे…',
        generateBtn: 'पूर्व-अधिकृतता अर्ज भरा',
        scanFirstPrompt: 'टीप: जलद तपशील मिळवण्यासाठी प्रथम ॲडमिशन पावती स्कॅन करा.',
        generatedTitle: '✓ तयार पूर्व-अधिकृतता पॅकेज',
        patient: 'रुग्ण:',
        policy: 'विमा पॉलिसी:',
        hospital: 'रुग्णालय:',
        diagnosis: 'रोगनिदान:',
        treatment: 'उपचार:',
        cost: 'अंदाजे खर्च:',
        status: 'स्थिती:',
        readyForReview: 'तपासणीसाठी सज्ज',
        downloadPdf: 'माहिती पत्रक (PDF) डाउनलोड करा',
        downloadPackage: 'संपूर्ण दावा पॅकेज डाउनलोड करा (ZIP)',
      },
      bimanyay: {
        ...sharedCommon.mr.modules.bimanyay,
        title: 'बीमान्याय',
        desc: 'विमा दावा नकाराचे परीक्षण करा आणि ३-स्तरीय अपील (GRO, विमा भरोसा, लोकपाल) तयार करा.',
        statutory: 'IRDAI ची परिपत्रके आणि विनियम',
        cta: 'विमा नकाराविरुद्ध दाद मागा',
        cardTitle: 'विमा दावा नकार तपशील',
        insurerName: 'विमा कंपनी / टीपीएचे नाव',
        policyAge: 'पॉलिसीचे वय (वर्षे)',
        claimedAmount: 'मागणी केलेली रक्कम (₹)',
        deniedAmount: 'नाकारलेली / कापलेली रक्कम (₹)',
        denialCategoryLabel: 'नकाराचा प्रकार',
        denialReason: 'नकाराचे कारण (पत्रातील)',
        diagnosis: 'रोगनिदान',
        auditBtn: 'नकाराचे परीक्षण करा व ३-स्तरीय अपील बनवा',
        auditing: 'कायदेशीर नियमांची तपासणी सुरू आहे...',
        copyDraft: 'निवडलेला अपील मसुदा कॉपी करा',
        violationsTitle: 'ज्या तरतुदींवर हे आधारित आहे',
        groTab: 'स्तर १: जीआरओ (GRO)',
        bharosaTab: 'स्तर २: विमा भरोसा',
        ombudsmanTab: 'स्तर ३: लोकपाल',
        timelineTitle: 'आयआरडीएआय वैधानिक मुदत (SLA)',
      },
      schemesetu: {
        ...sharedCommon.mr.modules.schemesetu,
        title: 'योजनासेतू',
        desc: 'पीएमजेएवाय (राष्ट्रीय) आणि महात्मा फुले (महाराष्ट्र) आरोग्य योजनांची पात्रता तपासा.',
        statutory: 'आयुष्मान भारत व एमजेपीजेएवाय नियमावली',
        cta: 'योजना पात्रता तपासा',
        cardTitle: 'शासकीय आरोग्य योजना पात्रता चाचणी',
        income: 'वार्षिक कौटुंबिक उत्पन्न (₹)',
        state: 'राज्य',
        category: 'सामाजिक प्रवर्ग (खुला / अनु. जाती / अनु. जमाती / इमाव)',
        medicalNeed: 'आवश्यक वैद्यकीय उपचार / शस्त्रक्रिया',
        checkBtn: 'शासकीय योजना पात्रता तपासा',
        checking: 'योजनेच्या अटी तपासल्या जात आहेत...',
        needsVerification: 'पडताळणी आवश्यक',
        notEligible: 'अपात्र',
        howToClaim: 'रुग्णालयात लाभ कसा मिळवावा:',
        noMatches: 'दिलेल्या माहितीनुसार कोणतीही शासकीय योजना आढळली नाही.',
      },
      dawacheck: {
        ...sharedCommon.mr.modules.dawacheck,
        title: 'दवाचेक',
        desc: "औषधाची किंमत NPPA कमाल मर्यादेशी जुळवा आणि जन औषधी केंद्रात जेनेरिक मिळू शकते का ते पाहा.",
        statutory: 'एनपीपीए अनुसूची-१ डीपीसीओ २०१३',
        cta: 'औषधांची किंमत तपासा',
        cardTitle: 'एनपीपीए अनुसूची-१ कमाल दर पडताळणी',
        brandOrGeneric: 'औषध किंवा ब्रँडचे नाव',
        chargedMrp: 'आकारलेला दर / एमआरपी (₹)',
        quickSamples: 'जलद पडताळणी नमुने:',
        checkBtn: 'एनपीपीए दर नियमावली तपासा',
        checking: 'शासकीय दरांची पडताळणी सुरू आहे...',
        scanStrip: 'औषध पाकीट स्कॅन करा',
        activeApi: 'सक्रिय घटक (API):',
        overcharged: 'कमाल मर्यादेपेक्षा जास्त दर',
        fairPrice: 'योग्य शासकीय दर',
        nppaCap: 'एनपीपीए कमाल मर्यादा',
        deviation: 'फरक',
        genericAvailable: 'परवडणारा जेनेरिक पर्याय उपलब्ध (जन औषधी)',
        statutoryNoticeTitle: 'वैधानिक ग्राहक हक्क (डीपीसीओ २०१३)',
        statutoryNoticeBody: "औषधे (किंमत नियंत्रण) आदेश, 2013 नुसार अनुसूचित औषध अधिसूचित कमाल किंमत अधिक लागू कर यापेक्षा जास्त दराने विकता येत नाही. जास्त आकारणीचा संशय असल्यास NPPA ला 1800 111 255 वर कळवा.",
        dataSourceNotice: "ही तपासणी NPPA अनुसूची-१ मधील निवडक {count} औषधांच्या यादीवर आधारित आहे, संपूर्ण राष्ट्रीय यादीवर नाही. या यादीत नसणे म्हणजे औषध किंमत-नियंत्रणमुक्त आहे असे नाही. या 1 एप्रिल 2026 पासून लागू NPPA कमाल किमती आहेत. यात GST धरलेला नाही, म्हणून यांपेक्षा 5% पर्यंत जास्त किंमत चिन्हांकित केली जात नाही. NPPA दर एप्रिलमध्ये त्या बदलते; किमतीवर आक्षेप घेण्यापूर्वी Pharma Sahi Daam वर खात्री करा.",
        translateBtn: 'सूचनांचे भाषांतर करा',
      },
    },
    common: {
      language: 'भाषा',
      theme: 'थीम',
      light: 'लाइट',
      dark: 'डार्क',
      cancel: 'रद्द करा',
      close: 'बंद करा',
      loading: 'लोड होत आहे...',
      delete: 'हटवा',
      deleteCaseBtn: 'केस हटवा',
      deleteCaseConfirmTitle: 'ही केस हटवायची आहे का?',
      deleteCaseConfirmBody: 'यामुळे ही केस आणि त्यातून मिळालेला सर्व डेटा — काढलेल्या नोंदी, ऑडिट्स, आणि तयार केलेली कागदपत्रे — कायमची हटवली जातील. ही क्रिया पूर्ववत करता येणार नाही.',
    },
  },
};
