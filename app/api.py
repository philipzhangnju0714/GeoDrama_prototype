# app/api.py
import os
import uuid
import asyncio
import time
from datetime import datetime
from typing import List, Optional, Dict

from fastapi import FastAPI, HTTPException, Header, Depends
from pydantic import BaseModel
import json

from app.perception.location_detector import LocationDetector
from app.perception.scene_perceiver import ScenePerceiver
from app.knowledge.corpus import HistoricalCorpus
from app.experience.generator import NarrativeGenerator
from app.experience.theater import AudioTheater
from app.experience.engine import SpatialAggregator

app = FastAPI(title="GeoDrama")

# --- 🚀 新增：POI 坐标字典查表 (重剑无锋) ---
poi_coords_dict = {}
try:
    with open("app/perception/geodrama_poi.geojson", "r", encoding="utf-8") as f:
        poi_data = json.load(f)
        for feature in poi_data.get("features", []):
            name = feature.get("properties", {}).get("poi_name")
            geom = feature.get("geometry", {})
            if name and geom.get("type") == "Point":
                poi_coords_dict[name] = geom.get("coordinates")
    print(f"[API] Success loading {len(poi_coords_dict)} static POI coords!")
except Exception as e:
    print(f"[API] POI dictionary load failed: {e}")

# Session Management (Engine & Detector)
sessions: Dict[str, SpatialAggregator] = {}
detectors: Dict[str, LocationDetector] = {}

generator = NarrativeGenerator()

theater = AudioTheater()
corpus = HistoricalCorpus()
scene_perceiver = ScenePerceiver()

class GenerateRequest(BaseModel):
    locations: List[str]
    user_input: Optional[str] = ""
    lang: Optional[str] = "zh"
    image_base64: Optional[str] = None
    username: Optional[str] = "Anonymous"

class TraceRequest(BaseModel):
    latitude: float
    longitude: float
    speed: Optional[float] = 0
    heading: Optional[float] = 0
    timestamp: float
    session_id: str
    sensing_data: Optional[dict] = None
    image_base64: Optional[str] = None # Support image in detection pulse
    username: Optional[str] = "Anonymous"

class ReconstructRequest(BaseModel):
    image_base64: str
    session_id: str
    username: Optional[str] = "Anonymous"

# Dependency: Get detectors or aggregators by session
async def get_session_id(x_session_id: Optional[str] = Header(None)):
    if not x_session_id:
        raise HTTPException(status_code=400, detail="Missing X-Session-ID header")
    return x_session_id

async def get_aggregator(sid: str = Depends(get_session_id)):
    if sid not in sessions:
        print(f"[SESSION] Creating new aggregator for: {sid}")
        sessions[sid] = SpatialAggregator(generator, theater, corpus)
    return sessions[sid]

async def get_detector(sid: str = Depends(get_session_id)):
    if sid not in detectors:
        print(f"[SESSION] Creating new LocationDetector for: {sid}")
        detectors[sid] = LocationDetector()
    return detectors[sid]

# --- API Endpoints ---

@app.post("/api/perception/detect")
async def perception_detect(request: TraceRequest, detector: LocationDetector = Depends(get_detector), aggregator: SpatialAggregator = Depends(get_aggregator)):
    """
    [PIPELINE] 核心感知解耦链: 
    1. [并发] 空间雷达探测 (Location) & 视觉感知分析 (Vision) 同时执行
    2. [汇聚] 拿到 POI 列表与场景氛围文字
    3. [同步] 启动叙事引擎进行分层语义检索
    """
    start_time = time.time()
    print(f"\n🚀 [PIPELINE START] 感知解耦链启动 | Session: {request.session_id}")
    
    try:
        # --- 阶段 1 & 2: 真正的并发感官启动 ---
        # 我们在这里使用 asyncio.gather 让两个重型任务同时开跑
        # detector.detect_collision 目前是同步方法，使用 to_thread 避免阻塞事件循环
        
        sensing_task = asyncio.to_thread(
            detector.detect_collision, request.longitude, request.latitude, request.sensing_data
        )
        
        vision_task = asyncio.to_thread(
            scene_perceiver.describe_scene, request.image_base64
        )

        # 等待两路感知全部就绪
        active_locs, visual_desc = await asyncio.gather(sensing_task, vision_task)

        # 🚀 深度优化：将捕获的图片保存到对应的 User 文件夹，用于后续追溯
        if request.image_base64:
            try:
                import base64
                from pathlib import Path
                username_safe = "".join([c for c in request.username if c.isalnum() or c in " _-"]).strip()
                if not username_safe: username_safe = "Anonymous"
                user_dir = Path(f"userdata/{username_safe}/images")
                user_dir.mkdir(parents=True, exist_ok=True)
                img_path = user_dir / f"img_{int(time.time())}.jpg"
                with open(img_path, "wb") as f:
                    f.write(base64.b64decode(request.image_base64))
                print(f"📸 [PIPELINE] 视觉快照已存证: {img_path}")
            except Exception as e:
                print(f"⚠️ [PIPELINE IMAGE SAVE ERROR] {e}")
        
        # --- 阶段 3: 同步与数据整合 ---
        # 🚀 核心修复：分离“多边形名称”和“真实高德地址”
        # 获取前端传来的真实高德街道名
        real_gaode_address = request.sensing_data.get('address', '未知区域') if request.sensing_data else '未知区域'
        
        # poi_name 仅用于逻辑判断和 UI 显示参考
        poi_name = active_locs[0] if active_locs else real_gaode_address
        
        # 🔮 灵魂联动：查表获取对应多边形的真实 POI 中心点
        poi_coords_list = []
        for lname in active_locs:
            if lname in poi_coords_dict:
                coord = poi_coords_dict[lname]
                poi_coords_list.append({"name": lname, "lng": coord[0], "lat": coord[1]})
        
        # 通知引擎最新的感知状态
        aggregator.set_visual_context(visual_desc)
        
        # [PIPELINE核心汇聚] 
        # 1. 优先使用命中的多边形列表 (active_locs) 进行知识检索
        # 2. address 参数强制使用【真实高德地址】，防止被“安全区”等模板词覆盖
        locs_to_process = active_locs if active_locs else [poi_name]
        
        current_coord = (request.longitude, request.latitude)
        
        # 启动叙事引擎的“分层检索+创作”流
        await aggregator.update_state_detailed(
            locs_to_process, "zh", address=real_gaode_address, coord=current_coord
        )
        
        total_latency = (time.time() - start_time) * 1000
        print(f"[PIPELINE CONCURRENCY] Perception complete | Scene: [{visual_desc}] | Latency: {total_latency:.2f}ms")

        await record_trace(request)
        return {
            "status": "detected", 
            "polygons": active_locs, 
            "poi": poi_name,
            "poi_coords": poi_coords_list, # 👈 送给前端的精准坐标
            "visual": visual_desc,
            "latency_ms": total_latency
        }

    except Exception as e:
        print(f"❌ [PIPELINE ERROR] {e}")
        return {"status": "error"}
