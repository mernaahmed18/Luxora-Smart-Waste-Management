# 🌿 Luxora Smart Waste System

![Luxora Banner](https://img.shields.io/badge/Status-Active-brightgreen) ![Python Version](https://img.shields.io/badge/Python-3.8%2B-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-Framework-FF4B4B) ![Machine Learning](https://img.shields.io/badge/AI-Random%20Forest-orange)

Luxora is an advanced, AI-powered Smart Waste Management Dashboard designed to optimize city cleanliness, reduce waste collection costs, and encourage citizen recycling through a gamified reward system.

---

## ✨ Features

- **🔴 Live Monitoring:** Real-time tracking of bin fill levels across the city.
- **🗺️ Smart Map Integration:** Interactive geographical map (using Folium) showing live bin statuses.
- **🧠 AI Predictions:** Utilizes a Machine Learning model (Random Forest Regressor) to predict exactly how many hours remain before a bin reaches critical capacity.
- **📊 Advanced Analytics:** Interactive charts and data visualization using Plotly to analyze waste accumulation trends.
- **🚨 Automated Alert System:** Automatically dispatches Email and WhatsApp (Twilio) alerts to the administration when a bin exceeds 80% capacity.
- **🎁 Green Rewards System (QR):** Generates unique, time-sensitive QR codes that citizens can scan when recycling to earn leaderboard points.
- **📜 Audit Logging:** A tamper-proof backend log of all system events.
- **⚙️ Hardware Simulator:** A built-in background simulator that mimics real-world IoT ultrasonic sensors.

---

## 🛠️ Technology Stack

- **Frontend / UI:** [Streamlit](https://streamlit.io/)
- **Backend Logic:** Python
- **Machine Learning:** Scikit-Learn (RandomForestRegressor), Pandas, NumPy
- **Mapping:** Folium, Streamlit-Folium
- **Data Visualization:** Plotly Express
- **Notifications:** smtplib (Email), Twilio API (SMS/WhatsApp)
- **QR Generation:** qrcode, base64

---

## 🚀 How to Run Locally

### 1. Prerequisites
Ensure you have Python 3.8+ installed.

### 2. Install Dependencies
```bash
pip install streamlit pandas numpy scikit-learn plotly folium streamlit-folium qrcode twilio
```

### 3. Start the Simulator
The simulator generates mock IoT sensor data and handles automated emails. Keep it running in the background.
```bash
python simulator.py
```

### 4. Launch the Dashboard
Open a new terminal window and run the Streamlit app.
```bash
streamlit run dash.py
```

---

## 📁 Project Structure

- `dash.py`: The main Streamlit dashboard application.
- `simulator.py`: Background script mimicking IoT ultrasonic sensors.
- `ml_prediction.py`: Machine Learning pipeline for training the prediction model.
- `qr_generator.py`: Logic for generating and validating citizen reward tokens.
- `data.csv`: Live mock database for bin sensors.
- `qr_rewards.csv` / `residents_points.csv`: Gamification database.

---

## 🏆 System Impact
By proactively identifying bins that are about to overflow and rewarding citizens for recycling, Luxora transforms traditional reactive waste collection into a **proactive, data-driven, and community-engaged** smart city solution.
