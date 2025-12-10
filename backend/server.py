"""
===========================================================
  REAL-TIME MULTI-CHANNEL WEBSOCKET DATA STREAMING SERVER
  FastAPI + Async Background Tasks + Broadcast Manager
===========================================================

Bu backend sistemi real vaxt rejimində 3 fərqli prioritet
(qiymətli) məlumat axını yaradır:

  • HIGH priority  → hər 2–3 saniyə (real-time)
  • MEDIUM priority → hər 5–10 saniyə (batch update üçün)
  • LOW priority → hər 10–15 saniyə (log sistemi üçün)

Frontend WebSocket ilə qoşularaq bu məlumatları alır.
Bu sistem enterprise monitoring dashboard-larda istifadə edilən
klassik memarlıqdır.
"""

# ----------------------------------------------------------
# IMPORTS
# ----------------------------------------------------------
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import random
from datetime import datetime
from typing import List
from dotenv import load_dotenv
from pathlib import Path


# ----------------------------------------------------------
# ENV configuration
# ----------------------------------------------------------
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')


# ----------------------------------------------------------
# FASTAPI APP INITIALIZATION
# ----------------------------------------------------------
app = FastAPI()

# CORS – bütün domenlərdən istəyə icazə
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # istəsən buraya konkret domenlər əlavə edə bilərsən
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================================
#   WEBSOCKET CONNECTION MANAGER
# ==========================================================
# Bütün müştərilərin WebSocket bağlantılarını idarə edir.
# Broadcast zamanı aktiv müştərilərin hamısına mesaj göndərilir.
# ==========================================================

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []  # hər bir active client ws-i

    async def connect(self, websocket: WebSocket):
        """Yeni WebSocket bağlantısını qəbul edir."""
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"Client connected. Total clients: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        """Client bağlantısını siyahıdan silir."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        print(f"Client disconnected. Total clients: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """
        Bütün client-lərə mesaj göndərir.
        Əgər hansısa client bağlantısı qırılıbsa – listdən silinir.
        """
        disconnected = []
        for ws in self.active_connections:
            try:
                await ws.send_json(message)
            except:
                # Mesaj göndərilə bilmədisə → bağlantı qırılıb
                disconnected.append(ws)

        # Təmizləmə – qırılmış bağlantıları sil
        for ws in disconnected:
            if ws in self.active_connections:
                self.active_connections.remove(ws)


# Manager instance
manager = ConnectionManager()


# ==========================================================
#   BACKGROUND DATA GENERATORS (ASYNC TASKS)
# ==========================================================

async def generate_high_priority_data():
    """
    HIGH PRIORITY DATA STREAM
    Hər 2–3 saniyədən bir real-time məlumat generasiya edir.
    Dashboard-da dərhal yenilənən tablo üçündür.
    """
    counter = 0
    statuses = ["active", "warning", "error", "success"]

    while True:
        await asyncio.sleep(random.uniform(2, 3))
        counter += 1

        data = {
            "table": "high",
            "payload": {
                "id": f"H-{counter:04d}",
                "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                "value": round(random.uniform(0, 100), 2),
                "status": random.choice(statuses)
            }
        }

        await manager.broadcast(data)


async def generate_medium_priority_data():
    """
    MEDIUM PRIORITY DATA STREAM
    Hər 5–10 saniyədən bir statistik məlumat göndərir.
    Frontend bu məlumatları toplayıb yalnız 20 saniyədən bir göstərir.
    """
    counter = 0
    metrics = ["CPU", "Memory", "Disk", "Network", "Temperature"]

    while True:
        await asyncio.sleep(random.uniform(5, 10))
        counter += 1

        data = {
            "table": "medium",
            "payload": {
                "id": f"M-{counter:04d}",
                "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                "metric_name": random.choice(metrics),
                "metric_value": round(random.uniform(10, 90), 2)
            }
        }

        await manager.broadcast(data)


async def generate_low_priority_data():
    """
    LOW PRIORITY DATA STREAM
    Hər 10–15 saniyədən bir server log mesajı göndərir.
    Frontend tərəfindən 30 saniyədə bir toplu şəkildə göstərilir.
    """
    counter = 0
    log_types = ["INFO", "DEBUG", "WARNING", "ERROR"]
    messages = [
        "System check completed",
        "Database backup started",
        "User authentication successful",
        "Cache cleared",
        "Service restarted"
    ]

    while True:
        await asyncio.sleep(random.uniform(10, 15))
        counter += 1

        data = {
            "table": "low",
            "payload": {
                "id": f"L-{counter:04d}",
                "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                "log_type": random.choice(log_types),
                "message": random.choice(messages)
            }
        }

        await manager.broadcast(data)


# ==========================================================
#   NON-BLOCKING WEBSOCKET ENDPOINT
# ==========================================================
# Bu endpoint client-ləri qəbul edir və onların əlaqəsini
# canlı saxlayır. receive_text() bloklamasın deyə timeout istifadə edilir.
# ==========================================================

@app.websocket("/ws/data")
async def websocket_endpoint(websocket: WebSocket):
    """
    Əsas WebSocket endpoint-i.
    Client qoşulur, manager qeyd edir və əlaqə canlı saxlanılır.
    receive_text() timeout ilə işlədiyi üçün server bloklanmır.
    """
    await manager.connect(websocket)

    try:
        while True:
            try:
                # Client-dən mesaj gözləyir, amma 0.01 saniyəlik limitlə
                msg = await asyncio.wait_for(websocket.receive_text(), timeout=0.01)

                # Ping/Pong mexanizmi – optional
                await websocket.send_json({"type": "pong", "data": "alive"})

            except asyncio.TimeoutError:
                # Timeout deməkdir ki, mesaj gəlmədi → davam edirik
                pass

    except WebSocketDisconnect:
        # Client bağlantısı kəsildi
        manager.disconnect(websocket)


# ==========================================================
#   STARTUP EVENT – BACKGROUND TASKLARI BAŞLAT
# ==========================================================

@app.on_event("startup")
async def start_tasks():
    """
    Server işə düşən kimi paralel olaraq 3 data generator task-ı işləməyə başlayır.
    """
    print("🚀 Starting background data streams...")
    asyncio.create_task(generate_high_priority_data())
    asyncio.create_task(generate_medium_priority_data())
    asyncio.create_task(generate_low_priority_data())


# ==========================================================
#   HEALTH CHECK & ROOT ENDPOINTS
# ==========================================================

@app.get("/api/health")
async def health():
    """Serverin statusunu göstərən sadə health-check."""
    return {
        "status": "healthy",
        "connections": len(manager.active_connections),
        "time": datetime.utcnow().isoformat()
    }


@app.get("/api")
async def root():
    """Root endpoint – test üçün"""
    return {"message": "WebSocket is working"}
