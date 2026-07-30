from flask import Flask, jsonify
from flask_cors import CORS
import paho.mqtt.client as mqtt
import json
import time

app = Flask(__name__)
CORS(app)

dados_esp32 = {
    "giroY": 0.0,
    "impacto": False,
    "queda": False
}

ultima_mensagem = 0

MQTT_BROKER = "ba8fc7f4c64e4b1e8601f3954a0b68d3.s1.eu.hivemq.cloud"
MQTT_PORT = 8883
MQTT_TOPIC = "quedas/idoso01/dados"

MQTT_USER = "Vida"
MQTT_PASSWORD = "vida1234"


def conectar_mqtt(client, userdata, flags, rc):
    print("MQTT conectado:", rc)
    client.subscribe(MQTT_TOPIC)


def receber_mensagem(client, userdata, msg):
    global dados_esp32, ultima_mensagem

    try:
        payload = msg.payload.decode()
        print("Mensagem:", payload)

        dados_esp32 = json.loads(payload)
        ultima_mensagem = time.time()

    except Exception as erro:
        print("Erro MQTT:", erro)


mqtt_client = mqtt.Client()
mqtt_client.tls_set()

mqtt_client.username_pw_set(MQTT_USER, MQTT_PASSWORD)

mqtt_client.on_connect = conectar_mqtt
mqtt_client.on_message = receber_mensagem

mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()


@app.route("/status")
def status():
    estado = "Online" if time.time() - ultima_mensagem < 5 else "Offline"

    return jsonify({
        "estado": estado,
        "giroY": dados_esp32.get("giroY", 0),
        "impacto": dados_esp32.get("impacto", False),
        "queda": dados_esp32.get("queda", False)
    })


@app.route("/alerta")
def alerta():
    return jsonify({
        "alerta": dados_esp32.get("queda", False)
    })


@app.route("/emergencia", methods=["POST"])
def emergencia():
    print("🚨 EMERGÊNCIA SOLICITADA")

    return jsonify({
        "ok": True,
        "mensagem": "Cuidador acionado"
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
