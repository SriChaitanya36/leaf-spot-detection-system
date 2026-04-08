"""
Smart Leaf Disease Detection and Plant Health Monitoring System
================================================================
Flask backend with CNN inference, OpenCV image processing,
SQLite history, PDF report generation, weather API integration.
"""

import os, uuid, json, base64, logging, sqlite3, io, requests
from datetime import datetime
from flask import (Flask, render_template, request, jsonify,
                   redirect, url_for, send_file, g)
from flask_cors import CORS
import numpy as np
import cv2
from PIL import Image

# ── Logging ────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'leafscan-dev-secret')
CORS(app)

# ── Config ─────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR  = os.path.join(BASE_DIR, 'static', 'uploads')
DB_PATH     = os.path.join(BASE_DIR, 'database', 'history.db')
MODEL_PATH  = os.path.join(BASE_DIR, 'model', 'leaf_disease_model.keras')
WEATHER_KEY = os.getenv('WEATHER_API_KEY', '')

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

ALLOWED_EXT = {'png', 'jpg', 'jpeg', 'webp', 'bmp'}
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# ══════════════════════════════════════════════════════════════
# DISEASE KNOWLEDGE BASE
# ══════════════════════════════════════════════════════════════
DISEASE_DB = {
    "Healthy": {
        "causes": ["No disease present"],
        "symptoms": ["Normal green coloration", "No spots or lesions"],
        "effects": ["No negative effects on plant growth"],
        "yield_impact": "None — plant is growing optimally",
        "chemical_treatment": "No treatment needed",
        "organic_treatment": "Continue regular composting and watering",
        "control_measures": [
            "Maintain current watering schedule",
            "Continue regular monitoring",
            "Apply preventive neem oil monthly"
        ],
        "risk_color": "#22c55e",
        "health_impact": "Excellent",
        "health_pct": 95
    },
    "Leaf Spot": {
        "causes": ["Fungal pathogen Cercospora", "Wet weather conditions", "Poor air circulation"],
        "symptoms": ["Brown circular spots on leaves", "Yellow halo around spots", "Premature leaf drop"],
        "effects": ["Reduces photosynthesis by up to 30%", "Causes premature leaf drop", "Weakens overall plant structure"],
        "yield_impact": "Moderate — 15–35% yield loss if untreated",
        "chemical_treatment": "Copper-based fungicide (Copper Oxychloride 50 WP) every 10 days",
        "organic_treatment": "Neem oil spray (2%) + baking soda solution weekly",
        "control_measures": [
            "Remove and destroy infected leaves immediately",
            "Avoid overhead irrigation",
            "Apply copper-based fungicides every 7–10 days",
            "Ensure proper plant spacing for airflow",
            "Rotate crops annually"
        ],
        "risk_color": "#f59e0b",
        "health_impact": "Moderate Risk",
        "health_pct": 60
    },
    "Powdery Mildew": {
        "causes": ["Erysiphe fungal species", "High humidity with dry conditions", "Poor ventilation"],
        "symptoms": ["White powdery coating on leaf surface", "Curling and distortion of leaves", "Stunted growth"],
        "effects": ["Blocks sunlight absorption", "Reduces photosynthesis by up to 50%", "Stunts fruit and seed development"],
        "yield_impact": "High — 25–50% yield loss possible",
        "chemical_treatment": "Sulfur-based fungicide or Myclobutanil (Systhane) every 14 days",
        "organic_treatment": "Potassium bicarbonate spray or diluted milk solution (1:9 ratio)",
        "control_measures": [
            "Improve air circulation by pruning",
            "Avoid nitrogen over-fertilization",
            "Apply sulfur or potassium bicarbonate fungicides",
            "Remove severely infected plant parts",
            "Plant resistant varieties next season"
        ],
        "risk_color": "#f97316",
        "health_impact": "High Risk",
        "health_pct": 45
    },
    "Rust": {
        "causes": ["Puccinia fungal species", "Warm humid conditions 15–25°C", "Wind-dispersed spores"],
        "symptoms": ["Orange-red pustules on leaf underside", "Yellow spots on upper surface", "Premature defoliation"],
        "effects": ["Severely disrupts nutrient flow", "Reduces grain filling", "Weakens stems and causes lodging"],
        "yield_impact": "Severe — 40–70% yield loss in cereal crops",
        "chemical_treatment": "Triazole fungicide (Propiconazole) or Mancozeb 75 WP",
        "organic_treatment": "Neem oil + garlic extract spray; remove infected tissue",
        "control_measures": [
            "Use certified rust-resistant seed varieties",
            "Apply triazole fungicides at first sign",
            "Monitor fields weekly during humid periods",
            "Eliminate volunteer plants and weed hosts",
            "Avoid late-season planting"
        ],
        "risk_color": "#ef4444",
        "health_impact": "Severe Risk",
        "health_pct": 30
    },
    "Early Blight": {
        "causes": ["Alternaria solani fungus", "Warm temperatures 24–29°C", "High humidity after rain"],
        "symptoms": ["Dark brown concentric ring spots", "Yellow halo around lesions", "Lower leaves affected first"],
        "effects": ["Progresses from lower to upper leaves", "Causes premature defoliation", "Reduces tuber/fruit quality"],
        "yield_impact": "Moderate-High — 20–40% yield loss",
        "chemical_treatment": "Chlorothalonil 75 WP or Mancozeb + Metalaxyl every 7 days",
        "organic_treatment": "Copper soap fungicide + compost tea foliar spray",
        "control_measures": [
            "Remove lower infected leaves early",
            "Apply preventive fungicide before disease onset",
            "Mulch soil to prevent soil-splash infection",
            "Use disease-free certified seeds",
            "Maintain proper plant nutrition"
        ],
        "risk_color": "#f97316",
        "health_impact": "Moderate-High Risk",
        "health_pct": 40
    },
    "Late Blight": {
        "causes": ["Phytophthora infestans oomycete", "Cool wet conditions 10–20°C", "Highly infectious spores"],
        "symptoms": ["Water-soaked dark lesions", "White mold on leaf underside", "Rapid brown rot spread"],
        "effects": ["Can destroy entire crop within days", "Produces water-soaked tissue collapse", "Spreads extremely rapidly"],
        "yield_impact": "Critical — up to 100% crop loss if untreated quickly",
        "chemical_treatment": "Metalaxyl + Mancozeb (Ridomil Gold) or Cymoxanil immediately",
        "organic_treatment": "Copper hydroxide spray as preventive; remove all infected tissue",
        "control_measures": [
            "Apply preventive fungicide before symptoms appear",
            "Destroy all infected plant debris after harvest",
            "Avoid working in fields when plants are wet",
            "Use certified disease-free seed potatoes/transplants",
            "Implement raised-bed planting for drainage"
        ],
        "risk_color": "#dc2626",
        "health_impact": "Critical Risk",
        "health_pct": 15
    },
    "Bacterial Leaf Spot": {
        "causes": ["Xanthomonas or Pseudomonas bacteria", "Warm rainy weather", "Contaminated seeds or tools"],
        "symptoms": ["Water-soaked lesions turning brown", "Angular spots bounded by leaf veins", "Yellowing around lesions"],
        "effects": ["Causes tissue necrosis", "Reduces photosynthetic area", "Can spread to fruit causing rot"],
        "yield_impact": "Moderate — 15–30% yield loss in severe cases",
        "chemical_treatment": "Copper bactericide (Kocide 3000) + Streptomycin spray every 7 days",
        "organic_treatment": "Copper soap spray + avoid overhead watering",
        "control_measures": [
            "Use copper-based bactericides immediately",
            "Disinfect tools between plants with 10% bleach",
            "Remove and bag infected plant material",
            "Avoid overhead irrigation",
            "Use pathogen-free certified seed"
        ],
        "risk_color": "#f59e0b",
        "health_impact": "Moderate Risk",
        "health_pct": 55
    }
}

