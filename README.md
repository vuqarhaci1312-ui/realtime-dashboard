# 🚀 Realtime Monitoring Dashboard

A complete Vue 3 + Naive UI + FastAPI WebSocket monitoring system with **3 priority-based data tables** that update at different intervals through a **single WebSocket connection**.

---

## 📋 Project Overview

This project demonstrates real-time data streaming with intelligent buffering:

- **🔥 High Priority Table**: Instant updates (every 2-3 seconds)
- **🟡 Medium Priority Table**: Buffered updates every 20 seconds
- **🟢 Low Priority Table**: Buffered updates every 30 seconds

All data flows through **ONE WebSocket connection** at `/ws/data`.

---

## 🏗️ Architecture

### Backend (FastAPI)
- WebSocket endpoint: `/ws/data`
- Connection manager handling multiple clients
- 3 independent background tasks generating fake data:
  - High priority: every 2-3 seconds
  - Medium priority: every 5-10 seconds
  - Low priority: every 10-15 seconds

### Frontend (Vue 3 + Vite + Naive UI)
- Single WebSocket connection
- Smart buffering mechanism:
  - High priority data → direct UI update
  - Medium priority data → buffer → UI update every 20s
  - Low priority data → buffer → UI update every 30s
- Dark theme professional monitoring UI
- Auto-reconnect on disconnection

---

## 📁 Project Structure

```
/app/
├── backend/
│   ├── server.py              # FastAPI WebSocket server
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # Backend configuration
│
└── frontend/
    ├── index.html             # Entry HTML
    ├── package.json           # Node.js dependencies
    ├── vite.config.js         # Vite configuration
    ├── .env                   # Frontend configuration
    └── src/
        ├── main.js            # Vue app entry point
        ├── App.vue            # Main app component with WebSocket logic
        └── components/
            ├── HighPriorityTable.vue    # Instant updates
            ├── MediumPriorityTable.vue  # 20s buffered updates
            └── LowPriorityTable.vue     # 30s buffered updates
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Node.js 16+
- Yarn package manager

### Backend Setup

1. Navigate to backend directory:
```bash
cd /app/backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Run the FastAPI server:
```bash
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

The backend will start on `http://localhost:8001`

**Available endpoints:**
- `ws://localhost:8001/ws/data` - WebSocket endpoint
- `http://localhost:8001/api/health` - Health check endpoint
- `http://localhost:8001/api/` - Root endpoint

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd /app/frontend
```

2. Install dependencies:
```bash
yarn install
```

3. Start the development server:
```bash
yarn start
# or
yarn dev
```

The frontend will start on `http://localhost:3000`

---

## 🔌 WebSocket Message Format

All messages follow this JSON structure:

```json
{
  "table": "high" | "medium" | "low",
  "payload": {
    "id": "string",
    "timestamp": "YYYY-MM-DD HH:MM:SS",
    "...": "additional fields based on table type"
  }
}
```

### High Priority Payload
```json
{
  "id": "H-0001",
  "timestamp": "2025-12-10 06:22:12",
  "value": 62.28,
  "status": "warning"
}
```

### Medium Priority Payload
```json
{
  "id": "M-0001",
  "timestamp": "2025-12-10 06:22:54",
  "metric_name": "CPU",
  "metric_value": 73.35
}
```

### Low Priority Payload
```json
{
  "id": "L-0001",
  "timestamp": "2025-12-10 06:23:15",
  "log_type": "INFO",
  "message": "System check completed"
}
```

---

## 💡 Key Features

### Backend Features
✅ WebSocket connection management  
✅ Multiple client support  
✅ Background task data generation  
✅ Clean connection handling  
✅ Auto-cleanup on disconnect  
✅ Health check endpoint  

### Frontend Features
✅ Single WebSocket connection for all data  
✅ Intelligent buffering mechanism  
✅ Priority-based update frequencies  
✅ Auto-reconnect with 3-second retry  
✅ Connection status indicator  
✅ Dark theme professional UI  
✅ Responsive Naive UI components  
✅ Max 50 rows per table (memory management)  

---

## 🎨 UI Components

