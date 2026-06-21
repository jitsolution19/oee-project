# 🏭 OEE Monitoring System
### Open-Source Local Setup — Mosquitto + Node-RED + InfluxDB + PostgreSQL + Grafana

---

## 📋 What This System Does

Monitors **Overall Equipment Effectiveness (OEE)** for factory machines in real time.

```
PLC/Sensor → MQTT → Node-RED → InfluxDB ──→ Grafana Dashboard
                        ↓
                   PostgreSQL (records)
                        ↓
                  Email Alerts (when OEE < 65%)
```

**Three KPIs tracked:**
- **Availability** — Was the machine running when it should be?
- **Performance** — Was it running at full speed?
- **Quality** — Were the parts good?
- **OEE** = Availability × Performance × Quality

---

## 🖥️ Requirements

| Item | Minimum |
|------|---------|
| OS   | Ubuntu 22.04 / Windows 10 with WSL2 |
| RAM  | 8 GB |
| Disk | 20 GB free |
| CPU  | Any modern dual-core |

---

## 🚀 Quick Start (5 Steps)

### Step 1 — Install Docker

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install docker.io docker-compose -y
sudo systemctl enable docker
sudo usermod -aG docker $USER
# Log out and back in after this
```

**Windows:** Download Docker Desktop from https://docker.com

---

### Step 2 — Start All Services

```bash
cd oee-system
docker-compose up -d
```

Wait ~60 seconds for all services to start, then check:
```bash
docker-compose ps
```
All services should show **Up**.

---

### Step 3 — Install Node-RED Plugins

```bash
docker exec -it oee_nodered npm install \
  node-red-contrib-influxdb \
  node-red-contrib-postgresql \
  node-red-node-email \
  node-red-dashboard

docker restart oee_nodered
```

---

### Step 4 — Run the Simulator (test data)

```bash
cd simulator
pip install -r requirements.txt
python3 simulator.py
```

You'll see live OEE readings in your terminal:
```
[14:32:01] ✅ PRESS_01    | OEE:  87.3% | A: 96.2% | P: 93.1% | Q: 97.5%
[14:32:01] ⚠️  PRESS_02    | OEE:  71.2% | A: 82.4% | P: 90.3% | Q: 95.8%
[14:32:01] 🔴 LATHE_01    | OEE:  58.4% | A: 70.1% | P: 88.2% | Q: 94.4%
```

---

### Step 5 — Open the Dashboard

| Service    | URL                        | Login              |
|------------|----------------------------|--------------------|
| 📊 Grafana  | http://localhost:3000       | admin / admin12345 |
| 🔧 Node-RED | http://localhost:1880       | (no login)         |
| 🗄️ InfluxDB | http://localhost:8086       | admin / admin12345 |

---

## 📁 Folder Structure

```
oee-system/
├── docker-compose.yml          ← Main config — starts everything
├── mosquitto/
│   └── config/mosquitto.conf   ← MQTT broker settings
├── nodered/
│   └── data/
│       ├── flows.json          ← OEE calculation logic
│       └── package.json        ← Node-RED plugins
├── influxdb/
│   └── data/                   ← Time-series data (auto-created)
├── postgres/
│   ├── data/                   ← Database files (auto-created)
│   └── init.sql                ← Tables + seed data
├── grafana/
│   ├── data/                   ← Grafana settings (auto-created)
│   └── provisioning/
│       ├── datasources/        ← Auto-connects InfluxDB + PostgreSQL
│       └── dashboards/         ← OEE dashboard auto-loaded
└── simulator/
    ├── simulator.py            ← Test data generator
    └── requirements.txt
```

---

## 🔌 MQTT Data Format

Send machine data to topic: `factory/machine/data`

```json
{
  "machine_id":       "PRESS_01",
  "shift":            "Morning",
  "planned_time":     480,
  "run_time":         440,
  "ideal_cycle_time": 0.5,
  "total_parts":      820,
  "good_parts":       805,
  "downtime_reason":  1
}
```

**Downtime Reason Codes:**
| Code | Type        |
|------|-------------|
| 0    | No downtime |
| 1    | Maintenance |
| 2    | Material    |
| 3    | Process     |
| 4    | Setup       |
| 5    | Manpower    |

---

## 📊 OEE Benchmarks

| Score     | Rating      |
|-----------|-------------|
| > 85%     | World Class |
| 65% – 85% | Good        |
| < 65%     | Needs Work  |

---

## ⚙️ Configure Email Alerts

Edit the email node in Node-RED (http://localhost:1880):

1. Open the **Send Email Alert** node
2. Set your SMTP server (Gmail example below)
3. Enter your email address

**Gmail Setup:**
- Server: `smtp.gmail.com`
- Port: `465`
- Enable: Generate App Password at https://myaccount.google.com/apppasswords

---

## 🛠️ Common Commands

```bash
# Start system
docker-compose up -d

# Stop system
docker-compose down

# View logs
docker-compose logs -f

# Restart one service
docker restart oee_nodered

# Reset everything (⚠️ deletes all data)
docker-compose down -v
```

---

## 🔗 Connect Real PLC/Hardware

Replace the simulator with real data by:
1. Installing a **Modbus-to-MQTT gateway** on your PLC network
2. Or using a **LoRaWAN gateway** as per the SAR architecture
3. Point it to publish to `factory/machine/data` on `YOUR-PC-IP:1883`

The Node-RED flow will automatically process real data the same way.

---

*Built with: Eclipse Mosquitto · Node-RED · InfluxDB · PostgreSQL · Grafana*