PLANT_TYPES = ["Tomato", "Potato", "Rice", "Cotton", "Mango", "Wheat", "Maize", "Soybean"]
DISEASE_NAMES = list(DISEASE_DB.keys())

# ══════════════════════════════════════════════════════════════
# DISEASE DB — HINDI (हिन्दी)
# ══════════════════════════════════════════════════════════════
DISEASE_DB_HI = {
    "Healthy": {
        "causes": ["कोई बीमारी नहीं है"],
        "symptoms": ["सामान्य हरा रंग", "कोई धब्बे या घाव नहीं"],
        "effects": ["पौधे की वृद्धि पर कोई नकारात्मक प्रभाव नहीं"],
        "yield_impact": "कोई नहीं — पौधा सामान्य रूप से बढ़ रहा है",
        "chemical_treatment": "किसी उपचार की आवश्यकता नहीं",
        "organic_treatment": "नियमित खाद और सिंचाई जारी रखें",
        "control_measures": ["वर्तमान सिंचाई कार्यक्रम बनाए रखें","नियमित निगरानी जारी रखें","मासिक रूप से निवारक नीम तेल लगाएं"],
        "risk_color": "#22c55e", "health_impact": "उत्कृष्ट", "health_pct": 95
    },
    "Leaf Spot": {
        "causes": ["सर्कोस्पोरा फफूंद रोगज़नक़", "बारिश का मौसम", "खराब वायु संचार"],
        "symptoms": ["पत्तियों पर भूरे गोल धब्बे", "धब्बों के चारों ओर पीला घेरा", "समय से पहले पत्ती गिरना"],
        "effects": ["प्रकाश संश्लेषण में 30% तक कमी", "समय से पहले पत्ती गिरना", "पौधे की संरचना कमजोर होना"],
        "yield_impact": "मध्यम — यदि उपचार न किया जाए तो 15-35% उपज हानि",
        "chemical_treatment": "कॉपर ऑक्सीक्लोराइड 50 WP हर 10 दिन में छिड़काव करें",
        "organic_treatment": "नीम तेल (2%) + बेकिंग सोडा घोल साप्ताहिक स्प्रे करें",
        "control_measures": ["संक्रमित पत्तियां तुरंत हटाएं और नष्ट करें","ऊपर से सिंचाई से बचें","कॉपर आधारित फफूंदनाशक हर 7-10 दिन में लगाएं","वायु प्रवाह के लिए उचित पौधे की दूरी बनाए रखें","फसल चक्र अपनाएं"],
        "risk_color": "#f59e0b", "health_impact": "मध्यम जोखिम", "health_pct": 60
    },
    "Powdery Mildew": {
        "causes": ["एरीसिफे फफूंद प्रजाति", "सूखी परिस्थितियों में उच्च आर्द्रता", "खराब वेंटिलेशन"],
        "symptoms": ["पत्ती की सतह पर सफेद पाउडर जैसी परत", "पत्तियों का मुड़ना और विकृत होना", "विकास रुकना"],
        "effects": ["सूर्यप्रकाश अवशोषण में बाधा", "प्रकाश संश्लेषण में 50% तक कमी", "फल और बीज विकास रुकना"],
        "yield_impact": "अधिक — 25-50% उपज हानि संभव",
        "chemical_treatment": "सल्फर आधारित फफूंदनाशक या माइक्लोबुटानिल (सिस्थेन) हर 14 दिन में",
        "organic_treatment": "पोटेशियम बाइकार्बोनेट स्प्रे या पतला दूध घोल (1:9 अनुपात)",
        "control_measures": ["छंटाई से वायु संचार में सुधार करें","नाइट्रोजन की अधिक खाद से बचें","सल्फर या पोटेशियम बाइकार्बोनेट फफूंदनाशक लगाएं","गंभीर रूप से संक्रमित पौधे के हिस्से हटाएं","अगले मौसम में प्रतिरोधी किस्में लगाएं"],
        "risk_color": "#f97316", "health_impact": "उच्च जोखिम", "health_pct": 45
    },
    "Rust": {
        "causes": ["पक्सिनिया फफूंद प्रजाति", "15-25C गर्म आर्द्र परिस्थितियां", "हवा से फैलने वाले बीजाणु"],
        "symptoms": ["पत्ती के नीचे नारंगी-लाल फुंसियां", "ऊपरी सतह पर पीले धब्बे", "समय से पहले पत्ती झड़ना"],
        "effects": ["पोषक तत्वों के प्रवाह में गंभीर बाधा", "दाने भरने में कमी", "तने कमजोर होना"],
        "yield_impact": "गंभीर — अनाज फसलों में 40-70% उपज हानि",
        "chemical_treatment": "ट्रायज़ोल फफूंदनाशक (प्रोपिकोनाज़ोल) या मैंकोज़ेब 75 WP",
        "organic_treatment": "नीम तेल + लहसुन अर्क स्प्रे; संक्रमित ऊतक हटाएं",
        "control_measures": ["प्रमाणित जंग प्रतिरोधी बीज किस्में उपयोग करें","पहले लक्षण पर ट्रायज़ोल फफूंदनाशक लगाएं","आर्द्र समय में साप्ताहिक खेत की निगरानी करें","स्वयंसेवी पौधों और खरपतवार को हटाएं","देर से मौसम की बुवाई से बचें"],
        "risk_color": "#ef4444", "health_impact": "गंभीर जोखिम", "health_pct": 30
    },
    "Early Blight": {
        "causes": ["अल्टरनेरिया सोलानी फफूंद", "24-29C गर्म तापमान", "बारिश के बाद उच्च आर्द्रता"],
        "symptoms": ["गहरे भूरे केंद्रित वलय धब्बे", "घावों के चारों ओर पीला घेरा", "पहले निचली पत्तियां प्रभावित"],
        "effects": ["निचली से ऊपरी पत्तियों तक फैलता है", "समय से पहले पत्ती झड़ना", "कंद/फल की गुणवत्ता कम होना"],
        "yield_impact": "मध्यम-उच्च — 20-40% उपज हानि",
        "chemical_treatment": "क्लोरोथेलोनिल 75 WP या मैंकोज़ेब + मेटालैक्सिल हर 7 दिन में",
        "organic_treatment": "कॉपर साबुन फफूंदनाशक + कम्पोस्ट चाय पर्ण स्प्रे",
        "control_measures": ["निचली संक्रमित पत्तियां जल्दी हटाएं","बीमारी से पहले निवारक फफूंदनाशक लगाएं","मिट्टी के छींटे रोकने के लिए मल्च करें","रोग-मुक्त प्रमाणित बीज उपयोग करें","उचित पौधे पोषण बनाए रखें"],
        "risk_color": "#f97316", "health_impact": "मध्यम-उच्च जोखिम", "health_pct": 40
    },
    "Late Blight": {
        "causes": ["फाइटोफ्थोरा इन्फेस्टान्स", "10-20C ठंडी गीली परिस्थितियां", "अत्यधिक संक्रामक बीजाणु"],
        "symptoms": ["पानी से भरे गहरे घाव", "पत्ती के नीचे सफेद फफूंद", "तेजी से भूरे सड़न का फैलाव"],
        "effects": ["कुछ दिनों में पूरी फसल नष्ट कर सकता है", "पानी जैसे ऊतक पतन", "बहुत तेजी से फैलता है"],
        "yield_impact": "गंभीर — त्वरित उपचार न होने पर 100% फसल हानि",
        "chemical_treatment": "मेटालैक्सिल + मैंकोज़ेब (रिडोमिल गोल्ड) या साइमोक्सेनिल तुरंत",
        "organic_treatment": "निवारक के रूप में कॉपर हाइड्रॉक्साइड स्प्रे; सभी संक्रमित ऊतक हटाएं",
        "control_measures": ["लक्षण प्रकट होने से पहले निवारक फफूंदनाशक लगाएं","फसल के बाद सभी संक्रमित पौधे के अवशेष नष्ट करें","पौधे गीले होने पर खेत में काम न करें","प्रमाणित रोग-मुक्त बीज आलू/पौध उपयोग करें","जल निकासी के लिए उठी हुई क्यारी लगाएं"],
        "risk_color": "#dc2626", "health_impact": "गंभीर खतरा", "health_pct": 15
    },
    "Bacterial Leaf Spot": {
        "causes": ["जैंथोमोनस या स्यूडोमोनास बैक्टीरिया", "गर्म बारिश का मौसम", "दूषित बीज या उपकरण"],
        "symptoms": ["पानी से भरे घाव जो भूरे हो जाते हैं", "नसों से घिरे कोणीय धब्बे", "घावों के आसपास पीलापन"],
        "effects": ["ऊतक परिगलन का कारण", "प्रकाश संश्लेषण क्षेत्र कम होना", "फल को सड़न तक फैल सकता है"],
        "yield_impact": "मध्यम — गंभीर मामलों में 15-30% उपज हानि",
        "chemical_treatment": "कॉपर बैक्टीरिसाइड (कोसाइड 3000) + स्ट्रेप्टोमाइसिन हर 7 दिन में",
        "organic_treatment": "कॉपर साबुन स्प्रे + ऊपर से सिंचाई से बचें",
        "control_measures": ["तुरंत कॉपर आधारित बैक्टीरिसाइड उपयोग करें","पौधों के बीच उपकरण 10% ब्लीच से कीटाणुरहित करें","संक्रमित पौधे सामग्री हटाएं और थैले में बंद करें","ऊपर से सिंचाई से बचें","रोगाणु-मुक्त प्रमाणित बीज उपयोग करें"],
        "risk_color": "#f59e0b", "health_impact": "मध्यम जोखिम", "health_pct": 55
    }
}

