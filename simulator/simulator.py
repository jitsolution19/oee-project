#!/usr/bin/env python3
"""
OEE Sensor Simulator (Fixed for paho-mqtt v2)
"""

import paho.mqtt.client as mqtt
import json
import time
import random
from datetime import datetime

MQTT_HOST     = "localhost"
MQTT_PORT     = 1883
MQTT_TOPIC    = "factory/machine/data"
SEND_INTERVAL = 5

MACHINES = [
    {"machine_id": "PRESS_01", "planned_time": 480, "ideal_cycle_time": 0.5, "shift": "Morning"},
    {"machine_id": "PRESS_02", "planned_time": 480, "ideal_cycle_time": 0.5, "shift": "Morning"},
    {"machine_id": "LATHE_01", "planned_time": 480, "ideal_cycle_time": 1.0, "shift": "Evening"},
]

connected = False

def on_connect(client, userdata, flags, reason_code, properties):
    global connected
    if reason_code == 0:
        connected = True
        print(f"✅ Connected to MQTT Broker at {MQTT_HOST}:{MQTT_PORT}")
        print(f"📡 Publishing to: {MQTT_TOPIC}")
        print(f"⏱️  Interval: every {SEND_INTERVAL} seconds\n")
        print("─" * 65)
    else:
        print(f"❌ Connection failed. Code: {reason_code}")
        print("   Make sure Docker containers are running: docker-compose ps")

def on_disconnect(client, userdata, flags, reason_code, properties):
    global connected
    connected = False
    if reason_code != 0:
        print(f"⚠️  Disconnected unexpectedly. Code: {reason_code}")

def on_publish(client, userdata, mid, reason_code, properties):
    pass

def send_data(client):
    for m in MACHINES:
        run_time    = random.randint(380, m["planned_time"])
        total_parts = int((run_time / m["ideal_cycle_time"]) * random.uniform(0.80, 1.00))
        good_parts  = int(total_parts * random.uniform(0.95, 1.00))
        reason      = random.randint(0, 5)

        payload = {
            "machine_id":       m["machine_id"],
            "shift":            m["shift"],
            "planned_time":     m["planned_time"],
            "run_time":         run_time,
            "ideal_cycle_time": m["ideal_cycle_time"],
            "total_parts":      total_parts,
            "good_parts":       good_parts,
            "downtime_reason":  reason,
            "timestamp":        datetime.now().isoformat()
        }

        a   = round((run_time / m["planned_time"]) * 100, 1)
        p   = round(((m["ideal_cycle_time"] * total_parts) / run_time) * 100, 1)
        q   = round((good_parts / total_parts) * 100, 1) if total_parts > 0 else 0
        oee = round((a / 100) * (p / 100) * (q / 100) * 100, 1)

        icon = "✅" if oee >= 85 else ("⚠️ " if oee >= 65 else "🔴")
        now  = datetime.now().strftime("%H:%M:%S")
        print(
            f"[{now}] {icon} {m['machine_id']:10s} | "
            f"OEE:{oee:5.1f}% | A:{a:5.1f}% | P:{p:5.1f}% | Q:{q:5.1f}% | "
            f"Parts:{good_parts}/{total_parts}"
        )

        client.publish(MQTT_TOPIC, json.dumps(payload), qos=1)

def main():
    print("\n🏭 OEE Simulator Starting...")
    print(f"   Broker : {MQTT_HOST}:{MQTT_PORT}")
    print(f"   Machines: {[m['machine_id'] for m in MACHINES]}\n")

    # Fix: use CallbackAPIVersion for paho-mqtt v2
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id="oee_simulator"
    )
    client.on_connect    = on_connect
    client.on_disconnect = on_disconnect
    client.on_publish    = on_publish

    print("⏳ Connecting to MQTT broker...")
    try:
        client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
    except Exception as e:
        print(f"\n❌ Cannot connect to broker: {e}")
        print("   Check Docker is running: docker-compose ps")
        print("   Mosquitto should show 'Up' on port 1883")
        return

    client.loop_start()

    # Wait up to 5 seconds for connection
    for _ in range(10):
        if connected:
            break
        time.sleep(0.5)

    if not connected:
        print("\n❌ Could not connect to MQTT broker after 5 seconds.")
        print("   Run this to check: docker-compose ps")
        print("   Then check logs:   docker logs oee_mosquitto")
        client.loop_stop()
        return

    try:
        while True:
            send_data(client)
            print()
            time.sleep(SEND_INTERVAL)
    except KeyboardInterrupt:
        print("\n\n🛑 Simulator stopped. Press Ctrl+C again to exit.")
    finally:
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    main()