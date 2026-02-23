# Proactive Burnout Prevention System

A state-of-the-art intelligent scheduling assistant designed to predict and prevent employee burnout using the **Job Demands-Resources (JD-R)** model and machine learning.

## 🚀 Overview

The Proactive Burnout Prevention System analyzes user-provided schedules and psychological metrics to determine the risk of burnout. If the risk is elevated, the system automatically "burnout-proofs" the schedule by injecting personalized recovery interventions and physiological micro-breaks.

## ✨ Key Features

- **Predictive Analytics**: Utilizes a trained Random Forest model to calculate burnout risk scores.
- **JD-R Integration**: Processes real-world metrics (Workload, Social Support, WLB) for context-aware predictions.
- **Dynamic Optimization**: Automatically detects schedule gaps and injects preventive exercises.
- **Trend Visualization**: Tracks and visualizes 7-day burnout risk trends.
- **Adaptive Interventions**: Suggests specific actions (Physical, Social, Recovery) based on the primary risk driver.

## 🛠 Tech Stack

- **Frontend**: React.js (Vite), Axios for API communication.
- **Backend**: Python Flask, SQLite for persistence.
- **AI/ML**: Scikit-learn, Pandas, Joblib (Model Serialization).
- **Communication**: REST API with custom header validation for tunneling.

## 📂 Project Structure

```text
burnout-prevention-system/
├── backend/            # Flask API & ML Logic
│   ├── models/         # Trained .pkl models
│   ├── services/       # Scheduler & Optimization logic
│   ├── db.py           # Database operations
│   └── app.py          # API Endpoints
├── frontend/           # React Presentation Layer
│   ├── src/            # Components & Logic
│   └── App.jsx         # Main Application Entry
└── README.md
```

## ⚙️ Setup & Execution Instructions

Follow these steps to get the project running on your local system.

### 1. Prerequisites
- **Python 3.10+**
- **Node.js 18+**
- **npm** (comes with Node.js)

### 2. Backend Setup
1. Open a terminal and navigate to the `backend` directory:
   ```bash
   cd backend
   ```
2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the Flask server:
   ```bash
   python app.py
   ```
   *The server will run at `http://localhost:5000`.*

### 3. Frontend Setup
1. Open a **new** terminal and navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   *The application will be available at `http://localhost:5173` (or the port shown in your terminal).*

## 🌐 Demo Deployment

This project uses **Localtunnel** to expose the local environment for demonstrations.
- **Backend URL**: `https://full-queens-rule.loca.lt` (Example)
- **Security**: The frontend uses a `bypass-tunnel-reminder` header to ensure seamless programmatic API access through the tunnel proxy.

## 🧠 AI Intelligence

The system determines risk base on the **Job Demands-Resources model**. It evaluates:
- **Demands**: High workload intensity.
- **Resources**: Social support and Work-life balance.

When the predicted risk exceeds 40%, the **Optimization Engine** triggers a gap-detection algorithm to inject recovery blocks, transforming a stressful schedule into a sustainable one.
