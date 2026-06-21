# OEE Monitoring System — Progress Log

## Project Location
`D:\project\files\` on Windows with Docker Desktop

---

## Stack (MING)
| Service | Container | Port | Login |
|---|---|---|---|
| Mosquitto (MQTT Broker) | oee_mosquitto | 1883 | none |
| Node-RED (Logic Engine) | oee_nodered | 1880 | none |
| InfluxDB (Time-series DB) | oee_influxdb | 8086 | admin / admin12345 |
| PostgreSQL (Main DB) | oee_postgres | 5432 | admin / admin12345 |
| Grafana (Dashboard) | oee_grafana | 3000 | admin / admin12345 |

---

## Folder Structure
```
D:\project\files\
├── docker-compose.yml
├── mosquitto\
│   ├── config\
│   │   └── mosquitto.conf        ← 2 lines only: listener 1883 + allow_anonymous true
│   ├── data\
│   └── log\
├── nodered\
│   └── data\
│       ├── flows.json            ← manually built in UI (canvas was empty on load)
│       └── package.json
├── postgres\
│   ├── init\
│   │   └── init.sql              ← moved here from postgres\init.sql (Windows fix)
│   └── data\
├── grafana\
│   ├── data\
│   └── provisioning\
│       ├── datasources\
│       │   └── datasources.yml
│       └── dashboards\
│           ├── dashboards.yml
│           └── oee_dashboard.json
└── simulator\
    ├── simulator.py
    └── requirements.txt
```

---

## Issues Fixed

### 1. Mosquitto mount error
**Error:** `failed to mount .../mosquitto.conf: not a directory`
**Fix:** Changed volume mount from file to folder:
```yaml
# Before (broken)
- ./mosquitto/config/mosquitto.conf:/mosquitto/config/mosquitto.conf
# After (fixed)
- ./mosquitto/config:/mosquitto/config
```

### 2. PostgreSQL init.sql mount error
**Fix:** Moved `init.sql` into a subfolder and mount the folder:
```yaml
# Before (broken)
- ./postgres/init.sql:/docker-entrypoint-initdb.d/init.sql
# After (fixed)
- ./postgres/init:/docker-entrypoint-initdb.d
```

### 3. mosquitto.conf created as folder by Docker
**Error:** `Config file /mosquitto/config/mosquitto.conf is a directory`
**Fix:** Manually deleted and recreated as file in PowerShell:
```powershell
Remove-Item -Recurse -Force mosquitto\config\mosquitto.conf
New-Item -ItemType File mosquitto\config\mosquitto.conf
Set-Content mosquitto\config\mosquitto.conf "listener 1883`nallow_anonymous true"
```

### 4. npm install backslash error in PowerShell
**Error:** `Invalid tag name "\"`
**Fix:** Run each npm install on one line (backslash `\` is Linux only):
```powershell
docker exec -it oee_nodered npm install node-red-contrib-influxdb
docker exec -it oee_nodered npm install node-red-contrib-postgresql
docker exec -it oee_nodered npm install node-red-node-email
docker exec -it oee_nodered npm install node-red-dashboard
```

### 5. Simulator paho-mqtt v2 deprecation
**Error:** `DeprecationWarning: Callback API version 1 is deprecated` then immediate stop
**Fix:** Updated simulator.py to use new API:
```python
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="oee_simulator")
```

### 6. Node-RED flows.json not loading
**Problem:** Canvas was completely empty — flows.json not imported automatically
**Fix:** Built flow manually in Node-RED UI by dragging nodes

### 7. InfluxDB ECONNREFUSED 127.0.0.1:8086
**Error:** `Error: connect ECONNREFUSED 127.0.0.1:8086`
**Fix:** Changed URL in influxdb out node from `http://127.0.0.1:8086` to `http://oee_influxdb:8086`
(Docker containers talk by container name, not localhost)

### 8. No measurement specified
**Fix:** Set measurement name `oee_metrics` in the influxdb out node settings

---

