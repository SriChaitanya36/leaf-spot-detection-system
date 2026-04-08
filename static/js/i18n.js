/**
 * i18n.js — Multilingual Support
 * Languages: English (en), Hindi (hi), Telugu (te)
 */

const TRANSLATIONS = {
  en: {
    nav_home: "Home", nav_detect: "Detect", nav_dashboard: "Dashboard",
    hero_badge: "AI-Powered Agriculture",
    hero_title: "Detect Plant Diseases Instantly",
    hero_sub: "Upload a leaf photo or use your camera. Our AI identifies diseases, severity, and gives expert treatment advice in seconds.",
    btn_scan: "Scan a Leaf", btn_history: "View History",
    stat_diseases: "Diseases Detected", stat_accuracy: "AI Accuracy", stat_speed: "Analysis Speed",
    hcard_ai: "AI Analysis", hcard_ai_sub: "Deep Learning CNN",
    hcard_report: "PDF Report", hcard_report_sub: "Download instantly",
    diseases_title: "Diseases We Detect",
    hiw_title: "How It Works",
    step1_title: "Upload or Capture", step1_desc: "Upload a leaf photo or capture directly from your device camera",
    step2_title: "AI Analysis",       step2_desc: "CNN model identifies disease and OpenCV measures infected area",
    step3_title: "Get Report",        step3_desc: "View detailed diagnosis and download professional PDF report",
    recent_title: "Recent Detections",
    footer_text: "AI-powered plant health for every farmer",
    detect_title: "Scan Your Leaf", detect_sub: "Upload one or multiple leaf images, or use your camera",
    plant_label: "Select Plant Type",
    tab_upload: "📁 Upload", tab_camera: "📷 Camera",
    dz_text: "Drop leaf images here or click to browse", dz_hint: "PNG, JPG, WEBP · Multiple files supported",
    cam_start: "Click below to start camera",
    btn_start_cam: "▶ Start Camera", btn_capture: "📸 Capture", btn_stop: "■ Stop",
    btn_analyse: "🔍 Analyse Leaf",
    loader_text: "Analyzing leaf health using AI...",
    es_title: "Ready to Analyse", es_sub: "Upload a leaf image and click Analyse to see results here",
    img_original: "Original", img_annotated: "Disease Highlighted",
    m_severity: "Severity", m_infected: "Infected Area", m_health: "Health Impact",
    hb_health: "Plant Health",
    acc_causes: "Causes & Symptoms", acc_causes_h: "Causes", acc_symp_h: "Symptoms",
    acc_effects: "Effects on Plant",
    acc_treatment: "Treatment & Control", treat_chem: "Chemical Treatment", treat_org: "Organic Treatment",
    control_measures: "Control Measures",
    btn_pdf: "📄 Download PDF Report", btn_share: "🔗 Share",
    dash_title: "Detection Analytics", dash_sub: "Your plant health monitoring history",
    btn_new_scan: "+ New Scan",
    kpi_total: "Total Scans", kpi_diseased: "Diseased Leaves", kpi_severe: "Severe Cases", kpi_conf: "Avg. Confidence",
    chart_disease: "Disease Distribution", chart_severity: "Severity Breakdown", chart_monthly: "Monthly Scan Activity",
    hist_title: "Detection History",
    th_date: "Date & Time", th_plant: "Plant", th_disease: "Disease",
    th_severity: "Severity", th_infected: "Infected %", th_conf: "Confidence",
    th_impact: "Health Impact", th_actions: "Actions",
  },

  hi: {
    nav_home: "होम", nav_detect: "जांच करें", nav_dashboard: "डैशबोर्ड",
    hero_badge: "AI-संचालित कृषि",
    hero_title: "पौधों की बीमारियां तुरंत पहचानें",
    hero_sub: "पत्ती की फोटो अपलोड करें या कैमरा उपयोग करें। हमारा AI बीमारी, गंभीरता और उपचार सेकंडों में बताता है।",
    btn_scan: "पत्ती स्कैन करें", btn_history: "इतिहास देखें",
    stat_diseases: "बीमारियां पहचानी", stat_accuracy: "AI सटीकता", stat_speed: "विश्लेषण गति",
    hcard_ai: "AI विश्लेषण", hcard_ai_sub: "डीप लर्निंग CNN",
    hcard_report: "PDF रिपोर्ट", hcard_report_sub: "तुरंत डाउनलोड",
    diseases_title: "हम कौनसी बीमारियां पहचानते हैं",
    hiw_title: "यह कैसे काम करता है",
    step1_title: "अपलोड या कैप्चर करें", step1_desc: "पत्ती की फोटो अपलोड करें या कैमरे से सीधे लें",
    step2_title: "AI विश्लेषण",          step2_desc: "CNN मॉडल बीमारी पहचानता है और OpenCV संक्रमित क्षेत्र मापता है",
    step3_title: "रिपोर्ट प्राप्त करें",  step3_desc: "विस्तृत निदान देखें और PDF रिपोर्ट डाउनलोड करें",
    recent_title: "हाल की जांच",
    footer_text: "हर किसान के लिए AI-संचालित पौधा स्वास्थ्य",
    detect_title: "पत्ती स्कैन करें", detect_sub: "एक या अधिक पत्ती की छवियां अपलोड करें या कैमरा उपयोग करें",
    plant_label: "पौधे का प्रकार चुनें",
    tab_upload: "📁 अपलोड", tab_camera: "📷 कैमरा",
    dz_text: "पत्ती की छवियां यहां छोड़ें या क्लिक करें", dz_hint: "PNG, JPG, WEBP · एकाधिक फ़ाइलें",
    cam_start: "कैमरा शुरू करने के लिए नीचे क्लिक करें",
    btn_start_cam: "▶ कैमरा शुरू करें", btn_capture: "📸 फोटो लें", btn_stop: "■ बंद करें",
    btn_analyse: "🔍 पत्ती का विश्लेषण करें",
    loader_text: "AI से पत्ती के स्वास्थ्य का विश्लेषण हो रहा है...",
    es_title: "विश्लेषण के लिए तैयार", es_sub: "पत्ती की छवि अपलोड करें और परिणाम देखने के लिए विश्लेषण करें",
    img_original: "मूल", img_annotated: "बीमारी हाइलाइट",
    m_severity: "गंभीरता", m_infected: "संक्रमित क्षेत्र", m_health: "स्वास्थ्य प्रभाव",
    hb_health: "पौधे का स्वास्थ्य",
    acc_causes: "कारण और लक्षण", acc_causes_h: "कारण", acc_symp_h: "लक्षण",
    acc_effects: "पौधे पर प्रभाव",
    acc_treatment: "उपचार और नियंत्रण", treat_chem: "रासायनिक उपचार", treat_org: "जैविक उपचार",
    control_measures: "नियंत्रण उपाय",
    btn_pdf: "📄 PDF रिपोर्ट डाउनलोड करें", btn_share: "🔗 साझा करें",
    dash_title: "जांच विश्लेषण", dash_sub: "आपके पौधे के स्वास्थ्य की निगरानी का इतिहास",
    btn_new_scan: "+ नई जांच",
    kpi_total: "कुल स्कैन", kpi_diseased: "रोगग्रस्त पत्तियां", kpi_severe: "गंभीर मामले", kpi_conf: "औसत सटीकता",
    chart_disease: "बीमारी वितरण", chart_severity: "गंभीरता विश्लेषण", chart_monthly: "मासिक स्कैन गतिविधि",
    hist_title: "जांच इतिहास",
    th_date: "तारीख और समय", th_plant: "पौधा", th_disease: "बीमारी",
    th_severity: "गंभीरता", th_infected: "संक्रमित %", th_conf: "सटीकता",
    th_impact: "स्वास्थ्य प्रभाव", th_actions: "कार्रवाई",
  },

  te: {
    nav_home: "హోమ్", nav_detect: "పరీక్షించు", nav_dashboard: "డ్యాష్‌బోర్డ్",
    hero_badge: "AI-ఆధారిత వ్యవసాయం",
    hero_title: "పంట వ్యాధులు వెంటనే గుర్తించండి",
    hero_sub: "ఆకు ఫోటో అప్‌లోడ్ చేయండి లేదా కెమెరా వాడండి. మా AI సెకన్లలో వ్యాధి, తీవ్రత మరియు చికిత్స సూచిస్తుంది.",
    btn_scan: "ఆకు స్కాన్ చేయండి", btn_history: "చరిత్ర చూడండి",
    stat_diseases: "వ్యాధులు గుర్తించబడ్డాయి", stat_accuracy: "AI నిర్ధారణ", stat_speed: "విశ్లేషణ వేగం",
    hcard_ai: "AI విశ్లేషణ", hcard_ai_sub: "డీప్ లెర్నింగ్ CNN",
    hcard_report: "PDF నివేదిక", hcard_report_sub: "వెంటనే డౌన్‌లోడ్",
    diseases_title: "మేము గుర్తించే వ్యాధులు",
    hiw_title: "ఇది ఎలా పని చేస్తుంది",
    step1_title: "అప్‌లోడ్ లేదా క్యాప్చర్", step1_desc: "ఆకు ఫోటో అప్‌లోడ్ చేయండి లేదా కెమెరాతో నేరుగా తీయండి",
    step2_title: "AI విశ్లేషణ",             step2_desc: "CNN మోడల్ వ్యాధిని గుర్తిస్తుంది, OpenCV సోకిన ప్రాంతం కొలుస్తుంది",
    step3_title: "నివేదిక పొందండి",          step3_desc: "వివరణాత్మక రోగనిర్ణయం చూడండి మరియు PDF నివేదిక డౌన్‌లోడ్ చేయండి",
    recent_title: "తాజా పరీక్షలు",
    footer_text: "ప్రతి రైతుకు AI-ఆధారిత పంట ఆరోగ్యం",
    detect_title: "మీ ఆకు స్కాన్ చేయండి", detect_sub: "ఒకటి లేదా అనేక ఆకు చిత్రాలు అప్‌లోడ్ చేయండి",
    plant_label: "మొక్క రకం ఎంచుకోండి",
    tab_upload: "📁 అప్‌లోడ్", tab_camera: "📷 కెమెరా",
    dz_text: "ఇక్కడ ఆకు చిత్రాలు వదలండి లేదా క్లిక్ చేయండి", dz_hint: "PNG, JPG, WEBP · బహుళ ఫైళ్లు",
    cam_start: "కెమెరా ప్రారంభించడానికి క్రింద క్లిక్ చేయండి",
    btn_start_cam: "▶ కెమెరా ప్రారంభించు", btn_capture: "📸 ఫోటో తీయి", btn_stop: "■ ఆపు",
    btn_analyse: "🔍 ఆకు విశ్లేషించు",
    loader_text: "AI ఉపయోగించి ఆకు ఆరోగ్యం విశ్లేషిస్తున్నాము...",
    es_title: "విశ్లేషణకు సిద్ధం", es_sub: "ఆకు చిత్రం అప్‌లోడ్ చేసి ఇక్కడ ఫలితాలు చూడటానికి విశ్లేషించు క్లిక్ చేయండి",
    img_original: "మూల చిత్రం", img_annotated: "వ్యాధి హైలైట్",
    m_severity: "తీవ్రత", m_infected: "సోకిన ప్రాంతం", m_health: "ఆరోగ్య ప్రభావం",
    hb_health: "మొక్క ఆరోగ్యం",
    acc_causes: "కారణాలు మరియు లక్షణాలు", acc_causes_h: "కారణాలు", acc_symp_h: "లక్షణాలు",
    acc_effects: "మొక్కపై ప్రభావాలు",
    acc_treatment: "చికిత్స మరియు నియంత్రణ", treat_chem: "రసాయన చికిత్స", treat_org: "సేంద్రీయ చికిత్స",
    control_measures: "నియంత్రణ చర్యలు",
    btn_pdf: "📄 PDF నివేదిక డౌన్‌లోడ్", btn_share: "🔗 షేర్ చేయి",
    dash_title: "పరీక్ష విశ్లేషణ", dash_sub: "మీ మొక్క ఆరోగ్య పర్యవేక్షణ చరిత్ర",
    btn_new_scan: "+ కొత్త స్కాన్",
    kpi_total: "మొత్తం స్కాన్లు", kpi_diseased: "వ్యాధిగ్రస్త ఆకులు", kpi_severe: "తీవ్ర కేసులు", kpi_conf: "సగటు నిర్ధారణ",
    chart_disease: "వ్యాధి పంపిణీ", chart_severity: "తీవ్రత విభజన", chart_monthly: "నెలవారీ స్కాన్ కార్యకలాపం",
    hist_title: "పరీక్ష చరిత్ర",
    th_date: "తేదీ మరియు సమయం", th_plant: "మొక్క", th_disease: "వ్యాధి",
    th_severity: "తీవ్రత", th_infected: "సోకిన %", th_conf: "నిర్ధారణ",
    th_impact: "ఆరోగ్య ప్రభావం", th_actions: "చర్యలు",
  }
};

let currentLang = localStorage.getItem('leafscan_lang') || 'en';

function setLang(lang) {
  currentLang = lang;
  localStorage.setItem('leafscan_lang', lang);
  applyTranslations();
  // sync all selects
  document.querySelectorAll('#lang-select').forEach(s => s.value = lang);
  document.documentElement.lang = lang;
}

function applyTranslations() {
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS['en'];
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.dataset.i18n;
    if (t[key]) el.textContent = t[key];
  });
}

// Auto-apply on load
document.addEventListener('DOMContentLoaded', () => {
  const saved = localStorage.getItem('leafscan_lang') || 'en';
  document.querySelectorAll('#lang-select').forEach(s => s.value = saved);
  setLang(saved);
});
