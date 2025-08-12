from fastapi import FastAPI
import threading
import json
import paho.mqtt.client as mqtt
import pandas as pd
from rf_condition_classifier import RFConditionClassifier

app = FastAPI()

# Load the trained model
clf = RFConditionClassifier()
clf.load('/code/rf_model/rf_condition')  

MQTT_BROKER = 'mosquitto'
MQTT_PORT = 1883
TELEMETRY_TOPIC = 'motor/telemetry'
PREDICTION_TOPIC = 'motor/fault_predictions'

mqtt_client = mqtt.Client()

# MQTT callbacks
def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT broker with result code {rc}")
    client.subscribe(TELEMETRY_TOPIC)

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        # Prepare data for prediction
        df = pd.DataFrame([payload])
        # Remove 'Condition' if present (simulate real-world scenario)
        if 'Condition' in df.columns:
            df = df.drop(columns=['Condition'])
        # Run prediction
        proba = clf.predict_proba(df)[0]
        class_labels = clf.get_class_labels()
        prediction = {str(label): float(f"{prob*100:.2f}") for label, prob in zip(class_labels, proba)}
        # Publish prediction
        mqtt_client.publish(PREDICTION_TOPIC, json.dumps(prediction))
        print(f"Published prediction: {prediction}")
    except Exception as e:
        print(f"Error processing message: {e}")

mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

def mqtt_loop():
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.loop_forever()

threading.Thread(target=mqtt_loop, daemon=True).start()

@app.get("/")
def read_root():
    return {"message": "FastAPI backend is running and listening to MQTT."}