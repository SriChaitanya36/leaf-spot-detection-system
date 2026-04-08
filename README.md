# 🌿 SmartLeaf AI — Plant Disease Detection System

A production-ready, AI-powered web application for detecting plant leaf diseases with real-time analysis, PDF reports, multilingual support, and detection history dashboard.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🤖 Multi-Disease Detection | 7 diseases including Rust, Blight, Powdery Mildew |
| 📊 Severity Analysis | OpenCV-based infected area calculation (Mild/Moderate/Severe) |
| 📷 Camera Capture | HTML5 getUserMedia — capture directly from device |
| 📁 Multi-Image Upload | Analyse multiple leaves simultaneously |
| 📄 PDF Report | Professional downloadable report with all details |
| 📈 Analytics Dashboard | Chart.js charts for disease/severity/monthly trends |
| 🗄️ Detection History | SQLite database with search and filter |
| 🌍 Multilingual | English, Hindi (हिन्दी), Telugu (తెలుగు) |
| ⛅ Weather Risk | Live weather-based disease risk warnings |
| 🖼️ Image Comparison | Side-by-side original vs annotated view |

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set environment variables (optional)
```bash
# Create .env file
WEATHER_API_KEY=your_openweathermap_key   # optional — mock data used without
FLASK_ENV=development
SECRET_KEY=your-secret-key
```

### 3. Place your trained model
```bash
# Copy your trained Keras model to:
model/leaf_disease_model.keras

# If no model is present, the app uses a deterministic simulation fallback.
# Model output shape: (1, N) where N = number of disease classes
# Class order should match DISEASE_NAMES in app.py
```

### 4. Run
```bash
python app.py
# → http://localhost:5000
```

---

## 📁 Project Structure

```
LeafDiseaseDetection/
├── app.py                      # Flask backend (all routes, ML, OpenCV, DB, PDF)
├── requirements.txt
├── README.md
├── model/
│   └── leaf_disease_model.keras   # Your trained CNN model
├── database/
│   └── history.db                 # SQLite (auto-created)
├── static/
│   ├── css/
│   │   └── main.css               # Full design system
│   ├── js/
│   │   ├── i18n.js                # EN/HI/TE translations
│   │   └── main.js                # Shared utilities
│   └── uploads/                   # Saved leaf images (auto-cleaned)
└── templates/
    ├── home.html                  # Landing page with weather + recent scans
    ├── detect.html                # Upload/camera + live result display
    └── dashboard.html             # Analytics + history table
```

---

## 🔌 API Endpoints

| Method | URL | Description |
|---|---|---|
| GET  | `/`              | Home page |
| GET  | `/detect`        | Scan page |
| GET  | `/dashboard`     | Analytics dashboard |
| POST | `/predict`       | Main prediction (multipart/form-data: images, plant_type) |
| GET  | `/report/<id>`   | Download PDF report |
| GET  | `/weather-api`   | Weather + disease risk JSON |
| GET  | `/history-api`   | All detections JSON |
| DELETE | `/delete/<id>` | Remove detection record |

---

## 🧠 Model Integration

The app loads `model/leaf_disease_model.keras`. If missing, a simulation fallback runs automatically (useful for development/demo).

**Expected model output**: 
- Shape: `(1, 7)` for 7 classes
- Classes in order: `Healthy, Leaf Spot, Powdery Mildew, Rust, Early Blight, Late Blight, Bacterial Leaf Spot`

**To train your model**: Use PlantVillage dataset with MobileNetV2 transfer learning (see `data/train_disease_model.py` from the FarmTech project).

---

## 🌍 Languages

Switch language using the dropdown in the top-right. Supported:
- **English** (default)
- **Hindi** (हिन्दी)  
- **Telugu** (తెలుగు)

Language preference is saved in localStorage.

---

## 📄 PDF Reports

Reports are generated using `fpdf2`. Each report includes:
- Plant type, disease, severity, infection %, confidence
- Causes, symptoms, effects on plant, yield impact
- Chemical and organic treatment recommendations
- Control measures

---

## 🚀 Production Deployment

```bash
# Install gunicorn
pip install gunicorn

# Run production server
gunicorn app:app --workers 2 --timeout 120 --bind 0.0.0.0:5000

# Or with Procfile (Render/Railway):
# web: gunicorn app:app --workers 2 --timeout 120 --bind 0.0.0.0:$PORT
```