## Current Status
- ✅ Docker containers all running
- ✅ Mosquitto MQTT broker working
- ✅ Simulator sending data (paho-mqtt v2 fixed)
- ✅ Node-RED flow built manually (mqtt in → Calculate OEE → influxdb out + debug)
- ✅ InfluxDB reachable from Node-RED (confirmed via curl)
- ✅ Grafana datasource connected (3 buckets found)
- ✅ OEE dashboard imported via JSON
- 🔄 Verifying data is saving to InfluxDB oee_data bucket

---

## Node-RED Flow (built manually)

```
[inject] ──→ [Calculate OEE (function)] ──→ [influxdb out]
[mqtt in] ↗                             ↘
                                         → [debug]
```

### influxdb out node settings
```
Version:      2.0
URL:          http://oee_influxdb:8086
Token:        oee-super-secret-token-12345
Organisation: factory
Bucket:       oee_data
Measurement:  oee_metrics
```

### Calculate OEE function code
```javascript
const d = msg.payload;
const availability = (d.run_time / d.planned_time) * 100;
const performance  = ((d.ideal_cycle_time * d.total_parts) / d.run_time) * 100;
const quality      = (d.good_parts / d.total_parts) * 100;
const oee          = (availability / 100) * (performance / 100) * (quality / 100) * 100;

msg.payload = [{
    measurement: "oee_metrics",
    fields: {
        oee:          parseFloat(oee.toFixed(2)),
        availability: parseFloat(availability.toFixed(2)),
        performance:  parseFloat(performance.toFixed(2)),
        quality:      parseFloat(quality.toFixed(2)),
        good_parts:   d.good_parts,
        reject_parts: d.total_parts - d.good_parts
    },
    tags: {
        machine_id: d.machine_id,
        shift:      d.shift
    },
    timestamp: new Date()
}];
node.status({ fill: "green", shape: "dot", text: d.machine_id + " OEE: " + oee.toFixed(1) + "%" });
return msg;
```

---

## Quick Start (after PC restart)
```powershell
# 1. Start all containers
cd D:\project\files
docker-compose up -d

# 2. Run simulator (new terminal)
cd D:\project\files\simulator
python simulator.py

# 3. Open dashboard
# http://localhost:3000  (Grafana)
# http://localhost:1880  (Node-RED)
# http://localhost:8086  (InfluxDB)
```

---

## Next Steps
- [ ] Confirm data saving to InfluxDB via Data Explorer query
- [ ] Verify Grafana dashboard showing live gauge data
- [ ] Set auto-refresh to 5s on Grafana dashboard
- [ ] Configure email alerts in Node-RED
- [ ] Connect real PLC/hardware when ready

---

## ✅ Final Working Configuration

### InfluxDB Token
- Go to http://localhost:8086/orgs/a790859d4d508a39/load-data/tokens
- Use **admin's Token** (the one that starts with the long string)
- The short token `oee-super-token` in docker-compose only works on fresh InfluxDB init

### Node-RED influxdb out node settings (WORKING)
```
Version:      2.0
URL:          http://oee_influxdb:8086
Token:        [admin's Token from InfluxDB UI]
Organisation: factory
Bucket:       oee_data
Measurement:  oee_metrics
```

### Nodered Dockerfile (prevents plugin loss on restart)
```dockerfile
FROM nodered/node-red:3.1
RUN npm install node-red-contrib-influxdb node-red-contrib-postgresql node-red-node-email node-red-dashboard
```

### Key Lessons Learned
- DOCKER_INFLUXDB_INIT_* vars only work on FIRST run (fresh data folder)
- Always use container name not localhost inside Docker (http://oee_influxdb:8086)
- Save flows after every working change: docker cp oee_nodered:/data/flows.json D:\project\files\nodered\data\flows.json
- npm plugins are lost on container restart unless baked into Dockerfile

### Working Token Test Command
```powershell
docker exec -it oee_nodered curl -X POST "http://oee_influxdb:8086/api/v2/write?org=factory&bucket=oee_data&precision=s" -H "Authorization: Token YOUR_TOKEN" --data-raw "oee_metrics,machine_id=PRESS_01 oee=87.3"
```
HTTP 204 = success!
