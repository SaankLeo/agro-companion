# app.py - Complete Python Web Application for AI Farmer Advisory System
import os
import asyncio
import json
import base64
from datetime import datetime
from typing import List
from pathlib import Path
import logging
import webbrowser
from threading import Timer

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, UploadFile, File, Request, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import httpx
import uvicorn
from dotenv import load_dotenv
import google.generativeai as genai

# Load env vars
load_dotenv()
API_KEY = os.getenv("API_KEY")
genai.configure(api_key=API_KEY)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="AI Farmer Advisory System", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure folders exist
os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

# Mount static
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Models
class QueryRequest(BaseModel):
    message: str
    language: str = "en"

class WeatherRequest(BaseModel):
    pincode: str

# Knowledge base (mock)
agricultural_knowledge_base = {
    "crops": {
        "rice": {
            "diseases": ["blast", "brown_spot", "bacterial_blight"],
            "treatments": {
                "blast": "Apply Tricyclazole fungicide, improve drainage",
                "brown_spot": "Use resistant varieties, proper fertilization",
                "bacterial_blight": "Copper-based bactericides, clean seed"
            }
        },
        "wheat": {
            "diseases": ["rust", "smut", "powdery_mildew"],
            "treatments": {
                "rust": "Apply Propiconazole, remove infected plants",
                "smut": "Seed treatment with Thiram",
                "powdery_mildew": "Sulfur-based fungicides"
            }
        },
        "cotton": {
            "diseases": ["bollworm", "bacterial_blight", "fusarium_wilt"],
            "treatments": {
                "bollworm": "Bt cotton varieties, pheromone traps",
                "bacterial_blight": "Copper sprays, resistant varieties",
                "fusarium_wilt": "Soil treatment, crop rotation"
            }
        }
    },
    "general_advice": {
        "fertilizer": "Apply fertilizers based on soil test results. Use NPK in ratio 4:2:1 for most crops.",
        "irrigation": "Use drip irrigation for water efficiency. Monitor soil moisture regularly.",
        "pest_control": "Follow Integrated Pest Management (IPM). Use biological controls first.",
        "market": "Check daily prices on AgMarkNet. Time your sales based on market trends."
    }
}

# Weather API (using WeatherAPI.com)
WEATHERAPI_KEY = os.getenv("WEATHERAPI_KEY", "demo_key")

if not WEATHERAPI_KEY or WEATHERAPI_KEY == "demo_key":
    logger.warning("⚠️ No valid WEATHERAPI_KEY found in .env file!")

async def get_weather_data(pincode: str):
    if not WEATHERAPI_KEY or WEATHERAPI_KEY == "demo_key":
        return {"error": "Weather API key missing. Please set WEATHERAPI_KEY in .env"}

    url = f"http://api.weatherapi.com/v1/current.json?key={WEATHERAPI_KEY}&q={pincode}&aqi=no"

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            data = response.json()

            if response.status_code != 200:
                return {"error": data.get("error", {}).get("message", "Weather data not available")}

            current = data.get("current", {})
            location = data.get("location", {})

            return {
                "location": f"{location.get('name', '')}, {location.get('region', '')}",
                "temperature": current.get("temp_c"),
                "humidity": current.get("humidity"),
                "weather": current.get("condition", {}).get("text", "Unknown"),
                "wind_speed": current.get("wind_kph"),
                "advisory": "Check weather regularly and plan your farming activities accordingly."
            }

    except Exception as e:
        logger.error(f"Weather service error: {e}")
        return {"error": f"Weather service error: {e}"}


# Query Processing
async def process_query(query: str):
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = await model.generate_content_async(query)
    return {"response": response.text, "recommendations": []}

# Crop analysis (stub)
async def analyze_crop_image(image_data: bytes):
    try:
        encoded_image = base64.b64encode(image_data).decode('utf-8')
        prompt = (
            "Analyze this crop image for diseases, deficiencies, or pests. "
            "Provide diagnosis and recommendations."
        )
        return {
            "prediction": {"name": "Gemini AI Crop Analysis", "confidence": 1.0},
            "analysis": "Sample analysis result.",
            "recommendations": ["Improve irrigation", "Use balanced fertilizer"],
        }
    except Exception as e:
        return {"error": f"Failed to analyze image: {e}"}

# WebSocket manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

manager = ConnectionManager()

# Routes
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    index_path = Path("templates") / "index.html"
    if index_path.exists():
        return templates.TemplateResponse("index.html", {"request": request})
    else:
        return JSONResponse(content={"message": "AI Farmer Advisory System is running!"})

@app.post("/api/query")
async def query_endpoint(request: QueryRequest):
    try:
        result = await process_query(request.message)
        return {"response": result["response"], "recommendations": result["recommendations"], "timestamp": datetime.now().isoformat()}
    except Exception as e:
        logger.error(f"Query error: {e}")
        raise HTTPException(status_code=500, detail="Query processing failed")

@app.post("/api/weather")
async def weather_endpoint(payload: WeatherRequest = Body(...)):
    try:
        return await get_weather_data(payload.pincode)
    except Exception as e:
        logger.error(f"Weather API error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze-image")
async def analyze_image_endpoint(file: UploadFile = File(...)):
    try:
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        image_data = await file.read()
        result = await analyze_crop_image(image_data)
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/market-prices/{commodity}")
async def market_prices_endpoint(commodity: str):
    prices = {
        "rice": {"min_price": 1800, "max_price": 2200, "modal_price": 2000},
        "wheat": {"min_price": 1900, "max_price": 2300, "modal_price": 2100},
        "cotton": {"min_price": 5500, "max_price": 6200, "modal_price": 5800}
    }
    return {
        "commodity": commodity,
        "prices": prices.get(commodity.lower(), {"min_price": 0, "max_price": 0, "modal_price": 0}),
        "currency": "INR",
        "unit": "quintal"
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            if message_data.get("type") == "query":
                result = await process_query(message_data["message"])
                response = {
                    "type": "response",
                    "message": result["response"],
                    "recommendations": result["recommendations"],
                    "timestamp": datetime.now().isoformat()
                }
                await manager.send_personal_message(json.dumps(response), websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

# Dummy favicon route
@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(content=b"", media_type="image/x-icon")

# Auto open browser
def open_browser():
    webbrowser.open('http://localhost:8000')

if __name__ == "__main__":
    print("🌾 Starting AI Farmer Advisory System...")
    print("📱 Web interface: http://localhost:8000")
    Timer(2.0, open_browser).start()
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