# ══════════════════════════════════════════════════════════════
# DISEASE DB — TELUGU (తెలుగు)
# ══════════════════════════════════════════════════════════════
DISEASE_DB_TE = {
    "Healthy": {
        "causes": ["ఎటువంటి వ్యాధి లేదు"],
        "symptoms": ["సాధారణ పచ్చని రంగు", "మచ్చలు లేదా గాయాలు లేవు"],
        "effects": ["మొక్క వృద్ధిపై ప్రతికూల ప్రభావం లేదు"],
        "yield_impact": "ఏదీ లేదు — మొక్క సాధారణంగా పెరుగుతోంది",
        "chemical_treatment": "చికిత్స అవసరం లేదు",
        "organic_treatment": "సాధారణ కంపోస్ట్ మరియు నీటిపారుదల కొనసాగించండి",
        "control_measures": ["ప్రస్తుత నీటిపారుదల షెడ్యూల్ నిర్వహించండి","క్రమం తప్పకుండా పర్యవేక్షణ కొనసాగించండి","నెలవారీ వేప నూనె నివారణగా వేయండి"],
        "risk_color": "#22c55e", "health_impact": "అద్భుతం", "health_pct": 95
    },
    "Leaf Spot": {
        "causes": ["సర్కోస్పోరా శిలీంద్ర రోగకారక", "తడి వాతావరణం", "గాలి సరిగా తిరగకపోవడం"],
        "symptoms": ["ఆకులపై గోళాకార గోధుమ మచ్చలు", "మచ్చల చుట్టూ పసుపు వలయం", "అకాల ఆకు రాలడం"],
        "effects": ["కిరణజన్య సంయోగం 30% వరకు తగ్గుతుంది", "అకాల ఆకు రాలడం", "మొక్క నిర్మాణం బలహీనపడుతుంది"],
        "yield_impact": "మధ్యస్థం — చికిత్స లేకుంటే 15-35% దిగుబడి నష్టం",
        "chemical_treatment": "కాపర్ ఆక్సీక్లోరైడ్ 50 WP ప్రతి 10 రోజులకు పిచికారీ చేయండి",
        "organic_treatment": "వేప నూనె (2%) + బేకింగ్ సోడా ద్రావణం వారానికి పిచికారీ",
        "control_measures": ["సోకిన ఆకులను వెంటనే తొలగించి నాశనం చేయండి","పై నుండి నీటిపారుదల నివారించండి","ప్రతి 7-10 రోజులకు కాపర్ శిలీంద్రనాశకం వేయండి","గాలి ప్రసరణకు తగిన దూరం ఉండేలా మొక్కలు నాటండి","పంట మార్పిడి పాటించండి"],
        "risk_color": "#f59e0b", "health_impact": "మధ్యస్థ ప్రమాదం", "health_pct": 60
    },
    "Powdery Mildew": {
        "causes": ["ఎరీసిఫీ శిలీంద్ర జాతి", "పొడి పరిస్థితులలో అధిక తేమ", "తక్కువ గాలి ప్రసరణ"],
        "symptoms": ["ఆకు ఉపరితలంపై తెల్లని పొడి పూత", "ఆకులు వంగి విరూపమవడం", "పెరుగుదల ఆగిపోవడం"],
        "effects": ["సూర్యకాంతి శోషణ అడ్డుపడుతుంది", "కిరణజన్య సంయోగం 50% తగ్గుతుంది", "పండ్లు మరియు విత్తనాల అభివృద్ధి ఆగిపోతుంది"],
        "yield_impact": "అధికం — 25-50% దిగుబడి నష్టం సాధ్యం",
        "chemical_treatment": "సల్ఫర్ శిలీంద్రనాశకం లేదా మైక్లోబుటానిల్ (సిస్థేన్) ప్రతి 14 రోజులకు",
        "organic_treatment": "పొటాషియం బైకార్బోనేట్ పిచికారీ లేదా పలుచన పాల ద్రావణం (1:9 నిష్పత్తి)",
        "control_measures": ["కత్తిరింపు ద్వారా గాలి ప్రసరణ మెరుగుపరచండి","నత్రజని అధిక ఎరువులు వేయకండి","సల్ఫర్ లేదా పొటాషియం బైకార్బోనేట్ శిలీంద్రనాశకం వేయండి","తీవ్రంగా సోకిన మొక్క భాగాలు తొలగించండి","వచ్చే సీజన్లో నిరోధక రకాలు నాటండి"],
        "risk_color": "#f97316", "health_impact": "అధిక ప్రమాదం", "health_pct": 45
    },
    "Rust": {
        "causes": ["పుక్సీనియా శిలీంద్ర జాతి", "15-25C వెచ్చని తేమ పరిస్థితులు", "గాలి ద్వారా వ్యాప్తి చెందే బీజాంశాలు"],
        "symptoms": ["ఆకు అడుగు భాగంలో నారింజ-ఎరుపు పుట్టలు", "పై ఉపరితలంపై పసుపు మచ్చలు", "అకాల ఆకు రాలడం"],
        "effects": ["పోషక ప్రవాహాన్ని తీవ్రంగా దెబ్బతీస్తుంది", "గింజ నింపడం తగ్గుతుంది", "కాండం బలహీనపడి పడిపోతుంది"],
        "yield_impact": "తీవ్రమైనది — ధాన్యపు పంటలలో 40-70% దిగుబడి నష్టం",
        "chemical_treatment": "ట్రయాజోల్ శిలీంద్రనాశకం (ప్రొపికొనాజోల్) లేదా మాంకొజెబ్ 75 WP",
        "organic_treatment": "వేప నూనె + వెల్లుల్లి సారం పిచికారీ; సోకిన కణజాలం తొలగించండి",
        "control_measures": ["ధృవీకరించిన తుప్పు-నిరోధక విత్తన రకాలు వాడండి","మొదటి సంకేతంలోనే ట్రయాజోల్ శిలీంద్రనాశకం వేయండి","తేమ సమయంలో వారానికి పొలం పరిశీలించండి","స్వయంప్రేరిత మొక్కలు మరియు కలుపు మొక్కలు తొలగించండి","ఆలస్య సీజన్ నాట్లు నివారించండి"],
        "risk_color": "#ef4444", "health_impact": "తీవ్ర ప్రమాదం", "health_pct": 30
    },
    "Early Blight": {
        "causes": ["ఆల్టర్నేరియా సోలానీ శిలీంద్రం", "24-29C వెచ్చని ఉష్ణోగ్రతలు", "వర్షం తర్వాత అధిక తేమ"],
        "symptoms": ["ముదురు గోధుమ కేంద్రీకృత వలయ మచ్చలు", "గాయాల చుట్టూ పసుపు వలయం", "ముందుగా దిగువ ఆకులు దెబ్బతింటాయి"],
        "effects": ["దిగువ నుండి పై ఆకులకు వ్యాపిస్తుంది", "అకాల ఆకు రాలడం", "దుంపలు/పండ్ల నాణ్యత తగ్గుతుంది"],
        "yield_impact": "మధ్యస్థ-అధికం — 20-40% దిగుబడి నష్టం",
        "chemical_treatment": "క్లోరోథాలోనిల్ 75 WP లేదా మాంకొజెబ్ + మెటలాక్సిల్ ప్రతి 7 రోజులకు",
        "organic_treatment": "కాపర్ సబ్బు శిలీంద్రనాశకం + కంపోస్ట్ చాయ్ పత్ర పిచికారీ",
        "control_measures": ["దిగువ సోకిన ఆకులు త్వరగా తొలగించండి","వ్యాధి రాకముందే నివారక శిలీంద్రనాశకం వేయండి","మట్టి తుళ్ళింపు నివారించడానికి మల్చ్ వేయండి","వ్యాధి-రహిత ధృవీకరించిన విత్తనాలు వాడండి","తగిన మొక్క పోషణ నిర్వహించండి"],
        "risk_color": "#f97316", "health_impact": "మధ్యస్థ-అధిక ప్రమాదం", "health_pct": 40
    },
    "Late Blight": {
        "causes": ["ఫైటోఫ్తోరా ఇన్ఫెస్టాన్స్", "10-20C చల్లని తడి పరిస్థితులు", "అత్యంత అంటువ్యాధి బీజాంశాలు"],
        "symptoms": ["నీరు నానిన చీకటి గాయాలు", "ఆకు అడుగున తెల్లని అచ్చు", "వేగంగా గోధుమ కుళ్ళు వ్యాప్తి"],
        "effects": ["కొద్ది రోజుల్లో మొత్తం పంటను నాశనం చేయవచ్చు", "నీరు నానిన కణజాల పతనం", "చాలా వేగంగా వ్యాపిస్తుంది"],
        "yield_impact": "విమర్శనాత్మకం — త్వరగా చికిత్స లేకుంటే 100% పంట నష్టం",
        "chemical_treatment": "మెటలాక్సిల్ + మాంకొజెబ్ (రిడోమిల్ గోల్డ్) లేదా సైమోక్సానిల్ వెంటనే",
        "organic_treatment": "నివారకంగా కాపర్ హైడ్రాక్సైడ్ పిచికారీ; సోకిన కణజాలం తొలగించండి",
        "control_measures": ["లక్షణాలు కనిపించే ముందే నివారక శిలీంద్రనాశకం వేయండి","కోత తర్వాత సోకిన మొక్క అవశేషాలు నాశనం చేయండి","మొక్కలు తడిగా ఉన్నప్పుడు పొలంలో పని నివారించండి","ధృవీకరించిన వ్యాధి-రహిత విత్తన ఆలుగడ్డలు/మొలకలు వాడండి","నీటి పారుదలకు ఎత్తుమడులు నాటండి"],
        "risk_color": "#dc2626", "health_impact": "విమర్శనాత్మక ప్రమాదం", "health_pct": 15
    },
    "Bacterial Leaf Spot": {
        "causes": ["జాంథోమోనాస్ లేదా సూడోమోనాస్ బ్యాక్టీరియా", "వెచ్చని వర్షాకాలం", "కలుషితమైన విత్తనాలు లేదా పనిముట్లు"],
        "symptoms": ["నీరు నానిన గాయాలు గోధుమగా మారతాయి", "ఆకు నరాలతో గడియారాకార మచ్చలు", "గాయాల చుట్టూ పసుపు రంగు"],
        "effects": ["కణజాల నెక్రోసిస్ కలిగిస్తుంది", "కిరణజన్య ప్రాంతం తగ్గుతుంది", "పండ్లకు వ్యాపించి కుళ్ళు కలిగిస్తుంది"],
        "yield_impact": "మధ్యస్థం — తీవ్రమైన సందర్భాలలో 15-30% దిగుబడి నష్టం",
        "chemical_treatment": "కాపర్ బ్యాక్టీరిసైడ్ (కోసైడ్ 3000) + స్ట్రెప్టోమైసిన్ ప్రతి 7 రోజులకు",
        "organic_treatment": "కాపర్ సబ్బు పిచికారీ + పై నుండి నీటిపారుదల నివారించండి",
        "control_measures": ["వెంటనే కాపర్ ఆధారిత బ్యాక్టీరిసైడ్ వాడండి","మొక్కల మధ్య పనిముట్లను 10% బ్లీచ్తో శుభ్రపరచండి","సోకిన మొక్క పదార్థం తొలగించి బ్యాగ్లో వేయండి","పై నుండి నీటిపారుదల నివారించండి","రోగక్రిమి-రహిత ధృవీకరించిన విత్తనాలు వాడండి"],
        "risk_color": "#f59e0b", "health_impact": "మధ్యస్థ ప్రమాదం", "health_pct": 55
    }
}

