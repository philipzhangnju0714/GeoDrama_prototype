# scripts/test_pipeline.py
import sys
import os

# 将根目录加入路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.perception.tracker import SpatialTracker
from app.knowledge.corpus import HistoricalCorpus

def run_test():
    print("=== GeoDrama 2.4 Pipeline Smokescreen Test ===")
    
    # 1. 初始化组件
    tracker = SpatialTracker("app/perception/geodrama_polygon.geojson")
    corpus = HistoricalCorpus("./data/chroma_db")
    
    # 2. 模拟用户坐标 (取自民国使馆区多边形内部)
    # 经纬度：32.060, 118.765 附近
    test_lat, test_lng = 32.0601, 118.7651
    print(f"[*] Simulating User at: {test_lat}, {test_lng}")
    
    # 3. 运行空间碰撞检测
    active_polygons = tracker._check_polygon_collision(test_lat, test_lng)
    print(f"[+] Spatial Collision Result: {active_polygons}")
    
    if not active_polygons:
        print("[!] Warning: Point not in any polygon. Check GeoJSON coordinates.")
    else:
        # 4. 运行语义对齐检索
        target_poi = active_polygons[0]
        # 模拟视觉模型返回的情境词
        test_situation = "古建筑 砖墙 历史感" 
        
        print(f"[*] Querying ChromaDB for POI: '{target_poi}' with situation: '{test_situation}'...")
        
        results = corpus.query(target_poi, situation_text=test_situation)
        
        print("\n--- RESULTS ---")
        print(f"Location Found: {target_poi}")
        print(f"Description: {results['description']}")
        print(f"Historical Context: {results['historical_background']}")
        print("-" * 15)

if __name__ == "__main__":
    run_test()
