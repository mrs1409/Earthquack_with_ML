# 🌍 SeismoAI – Predict Tomorrow's Earthquakes Today

> *"What if we could see the future of the Earth beneath our feet?"*

SeismoAI is an **AI-powered earthquake prediction system** that uses real seismic data to forecast potential earthquakes. It combines a stunning, interactive web experience with the power of deep learning.

---

## ✨ The Story

Earthquakes are one of nature's most unpredictable forces. But what if we could give people a *heads up*?

**SeismoAI** was born from this idea. By analyzing patterns in real earthquake data from around the world, we trained a smart AI (a type called **LSTM** – it's great at spotting patterns over time!) to make educated guesses about what might happen next.

---

## 🎬 What It Does

1.  **You pick a location** on the dashboard (anywhere in the world!).
2.  **We fetch live earthquake data** from that region (from the official USGS database).
3.  **Our AI analyzes the patterns** in recent seismic activity.
4.  **You get a prediction**:
    *   📊 **Expected Magnitude** – How strong could a quake be?
    *   🎯 **Risk Probability** – What's the chance of a significant event?

---

## �️ The Experience

The app isn't just smart – it looks *amazing*.

*   **Cinematic Landing Page**: A scroll-to-expand hero section with smooth animations.
*   **Glassmorphism UI**: Frosted glass effects, glowing cards, and a "space & earth" theme.
*   **Interactive Dashboard**: Charts, maps, and real-time data visualization.

---

## 🧠 How the AI Works (Simply Explained)

Think of our AI like a weather forecaster, but for the ground.

1.  **Learning from the Past**: We feed the AI 1 year of earthquake data from diverse regions (magnitudes, depths, locations).
2.  **Finding Patterns**: The AI learns: *"When earthquakes happen like THIS, what usually comes NEXT?"*
3.  **Making Predictions**: When you ask about a new location, the AI looks at the last 30 days there and predicts what might happen tomorrow.

We actually have **two AI models**:
*   🔢 **Model 1 (Regression)**: Predicts the *number* (magnitude).
*   ✅ **Model 2 (Classification)**: Predicts the *yes/no* (will there be a big one?).

---

## 🛠️ Tech Stack

| Part | Technology |
|---|---|
| **Frontend** | Next.js 16, React 19, Tailwind CSS, Framer Motion |
| **Backend** | Python, FastAPI |
| **AI/ML** | TensorFlow, Keras (LSTM Neural Networks) |
| **Data Source** | USGS Earthquake Catalog (Live API) |

---

## 🚀 How to Run It

### Step 1: Start the Brain (Backend)
```bash
# Go to the project folder
cd Achyuta

# Install Python libraries
pip install -r requirements.txt

# Start the API server
python api/main.py
```
*The AI server starts at http://localhost:8000*

### Step 2: Start the Face (Frontend)
```bash
# Go to the frontend folder
cd frontend

# Install packages
npm install

# Start the app
npm run dev
```
*Open your browser to http://localhost:3000*

---

## � Project Layout

```
Achyuta/
│
├── 🐍 api/             → The Python backend (FastAPI)
│   └── main.py         → The main server file
│
├── ⚛️ frontend/        → The Next.js website
│   ├── src/app/        → Pages (Landing, Dashboard)
│   └── public/         → Images & assets
│
├── 🧠 models/          → Saved AI models (.keras files)
├── 📊 data/            → Scripts to fetch earthquake data
├── 🏋️ training/        → Scripts to train the AI
│
└── 📜 requirements.txt → Python dependencies
```

---

## 🌟 Key Features

| Feature | Description |
|---|---|
| 🌐 **Global Coverage** | Predict for any location on Earth |
| 📡 **Live Data** | Fetches fresh data from USGS in real-time |
| 🤖 **Dual AI** | Two models for magnitude & probability |
| ✨ **Beautiful UI** | Glassmorphism, animations, dark theme |
| 📱 **Responsive** | Works on desktop and mobile |

---

## ⚠️ Disclaimer

> SeismoAI is an **educational/research project**. Earthquake prediction is extremely challenging, and no AI can reliably predict earthquakes. Never use this for critical safety decisions. Always follow official government and geological agency warnings.

---

## � Future Ideas

*   🗺️ Add an interactive world map
*   📲 Push notifications for high-risk areas
*   📈 Historical trend analysis
*   🌋 Expand to volcanic activity

---

Made with ❤️ for the **Achyuta Project**.
