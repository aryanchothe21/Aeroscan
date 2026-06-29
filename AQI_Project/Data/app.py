import streamlit as st
import pickle
import pandas as pd
import os

# ------------------ BASE PATH ------------------
base_path = os.path.dirname(__file__)

# ------------------ LOAD MODEL ------------------
model = pickle.load(open(os.path.join(base_path, "../models/model.pkl"), "rb"))
le_state = pickle.load(open(os.path.join(base_path, "../models/le_state.pkl"), "rb"))
le_area = pickle.load(open(os.path.join(base_path, "../models/le_area.pkl"), "rb"))
le_pollutant = pickle.load(open(os.path.join(base_path, "../models/le_pollutant.pkl"), "rb"))

# ------------------ LOAD DATA ------------------
data = pd.read_csv(os.path.join(base_path, "aqi.csv"))  # change name if needed

# ------------------ PAGE CONFIG ------------------
st.set_page_config(page_title="Advanced AQI Dashboard", layout="wide")

st.title("🌍 Advanced India AQI Dashboard")

# ------------------ SIDEBAR ------------------
st.sidebar.header("🔍 Filters")

state = st.sidebar.selectbox("Select State", data['state'].dropna().unique())
area_list = data[data['state'] == state]['area'].dropna().unique()
area = st.sidebar.selectbox("Select Area", area_list)

# ------------------ FILTER DATA ------------------
filtered = data[(data['state'] == state) & (data['area'] == area)]

# ------------------ METRICS ------------------
st.subheader("📊 AQI Summary")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Avg AQI", round(filtered['aqi_value'].mean(), 2))
col2.metric("Max AQI", round(filtered['aqi_value'].max(), 2))
col3.metric("Min AQI", round(filtered['aqi_value'].min(), 2))
col4.metric("Records", len(filtered))

# ------------------ TREND GRAPH ------------------
st.subheader("📈 AQI Trend Over Time")

if 'date' in filtered.columns:
    filtered['date'] = pd.to_datetime(filtered['date'], errors='coerce')
    filtered = filtered.sort_values('date')
    st.line_chart(filtered.set_index('date')['aqi_value'])

# ------------------ STATE COMPARISON ------------------
st.subheader("🌍 State-wise AQI Comparison")

state_avg = data.groupby('state')['aqi_value'].mean().sort_values(ascending=False)
st.bar_chart(state_avg)

# ------------------ POLLUTANT ANALYSIS ------------------
st.subheader("🧪 Pollutant Impact")

pollutant_avg = data.groupby('prominent_pollutants')['aqi_value'].mean()
st.bar_chart(pollutant_avg)

# ------------------ PREDICTION SECTION ------------------
st.subheader("🔮 AQI Prediction")

pollutant = st.selectbox("Prominent Pollutant", data['prominent_pollutants'].dropna().unique())
stations = st.slider("Monitoring Stations", 0, 50, 5)

if st.button("Predict AQI"):

    state_enc = le_state.transform([state])[0]
    area_enc = le_area.transform([area])[0]
    poll_enc = le_pollutant.transform([pollutant])[0]

    input_data = [[state_enc, area_enc, stations, poll_enc]]
    aqi = model.predict(input_data)[0]

    st.subheader("📌 Prediction Result")

    # AQI color classification
    if aqi <= 50:
        st.success(f"AQI: {round(aqi,2)} (Good 😊)")
    elif aqi <= 100:
        st.info(f"AQI: {round(aqi,2)} (Satisfactory 🙂)")
    elif aqi <= 200:
        st.warning(f"AQI: {round(aqi,2)} (Moderate 😐)")
    elif aqi <= 300:
        st.warning(f"AQI: {round(aqi,2)} (Poor 😷)")
    elif aqi <= 400:
        st.error(f"AQI: {round(aqi,2)} (Very Poor 😨)")
    else:
        st.error(f"AQI: {round(aqi,2)} (Severe ☠️)")

# ------------------ DOWNLOAD REPORT ------------------
st.subheader("📥 Download Filtered Data")

csv = filtered.to_csv(index=False).encode('utf-8')

st.download_button(
    label="Download Data as CSV",
    data=csv,
    file_name='aqi_report.csv',
    mime='text/csv'
)