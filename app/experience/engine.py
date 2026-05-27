# geodrama/app/experience/engine.py
import asyncio
import uuid
import time
import os
from datetime import datetime
from typing import List, Optional
import base64
import requests
import json
from pathlib import Path
from config import Config
from app.experience.generator import NarrativeGenerator
from app.experience.theater import AudioTheater
from app.knowledge.corpus import HistoricalCorpus
from app.experience.reconstructor import ImageReconstructor

class SpatialAggregator:
    """
    [表征空间] 4. 用于叙事生成系统中管理多模态数据流与叙事同步的脚本。
    """
    def __init__(self, generator: 'NarrativeGenerator', theater: AudioTheater, corpus: HistoricalCorpus):
        self.generator = generator
        self.theater = theater
        self.corpus = corpus
        
        # 状态管理
        self.current_locations = []
        self.lang = "zh"
        self.visual_context = "没有给到scene percept的内容" 
        self.current_address = "南京"
        self.current_coord = (118.77, 32.05)
        self.context_window = [] 
        self.latest_narrative = "南京的历史街道"
        self.reconstructor = ImageReconstructor()
        self.is_running = False
        self.username = "Anonymous"
        
        self.last_active_time = time.time()
        self.text_queue = asyncio.Queue()
        self.audio_queue = asyncio.Queue() 
        self.update_lock = asyncio.Lock()

    def log(self, tag, msg):
        t = datetime.now().strftime("%H:%M:%S")
        print(f"[{t}] [{tag}] {msg}")

    def touch(self):
        self.last_active_time = time.time()

    def set_visual_context(self, text):
        self.visual_context = text or "模糊的城市轮廓"

    async def clear_pools(self):
        self.log("SYSTEM", "Resetting world state...")
        while not self.text_queue.empty(): self.text_queue.get_nowait()
        while not self.audio_queue.empty():
            item = self.audio_queue.get_nowait()
            if "filename" in item and os.path.exists(item["filename"]):
                try: os.remove(item["filename"])
                except: pass
        self.context_window = [] 

    async def update_state_detailed(self, locations: List[str], lang: str, address="", coord=(0,0), image_base64=None, silent=False):
        """精准同步：包含坐标与详细地址信息"""
        self.touch()
        async with self.update_lock:
            if self.lang != lang: await self.clear_pools()
            self.current_locations = locations
            self.lang = lang
            if address: self.current_address = address
            if coord != (0,0): self.current_coord = coord
            
            if not silent:
                loc_display = " | ".join(locations)
                self.log("SYSTEM", f"Engine Sync 🔄 位置: {self.current_coord} [{self.current_address}] | 命中多边形: {loc_display}")

    async def narrator_loop(self):
        """任务 A: 文字流随生随说 (说书人)"""
        while self.is_running:
            if not self.current_locations:
                await asyncio.sleep(1)
                continue
            
            async with self.update_lock:
                locs = self.current_locations
                lang = self.lang
                full_context = " ".join(self.context_window)
                vis_ctx = self.visual_context
                addr = self.current_address
                coord = self.current_coord
            
            # [PIPELINE] 3. 知识检索 (跨地标聚合检索)
            search_tag = f"{coord} [{addr}]"
            locations_data = self.corpus.query_unified(locs, situation_text=vis_ctx)
            
            if not locations_data:
                locations_data = [{"name": addr, "description": "街道漫游", "historical_background": "时空宁静。"}]

            # --- 显式打印：即将发送给叙事生成器的完整数据结构 ---
            self.log("NARRATOR-PROMPT", f"📤 向大模型发送 {len(locations_data)} 条组合语料:")
            for idx, entry in enumerate(locations_data):
                self.log("NARRATOR-PROMPT", f"   ├─ {entry['name']}: {entry['historical_background'][:60]}...")
            
                self.log("NARRATOR", f"🎬 [4. NARRATOR] 工作流启动 | 锚点: {search_tag}")
            
            try:
                loop = asyncio.get_event_loop()
                # [PIPELINE] 5. 文学创作
                gen_start = time.time()
                gen = self.generator.generate_story_stream(
                    locations_data, 
                    lang=lang, 
                    previous_context=full_context,
                    visual_context=vis_ctx,
                    current_address=addr,
                    username=self.username
                )

                def get_next_sentence(g):
                    try: return next(g)
                    except StopIteration: return None
                    except Exception as e: return e

                while self.is_running:
                    fetch_start = time.time()
                    sentence = await loop.run_in_executor(None, get_next_sentence, gen)
                    if sentence is None: break
                    if isinstance(sentence, Exception): raise sentence
                    if not self.is_running: break
                    
                    self.log("AI-STREAM", f"✍️ AI 生成一句耗时: {(time.time() - fetch_start)*1000:.2f}ms | 内容: {sentence[:20]}...")
                    await self.text_queue.put(sentence)
                    self.context_window = [sentence]
                    self.latest_narrative = sentence # 💡 更新最近的叙事内容
                    
                    try:
                        username_str = self.username if self.username else "Anonymous"
                        username_safe = "".join([c for c in username_str if c.isalnum() or c in " _-"]).strip()
                        if not username_safe: username_safe = "Anonymous"
                        user_dir = Path(f"userdata/{username_safe}")
                        user_dir.mkdir(parents=True, exist_ok=True)
                        date_str = datetime.now().strftime("%Y%m%d")
                        narrative_filename = user_dir / f"narrative_{date_str}.jsonl"
                        
                        record = {
                            "timestamp": time.time(),
                            "time_str": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "lat": coord[1],
                            "lon": coord[0],
                            "address": addr,
                            "text": sentence.strip()
                        }
                        
                        def write_log(filename, data):
                            with open(filename, "a", encoding="utf-8") as f:
                                f.write(json.dumps(data, ensure_ascii=False) + "\n")
                                
                        await loop.run_in_executor(None, write_log, narrative_filename, record)
                    except Exception as le:
                        self.log("LOGGING", f"Failed to log narrative: {le}")
                
                self.log("NARRATOR", f"✨ 一轮叙事片段创作完成，总耗时: {(time.time() - gen_start):.2f}s")
                await asyncio.sleep(2) # 15秒一波，两波之间稍微呼吸一下

            except Exception as e:
                self.log("NARRATOR", f"ERROR: {str(e)}")
                await asyncio.sleep(5)

    async def vocalizer_loop(self):
        """任务 B: 语音流合成 (配音员)"""
        while self.is_running:
            try:
                try:
                    sentence = await asyncio.wait_for(self.text_queue.get(), timeout=2.0)
                except asyncio.TimeoutError: continue

                temp_filename = f"static/chunk_{uuid.uuid4().hex[:12]}.mp3"
                loop = asyncio.get_event_loop()
                
                tts_start = time.time()
                self.log("TTS", f"Voice synthesis started for: {sentence[:15]}...")
                
                audio_file, audio_base64 = await loop.run_in_executor(
                    None, self.theater.text_to_speech, sentence, temp_filename
                )
                
                self.log("TTS", f"Voice synthesis completed, latency: {(time.time() - tts_start)*1000:.2f}ms")
                
                await self.audio_queue.put({
                    "audio": audio_base64, "text": sentence, "filename": temp_filename, "timestamp": time.time()
                })
            except Exception as e:
                self.log("VOCALIZER", f"ERROR: {str(e)}")
                await asyncio.sleep(2)

    async def imagine_reconstruction(self, image_base64: str):
        """
        [EYE OF HISTORY] 调用独立的重构器
        """
        self.touch()
        # 使用最近生成的叙事作为上下文
        context = self.latest_narrative
        self.log("IMAGINE", f"Reconstructing with context: {context[:40]}...")
        
        return await self.reconstructor.reconstruct(image_base64, context)

    async def start(self):
        if self.is_running: return
        self.is_running = True
        asyncio.create_task(self.narrator_loop())
        asyncio.create_task(self.vocalizer_loop())
        self.log("SYSTEM", "Experience Engine ACTIVATED.")

    async def stop(self):
        self.is_running = False
        self.log("SYSTEM", "Experience Engine DEACTIVATED.")
        # 暂停时不清理数据池，等待 5 分钟超时后再清理
