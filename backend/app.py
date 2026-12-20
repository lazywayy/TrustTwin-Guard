import os

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from loguru import logger
from dotenv import load_dotenv
import asyncio

# Load environment variables (e.g., JWT secret, MQTT broker URL)
load_dotenv()

app = FastAPI(title="TrustTwin-Guard Backend", version="0.1.0")

# ---------- Security ----------
security = HTTPBearer()
JWT_SECRET = os.getenv("JWT_SECRET", "change-me-secret")

def verify_jwt(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    # Simple verification – replace with proper JWT handling in production
    if token != JWT_SECRET:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid token")
    return token

# ---------- Command Guard ----------
from command_guard import CommandGuard, generate_command_signature

command_guard = CommandGuard()

class CommandPayload(BaseModel):
    command_id: str
    issuer_id: str
    role: str
    action: str
    requested_at_ms: int
    expires_at_ms: int
    reason: str
    nonce: str
    signature: str

@app.post("/guard/command")
async def evaluate_command(payload: CommandPayload, token: str = Depends(verify_jwt)):
    decision = command_guard.evaluate_command(
        command=payload.dict(),
        current_physical_risk="LOW",
        current_system_state="NORMAL",
    )
    return JSONResponse(content=decision.__dict__)

# ---------- WebSocket Telemetry ----------
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info("WebSocket client connected, total: {}", len(self.active_connections))

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info("WebSocket client disconnected, total: {}", len(self.active_connections))

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await connection.send_json(message)

manager = ConnectionManager()

@app.websocket("/ws/telemetry")
async def telemetry_ws(websocket: WebSocket, token: str = Depends(verify_jwt)):
    await manager.connect(websocket)
    try:
        while True:
            await asyncio.sleep(1)  # keep alive; real telemetry will be pushed from MQTT ingestor
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# ---------- Health Checks ----------
@app.get("/health/ready")
async def readiness():
    return {"status": "ready"}

@app.get("/health/live")
async def liveness():
    return {"status": "alive"}

# ---------- Background MQTT Ingestor ----------
from .mqtt_ingestor import run_mqtt_ingestor

@app.on_event("startup")
async def startup_event():
    logger.info("Starting MQTT ingestor background task")
    # Fire‑and‑forget background task
    asyncio.create_task(run_mqtt_ingestor(manager))