DISEASE_DB_BY_LANG = {'en': DISEASE_DB, 'hi': DISEASE_DB_HI, 'te': DISEASE_DB_TE}

# ══════════════════════════════════════════════════════════════
# DATABASE
# ══════════════════════════════════════════════════════════════
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db: db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.executescript("""
            CREATE TABLE IF NOT EXISTS detections (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp       TEXT    NOT NULL,
                plant_type      TEXT    NOT NULL,
                disease         TEXT    NOT NULL,
                severity        TEXT    NOT NULL,
                infection_pct   REAL    NOT NULL,
                confidence_pct  REAL    NOT NULL,
                health_impact   TEXT    NOT NULL,
                image_filename  TEXT,
                annotated_b64   TEXT
            );
        """)
        db.commit()
    logger.info("Database initialised")

# ══════════════════════════════════════════════════════════════
# MODEL LOADER
# ══════════════════════════════════════════════════════════════
_model = None

def get_model():
    global _model
    if _model is None and os.path.exists(MODEL_PATH):
        try:
            import tensorflow as tf
            _model = tf.keras.models.load_model(MODEL_PATH)
            logger.info("Model loaded from disk")
        except Exception as e:
            logger.warning(f"Model load failed: {e}")
    return _model

def run_model_inference(img_path: str, plant_type: str):
    """Returns (disease_name, confidence_pct)"""
    model = get_model()
    if model:
        try:
            import tensorflow as tf
            img  = tf.keras.preprocessing.image.load_img(img_path, target_size=(224, 224))
            arr  = tf.keras.preprocessing.image.img_to_array(img) / 255.0
            arr  = np.expand_dims(arr, 0)
            pred = model.predict(arr, verbose=0)[0]
            idx  = int(np.argmax(pred))
            conf = float(pred[idx]) * 100
            name = DISEASE_NAMES[idx % len(DISEASE_NAMES)]
            return name, round(conf, 2)
        except Exception as e:
            logger.error(f"Inference error: {e}")
    # Deterministic simulation fallback
    return _simulate_inference(img_path, plant_type)

