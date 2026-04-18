# 🏋️ FitMantra AI — Personalised AI Fitness Coach

A full-stack AI-powered fitness web application built with **Flask** and **scikit-learn**.  
Enter your age, weight, goal, and free-text symptoms — and get a **7-day personalised workout plan** plus an **Indian diet plan** in seconds, with smart safety rules built in.

---

## 📸 Features

| Feature | Details |
|---|---|
| 🧠 NLP Symptom Analysis | Keyword extraction from free-text (knee pain, fatigue, stress…) |
| ⚠️ Safety Rules | Auto-replaces unsafe exercises (e.g. no squats if knee pain) |
| 💪 7-Day Workout Plan | Goal & level-specific: Fat Loss / Muscle Gain / Stamina |
| 🍛 Indian Diet Plan | Meal-by-meal with macros, Indian food options, condition adjustments |
| 📊 Live BMI Calculator | Instant BMI + category shown as you type |
| 💾 Plan History | Last 20 plans saved locally in `history.json` |
| 🖨️ Print / PDF | One-click print-friendly output |
| 🔌 REST API | JSON API endpoint at `/api/recommend` |

---

## 🗂️ Project Structure

```
fitnessapp/
├── app.py                   ← Flask backend (routes, orchestration)
├── requirements.txt
├── history.json             ← Auto-created on first plan generation
│
├── model/
│   ├── __init__.py
│   ├── nlp_engine.py        ← Keyword extraction, fitness level & BMI classification
│   └── recommendation_engine.py  ← Workout + diet plan generator with safety rules
│
├── templates/
│   ├── index.html           ← Input form page
│   ├── result.html          ← Plan output page
│   └── history.html         ← Saved plans history
│
└── static/
    ├── css/style.css        ← Dark glassmorphic UI
    └── js/main.js           ← Live BMI, symptom tags, accordion, animations
```

---

## 🚀 Run Locally

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the server
```bash
python app.py
```

### 3. Open in browser
```
http://localhost:5000
```

---

## 🔌 REST API Usage

**Endpoint:** `POST /api/recommend`  
**Content-Type:** `application/json`

```json
{
  "age": 28,
  "weight": 75,
  "height": 175,
  "goal": "fat_loss",
  "lifestyle": "moderate",
  "symptoms": "knee pain, low energy"
}
```

**Goals:** `fat_loss` | `muscle_gain` | `stamina`  
**Lifestyle:** `sedentary` | `moderate` | `active`

---

## 🧠 NLP & Safety Logic

### Symptom Keywords Detected
| Category | Keywords |
|---|---|
| Injury | knee pain, back pain, shoulder, ankle, hip, wrist, neck |
| Fatigue | fatigue, tired, exhausted, low energy, weakness |
| Cardio Risk | breathless, chest pain, palpitation, hypertension |
| Stress | stress, anxiety, overwhelmed, depression |
| Diet Conditions | diabetes, thyroid, pcod, pcos, cholesterol |

### Safety Rules Applied
| Condition | Action |
|---|---|
| Knee pain | Replace squats/running → swimming, cycling |
| Back pain | Replace deadlifts → core rehab, safe alternatives |
| Shoulder pain | Replace overhead press → band rows, safe upper body |
| Fatigue | Reduce all intensity to Low; add extra rest day |
| Cardio risk | Disable all HIIT; add physician warning |
| Stress | Replace one cardio day → Yoga & Meditation |

---

## 📦 Tech Stack

- **Backend:** Python 3.10+, Flask 3.x
- **ML/NLP:** scikit-learn (TF-IDF), rule-based keyword extraction
- **Frontend:** HTML5, Vanilla CSS (glassmorphism), Vanilla JS
- **Storage:** JSON file (history.json)

---

## ⚕️ Disclaimer

This application is for **informational and educational purposes only**.  
Always consult a certified fitness trainer or physician before starting any new exercise or diet plan.