Built with [Naive UI](https://www.naiveui.com/) - a Vue 3 component library:

- `n-config-provider` - Dark theme provider
- `n-layout` - Page layout structure
- `n-card` - Table containers
- `n-data-table` - Data tables with sorting
- `n-tag` - Status badges and labels
- `n-grid` - Responsive grid layout

---

## 🔧 Configuration

### Backend Configuration (`/app/backend/.env`)
```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="test_database"
CORS_ORIGINS="*"
```

### Frontend Configuration (`/app/frontend/.env`)
```env
VITE_BACKEND_URL=http://localhost:8001
```

**Important:** When deploying, update `VITE_BACKEND_URL` to your production WebSocket URL.

---

## 📊 How It Works

### 1. Backend Data Generation
Three independent async background tasks continuously generate fake data:
```python
asyncio.create_task(generate_high_priority_data())    # Every 2-3s
asyncio.create_task(generate_medium_priority_data())  # Every 5-10s
asyncio.create_task(generate_low_priority_data())     # Every 10-15s
```

### 2. WebSocket Broadcasting
All data is broadcast to connected clients through the ConnectionManager:
```python
await manager.broadcast({
    "table": "high",
    "payload": { ... }
})
```

### 3. Frontend Data Handling

**High Priority** - Instant updates:
```javascript
function handleHighPriorityMessage(payload) {
  highPriorityData.value.unshift(payload)  // Add to table immediately
}
```

**Medium Priority** - Buffered (20s):
```javascript
function handleMediumPriorityMessage(payload) {
  mediumPriorityBuffer.value.push(payload)  // Add to buffer
}

// Every 20 seconds:
setInterval(updateMediumPriorityTable, 20000)
```

**Low Priority** - Buffered (30s):
```javascript
function handleLowPriorityMessage(payload) {
  lowPriorityBuffer.value.push(payload)  // Add to buffer
}

// Every 30 seconds:
setInterval(updateLowPriorityTable, 30000)
```

---

## 🧪 Testing

### Test WebSocket Connection
```bash
# Check backend health
curl http://localhost:8001/api/health

# Test WebSocket (using websocat or similar tool)
websocat ws://localhost:8001/ws/data
```

### Expected Behavior
1. Open `http://localhost:3000` in browser
2. Connection status should show "Connected" (green)
3. High Priority table updates continuously (every 2-3 seconds)
4. Medium Priority table updates every 20 seconds
5. Low Priority table updates every 30 seconds
6. All data comes through ONE WebSocket connection

---

## 🐛 Troubleshooting

### Backend not starting?
```bash
# Check logs
tail -f /var/log/supervisor/backend.err.log

# Restart backend
sudo supervisorctl restart backend
```

### Frontend not loading?
```bash
# Check logs
tail -f /var/log/supervisor/frontend.err.log

# Restart frontend
sudo supervisorctl restart frontend

# Check if dependencies are installed
cd /app/frontend && yarn install
```

### WebSocket not connecting?
1. Verify backend is running: `curl http://localhost:8001/api/health`
2. Check browser console for WebSocket errors
3. Verify `VITE_BACKEND_URL` in `/app/frontend/.env`
4. Check CORS settings in backend

### No data showing?
1. Wait at least 30 seconds after opening the page
2. Check browser console for errors
3. Verify WebSocket connection status (should be green)
4. Check backend logs for data generation messages

---

## 📝 Development Notes

### Backend Dependencies
- `fastapi` - Modern async web framework
- `websockets` - WebSocket protocol implementation
- `uvicorn` - ASGI server
- `python-dotenv` - Environment variable management

### Frontend Dependencies
- `vue` - Progressive JavaScript framework
- `naive-ui` - Vue 3 component library
- `vite` - Next-generation frontend tooling

### Hot Reload
Both backend and frontend support hot reload:
- Backend: `uvicorn --reload`
- Frontend: Vite automatically reloads on file changes

---

## 🚢 Deployment

### Backend
```bash
# Production mode (no reload)
uvicorn server:app --host 0.0.0.0 --port 8001
```

### Frontend
```bash
# Build for production
yarn build

# Serve production build
yarn preview
```

**Important:** Update `VITE_BACKEND_URL` in `.env` to your production WebSocket URL before building.

---

## 📄 License

This project is for demonstration purposes.

---

## 🤝 Contributing

This is a demo project. Feel free to:
- Modify data generation logic
- Add new table types
- Customize UI themes
- Add authentication
- Implement data persistence

---

## 📚 Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Vue 3 Documentation](https://vuejs.org/)
- [Naive UI Documentation](https://www.naiveui.com/)
- [Vite Documentation](https://vitejs.dev/)
- [WebSocket API](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket)

---

**Built with Vugar Hajiyev using Vue 3, Naive UI, and FastAPI**