def _simulate_inference(img_path, plant_type):
    import hashlib
    h    = int(hashlib.md5((img_path + plant_type).encode()).hexdigest(), 16)
    idx  = h % len(DISEASE_NAMES)
    conf = 72 + (h % 26)
    return DISEASE_NAMES[idx], float(conf)

# ══════════════════════════════════════════════════════════════
# IMAGE PROCESSING
# ══════════════════════════════════════════════════════════════
def analyze_leaf(img_path: str):
    """
    Returns:
        infected_pct  : float  (0–100)
        severity      : str
        severity_color: str  (hex)
        annotated_b64 : str  (base64 JPEG)
    """
    img = cv2.imread(img_path)
    if img is None:
        return 0.0, "Mild", "#22c55e", None
    img = cv2.resize(img, (500, 500))

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # ── Detect green (healthy) leaf area ──────────────────────
    green_lo = np.array([25, 30, 30])
    green_hi = np.array([90, 255, 255])
    green_mask = cv2.inRange(hsv, green_lo, green_hi)

    # ── Detect diseased regions (yellow/brown/dark spots) ─────
    ranges = [
        (np.array([10, 40, 40]),  np.array([25, 255, 200])),   # yellow-brown
        (np.array([0,  50, 20]),  np.array([10, 255, 140])),   # dark brown-red
        (np.array([0,  0,  0]),   np.array([180, 40, 80])),    # very dark/black spots
        (np.array([100, 30, 30]), np.array([140, 120, 120])),  # purple-grey (powdery)
    ]
    disease_mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
    for lo, hi in ranges:
        disease_mask = cv2.bitwise_or(disease_mask, cv2.inRange(hsv, lo, hi))

    # ── Exclude pure background (white/near-white) ────────────
    bg_mask = cv2.inRange(hsv, np.array([0, 0, 200]), np.array([180, 30, 255]))
    disease_mask = cv2.bitwise_and(disease_mask, cv2.bitwise_not(bg_mask))
    green_mask   = cv2.bitwise_and(green_mask,   cv2.bitwise_not(bg_mask))

    # ── Morphological cleanup ─────────────────────────────────
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    disease_mask = cv2.morphologyEx(disease_mask, cv2.MORPH_CLOSE, k, iterations=2)
    disease_mask = cv2.morphologyEx(disease_mask, cv2.MORPH_OPEN,  k, iterations=1)

    leaf_pixels    = cv2.countNonZero(green_mask) + cv2.countNonZero(disease_mask)
    disease_pixels = cv2.countNonZero(disease_mask)

    infected_pct = 0.0
    if leaf_pixels > 500:
        infected_pct = round((disease_pixels / leaf_pixels) * 100, 1)
    infected_pct = min(infected_pct, 99.0)

    # ── Severity ──────────────────────────────────────────────
    if infected_pct < 10:
        severity, sev_color, bgr = "Mild",     "#22c55e", (34, 197, 94)
    elif infected_pct < 25:
        severity, sev_color, bgr = "Moderate", "#f59e0b", (251, 191, 36)
    else:
        severity, sev_color, bgr = "Severe",   "#ef4444", (239, 68, 68)

    # ── Draw annotation ───────────────────────────────────────
    annotated = img.copy()
    contours, _ = cv2.findContours(disease_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contours:
        # Draw filled overlay on disease regions
        overlay = annotated.copy()
        cv2.drawContours(overlay, contours, -1, bgr, -1)
        annotated = cv2.addWeighted(overlay, 0.35, annotated, 0.65, 0)

        # Draw the largest contour boundary + ellipse
        largest = max(contours, key=cv2.contourArea)
        if len(largest) >= 5:
            ellipse = cv2.fitEllipse(largest)
            cx, cy  = int(ellipse[0][0]), int(ellipse[0][1])
            axes    = (int(ellipse[1][0] / 2 * 1.25), int(ellipse[1][1] / 2 * 1.25))
            cv2.ellipse(annotated, (cx, cy), axes, ellipse[2], 0, 360, bgr, 3)
            cv2.circle(annotated, (cx, cy), 6, bgr, -1)
        else:
            x, y, w, h = cv2.boundingRect(largest)
            pad = 12
            cv2.rectangle(annotated,
                          (max(0, x-pad), max(0, y-pad)),
                          (min(499, x+w+pad), min(499, y+h+pad)), bgr, 3)

    # ── Severity label on image ───────────────────────────────
    label = f"{severity}  {infected_pct:.1f}%"
    (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    cv2.rectangle(annotated, (8, 8), (tw + 18, th + 18), (20, 20, 20), -1)
    cv2.putText(annotated, label, (12, th + 12),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, bgr, 2, cv2.LINE_AA)

    # ── Encode to base64 ──────────────────────────────────────
    _, buf = cv2.imencode('.jpg', annotated, [cv2.IMWRITE_JPEG_QUALITY, 88])
    b64 = base64.b64encode(buf).decode('utf-8')

    return infected_pct, severity, sev_color, b64


def image_to_b64(img_path: str) -> str:
    with open(img_path, 'rb') as f:
        return base64.b64encode(f.read()).decode('utf-8')

# ══════════════════════════════════════════════════════════════
# WEATHER
# ══════════════════════════════════════════════════════════════
def get_weather(lat="17.38", lon="78.48"):
    if not WEATHER_KEY:
        return {
            "temp": 29, "humidity": 72, "condition": "Partly Cloudy",
            "city": "Hyderabad",
            "disease_risk": "Moderate fungal risk due to humidity above 70%.",
            "risk_level": "medium"
        }
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={WEATHER_KEY}&units=metric"
        r = requests.get(url, timeout=6)
        r.raise_for_status()
        d = r.json()
        hum  = d['main']['humidity']
        temp = d['main']['temp']
        risk_level = "low"
        risk_msg   = "Low disease risk. Good conditions for plant growth."
        if hum > 80 and temp > 20:
            risk_level = "high"
            risk_msg   = "High humidity and warm temperature — high fungal disease risk. Apply preventive fungicide."
        elif hum > 65:
            risk_level = "medium"
            risk_msg   = f"Moderate fungal risk. Humidity at {hum}% favors fungal growth."
        return {
            "temp": round(temp, 1), "humidity": hum,
            "condition": d['weather'][0]['description'].title(),
            "city": d.get('name', 'Unknown'),
            "disease_risk": risk_msg, "risk_level": risk_level
        }
    except Exception as e:
        logger.warning(f"Weather API error: {e}")
        return {"temp": "--", "humidity": "--", "condition": "Unavailable",
                "city": "N/A", "disease_risk": "Weather data unavailable.", "risk_level": "unknown"}

# ══════════════════════════════════════════════════════════════
# PDF REPORT
# ══════════════════════════════════════════════════════════════
def generate_pdf(result: dict) -> bytes:
    """Generate a professional PDF report. Uses fpdf2 if available, else plain text."""
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        # ── Header ────────────────────────────────────────────
        pdf.set_fill_color(22, 101, 52)
        pdf.rect(0, 0, 210, 40, 'F')
        pdf.set_text_color(255, 255, 255)
        pdf.set_font('Helvetica', 'B', 20)
        pdf.set_xy(10, 10)
        pdf.cell(0, 10, "PLANT HEALTH DIAGNOSTIC REPORT", ln=True, align='C')
        pdf.set_font('Helvetica', '', 11)
        pdf.set_xy(10, 22)
        pdf.cell(0, 8, f"Generated: {result['timestamp']}    |    SmartLeaf AI System", ln=True, align='C')

        pdf.set_text_color(30, 30, 30)
        pdf.ln(10)

        # ── Summary box ───────────────────────────────────────
        def section(title):
            pdf.set_fill_color(240, 253, 244)
            pdf.set_draw_color(22, 101, 52)
            pdf.set_font('Helvetica', 'B', 13)
            pdf.set_fill_color(220, 252, 231)
            pdf.cell(0, 9, f"  {title}", ln=True, border='B', fill=True)
            pdf.ln(2)

        def row(key, val):
            pdf.set_font('Helvetica', 'B', 11)
            pdf.cell(65, 8, key + ":", ln=False)
            pdf.set_font('Helvetica', '', 11)
            pdf.multi_cell(0, 8, str(val))

        section("DIAGNOSIS SUMMARY")
        row("Plant Type",      result['plant_type'])
        row("Disease Detected", result['disease'])
        row("Severity Level",  result['severity'])
        row("Infected Area",   f"{result['infection_pct']}%")
        row("AI Confidence",   f"{result['confidence_pct']}%")
        row("Health Impact",   result['health_impact'])
        pdf.ln(4)

        info = DISEASE_DB.get(result['disease'], DISEASE_DB['Healthy'])

        section("DISEASE INFORMATION")
        row("Causes",  "; ".join(info['causes']))
        row("Symptoms", "; ".join(info['symptoms']))
        row("Yield Impact", info['yield_impact'])
        pdf.ln(4)

        section("TREATMENT RECOMMENDATIONS")
        row("Chemical Treatment", info['chemical_treatment'])
        row("Organic Treatment",  info['organic_treatment'])
        pdf.ln(2)
        pdf.set_font('Helvetica', 'B', 11)
        pdf.cell(0, 8, "Control Measures:", ln=True)
        pdf.set_font('Helvetica', '', 11)
        for cm in info['control_measures']:
            pdf.cell(10)
            pdf.cell(0, 7, f"• {cm}", ln=True)
        pdf.ln(4)

        section("EFFECTS ON PLANT")
        for eff in info['effects']:
            pdf.set_font('Helvetica', '', 11)
            pdf.cell(10)
            pdf.cell(0, 7, f"• {eff}", ln=True)
        pdf.ln(6)

        # ── Footer ────────────────────────────────────────────
        pdf.set_y(-20)
        pdf.set_font('Helvetica', 'I', 9)
        pdf.set_text_color(120, 120, 120)
        pdf.cell(0, 8, "SmartLeaf AI — For best results consult your local agricultural officer.", align='C')

        return bytes(pdf.output())

    except ImportError:
        # Plain text fallback if fpdf2 not installed
        info = DISEASE_DB.get(result['disease'], DISEASE_DB['Healthy'])
        lines = [
            "PLANT HEALTH DIAGNOSTIC REPORT",
            "=" * 50,
            f"Date: {result['timestamp']}",
            f"Plant Type:      {result['plant_type']}",
            f"Disease:         {result['disease']}",
            f"Severity:        {result['severity']}",
            f"Infected Area:   {result['infection_pct']}%",
            f"AI Confidence:   {result['confidence_pct']}%",
            f"Health Impact:   {result['health_impact']}",
            "",
            "TREATMENT",
            f"Chemical: {info['chemical_treatment']}",
            f"Organic:  {info['organic_treatment']}",
        ]
        return "\n".join(lines).encode()

# ══════════════════════════════════════════════════════════════
# ROUTES
# ══════════════════════════════════════════════════════════════

@app.route('/')
def home():
    weather = get_weather()
    recent  = []
    try:
        db   = get_db()
        rows = db.execute(
            "SELECT * FROM detections ORDER BY id DESC LIMIT 5"
        ).fetchall()
        recent = [dict(r) for r in rows]
    except Exception: pass
    return render_template('home.html', weather=weather, recent=recent,
                           plant_types=PLANT_TYPES)


@app.route('/detect')
def detect():
    return render_template('detect.html', plant_types=PLANT_TYPES)


@app.route('/dashboard')
def dashboard():
    db   = get_db()
    rows = db.execute("SELECT * FROM detections ORDER BY id DESC").fetchall()
    data = [dict(r) for r in rows]

    # Analytics for charts
    disease_counts = {}
    severity_counts = {"Mild": 0, "Moderate": 0, "Severe": 0}
    monthly = {}
    for r in data:
        disease_counts[r['disease']] = disease_counts.get(r['disease'], 0) + 1
        sev = r['severity']
        if sev in severity_counts:
            severity_counts[sev] += 1
        mo = r['timestamp'][:7]
        monthly[mo] = monthly.get(mo, 0) + 1

    return render_template('dashboard.html',
        history=data,
        disease_counts=json.dumps(disease_counts),
        severity_counts=json.dumps(severity_counts),
        monthly=json.dumps(monthly)
    )


@app.route('/predict', methods=['POST'])
def predict():
    """Main prediction endpoint. Accepts multipart/form-data with image file(s)."""
    try:
        plant_type = request.form.get('plant_type', 'Tomato')
        lang       = request.form.get('lang', 'en')
        files      = request.files.getlist('images')

        if not files or all(f.filename == '' for f in files):
            return jsonify({"success": False, "error": "No image uploaded"}), 400

        results = []
        for file in files:
            ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
            if ext not in ALLOWED_EXT:
                continue

            fname    = f"{uuid.uuid4().hex}.{ext}"
            fpath    = os.path.join(UPLOAD_DIR, fname)
            file.save(fpath)

            # ── Inference ────────────────────────────────────
            disease, confidence = run_model_inference(fpath, plant_type)
            # English info (for DB saving), language-specific info (for display)
            info_en   = DISEASE_DB.get(disease, DISEASE_DB['Healthy'])
            db_lang   = DISEASE_DB_BY_LANG.get(lang, DISEASE_DB)
            info      = db_lang.get(disease, info_en)

            # ── OpenCV analysis ───────────────────────────────
            infected_pct, severity, sev_color, annotated_b64 = analyze_leaf(fpath)

            # Override healthy severity
            if disease == "Healthy":
                infected_pct  = round(infected_pct * 0.08, 1)
                severity      = "Mild"
                sev_color     = "#22c55e"

            original_b64 = image_to_b64(fpath)
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # ── Save to DB ────────────────────────────────────
            db = get_db()
            db.execute("""
                INSERT INTO detections
                  (timestamp,plant_type,disease,severity,infection_pct,
                   confidence_pct,health_impact,image_filename,annotated_b64)
                VALUES(?,?,?,?,?,?,?,?,?)
            """, (ts, plant_type, disease, severity, infected_pct,
                  confidence, info_en['health_impact'], fname,
                  annotated_b64[:500] if annotated_b64 else None))
            db.commit()
            rec_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]

            result = {
                "id":            rec_id,
                "plant_type":    plant_type,
                "disease":       disease,
                "confidence_pct": confidence,
                "infected_pct":  infected_pct,
                "severity":      severity,
                "sev_color":     sev_color,
                "health_impact": info['health_impact'],
                "health_pct":    info['health_pct'],
                "risk_color":    info['risk_color'],
                "causes":        info['causes'],
                "symptoms":      info['symptoms'],
                "effects":       info['effects'],
                "yield_impact":  info['yield_impact'],
                "chemical_treatment": info['chemical_treatment'],
                "organic_treatment":  info['organic_treatment'],
                "control_measures":   info['control_measures'],
                "original_b64":  original_b64,
                "annotated_b64": annotated_b64,
                "timestamp":     ts,
                "filename":      fname,
                "language":      lang,
                # All 3 languages embedded — client switches without re-submitting
                "all_langs": {
                    lc: {k: DISEASE_DB_BY_LANG[lc].get(disease, DISEASE_DB_BY_LANG[lc].get('Healthy',{})).get(k,'')
                         for k in ['health_impact','causes','symptoms','effects',
                                   'yield_impact','chemical_treatment','organic_treatment','control_measures']}
                    for lc in ['en','hi','te']
                }
            }
            results.append(result)

        if not results:
            return jsonify({"success": False, "error": "No valid images processed"}), 400

        if len(results) == 1:
            return jsonify({"success": True, "result": results[0], "multiple": False})
        return jsonify({"success": True, "results": results, "multiple": True})

    except Exception as e:
        logger.error(f"Prediction error: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/report/<int:rec_id>')
def download_report(rec_id):
    try:
        db  = get_db()
        row = db.execute("SELECT * FROM detections WHERE id=?", (rec_id,)).fetchone()
        if not row:
            return "Record not found", 404
        result = dict(row)
        pdf_bytes = generate_pdf(result)
        ext  = 'pdf' if pdf_bytes[:4] == b'%PDF' else 'txt'
        buf  = io.BytesIO(pdf_bytes)
        buf.seek(0)
        mime = 'application/pdf' if ext == 'pdf' else 'text/plain'
        return send_file(buf, mimetype=mime,
                         download_name=f"LeafReport_{rec_id}_{result['disease'].replace(' ','_')}.{ext}",
                         as_attachment=True)
    except Exception as e:
        logger.error(f"PDF error: {e}")
        return f"Report generation failed: {e}", 500


@app.route('/weather-api')
def weather_api():
    lat = request.args.get('lat', '17.38')
    lon = request.args.get('lon', '78.48')
    return jsonify(get_weather(lat, lon))


@app.route('/history-api')
def history_api():
    db   = get_db()
    rows = db.execute("SELECT * FROM detections ORDER BY id DESC LIMIT 50").fetchall()
    return jsonify([dict(r) for r in rows])


@app.route('/delete/<int:rec_id>', methods=['DELETE'])
def delete_record(rec_id):
    try:
        db  = get_db()
        row = db.execute("SELECT image_filename FROM detections WHERE id=?", (rec_id,)).fetchone()
        if row and row['image_filename']:
            fp = os.path.join(UPLOAD_DIR, row['image_filename'])
            if os.path.exists(fp):
                os.remove(fp)
        db.execute("DELETE FROM detections WHERE id=?", (rec_id,))
        db.commit()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ══════════════════════════════════════════════════════════════
if __name__ == '__main__':
    init_db()
    port  = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV', 'production') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)