@app.post("/api/engine/start")
async def start_aggregator(request: GenerateRequest, aggregator: SpatialAggregator = Depends(get_aggregator)):
    """仅激活引擎，不进行无效的(0,0)同步"""
    aggregator.username = request.username
    await aggregator.start()
    return {"status": "started"}

@app.post("/api/engine/update")
async def update_aggregator(request: GenerateRequest, aggregator: SpatialAggregator = Depends(get_aggregator)):
    """处理前端 3 秒频的静默更新（后台数据池逻辑）"""
    # 设为 silent=True，避免刷屏
    await aggregator.update_state_detailed(request.locations, request.lang, image_base64=request.image_base64, silent=True)
    return {"status": "updated"}

@app.post("/api/reconstruct")
async def reconstruct_image(request: ReconstructRequest, aggregator: SpatialAggregator = Depends(get_aggregator)):
    """
    [EXPERIENCE] 历史想象重构接口:
    将前端传来的实时图像结合当前地点的历史背景，生成重构后的意象。
    """
    img_b64 = await aggregator.imagine_reconstruction(request.image_base64)
    if img_b64:
        return {"status": "success", "image": img_b64}
    else:
        return {"status": "error", "message": "Reconstruction failed"}

@app.get("/api/engine/pull")
async def pull_aggregator(aggregator: SpatialAggregator = Depends(get_aggregator)):
    try:
        # 记录拉取时间，可以观察语音生成到被取走的时差
        chunk = await asyncio.wait_for(aggregator.audio_queue.get(), timeout=10.0)
        if "filename" in chunk:
            f_path = chunk["filename"]
            if os.path.exists(f_path):
                try: os.remove(f_path)
                except: pass
        return chunk
    except asyncio.TimeoutError:
        return {"status": "waiting"}

@app.post("/api/engine/stop")
async def stop_aggregator(aggregator: SpatialAggregator = Depends(get_aggregator)):
    await aggregator.stop()
    return {"status": "stopped"}

@app.post("/api/record/trace")
async def record_trace(request: TraceRequest):
    """
    [DATA POOL] 3秒频轨迹沉淀：记录用户实时移动数据，以便分析驻足、速度、停留行为。
    """
    from pathlib import Path
    username_safe = "".join([c for c in request.username if c.isalnum() or c in " _-"]).strip()
    if not username_safe: username_safe = "Anonymous"
    
    # 🚀 深度优化：为每个用户创建独立的持久化文件夹
    user_dir = Path(f"userdata/{username_safe}")
    user_dir.mkdir(parents=True, exist_ok=True)
    
    date_str = datetime.now().strftime("%Y%m%d")
    # 将轨迹记录存在该用户文件夹内，使用 append 模式实现跨 Session 叠加
    log_filename = user_dir / f"track_{date_str}.jsonl"
    
    try:
        # 3. 结构化存储：坐标、速度、朝向、时间戳
        record = {
            "lat": request.latitude,
            "lon": request.longitude,
            "speed": request.speed,
            "heading": request.heading,
            "timestamp": request.timestamp,
            "address": request.sensing_data.get('address') if request.sensing_data else None,
            "poi_integration": request.sensing_data.get('integration') if request.sensing_data else None
        }
        
        with open(log_filename, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        return {"status": "recorded", "file": log_filename}
    except Exception as e:
        print(f"❌ [DATA POOL ERROR] {e}")
        return {"status": "skipped"}

@app.get("/api/status")
async def get_status():
    return {"status": "running", "active_sessions": len(sessions)}

# --- Background Ops ---
@app.on_event("startup")
async def start_cleanup_tasks():
    asyncio.create_task(periodic_session_cleanup())

async def periodic_session_cleanup():
    TIMEOUT_SECONDS = 300 # 延长至 5 分钟
    while True:
        await asyncio.sleep(60)
        now = time.time()
        for sid, aggregator in list(sessions.items()):
            if now - aggregator.last_active_time > TIMEOUT_SECONDS:
                print(f"[SESSION] Timeout: {sid}")
                await aggregator.stop()
                await aggregator.clear_pools()
                sessions.pop(sid, None)
                detectors.pop(sid, None)
