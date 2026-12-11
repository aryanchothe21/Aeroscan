import pandas as pd
import pickle
import os
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LinearRegression


data = pd.read_csv("Data/aqi.csv")  

print(data.columns) 



data['state'] = data['state'].fillna("Unknown")
data['area'] = data['area'].fillna("Unknown")
data['prominent_pollutants'] = data['prominent_pollutants'].fillna("Unknown")

data['number_of_monitoring_stations'] = data['number_of_monitoring_stations'].fillna(0)
data['aqi_value'] = data['aqi_value'].fillna(data['aqi_value'].mean())


le_state = LabelEncoder()
le_area = LabelEncoder()
le_pollutant = LabelEncoder()

data['state'] = le_state.fit_transform(data['state'])
data['area'] = le_area.fit_transform(data['area'])
data['prominent_pollutants'] = le_pollutant.fit_transform(data['prominent_pollutants'])


X = data[['state', 'area', 'number_of_monitoring_stations', 'prominent_pollutants']]
y = data['aqi_value']


X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)


model = LinearRegression()
model.fit(X_train, y_train)


os.makedirs("models", exist_ok=True)

pickle.dump(model, open("models/model.pkl", "wb"))
pickle.dump(le_state, open("models/le_state.pkl", "wb"))
pickle.dump(le_area, open("models/le_area.pkl", "wb"))
pickle.dump(le_pollutant, open("models/le_pollutant.pkl", "wb"))

print("Model trained and saved successfully!")
