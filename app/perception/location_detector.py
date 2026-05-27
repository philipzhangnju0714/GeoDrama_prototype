# app/perception/location_detector.py
import geopandas as gpd
from shapely.geometry import Point
import os

class LocationDetector:
    """
    [PERCEPTION] 1. 空间探测雷达：负责坐标与地理围栏的碰撞检测。
    """
    def __init__(self, geojson_path="app/perception/geodrama_polygon.geojson"):
        self.geojson_path = geojson_path
        self.gdf = None
        self.last_sensing_data = None
        
        if os.path.exists(geojson_path):
            self.gdf = gpd.read_file(geojson_path)
            # 确保坐标系正确 (WGS84)
            if self.gdf.crs is None:
                self.gdf.set_crs(epsg=4326, inplace=True)
            print(f"📡 [1. LOCATION DETECTOR] 成功加载 {len(self.gdf)} 个地理多边形。")
        else:
            print(f"⚠️ [1. LOCATION DETECTOR] 未找到 GeoJSON 文件: {geojson_path}")

    def detect_collision(self, lon, lat, sensing_data=None):
        """
        [PIPELINE] 1. 碰撞检测逻辑
        返回命中的所有 POI 名称列表
        """
        if self.gdf is None:
            return []

        point = Point(lon, lat)
        # 寻找包含该点的所有多边形
        mask = self.gdf.contains(point)
        active_features = self.gdf[mask]
        
        active_polygons = active_features['poi_name'].tolist()
        
        # 实时终端反馈格式优化
        coord_str = f"({lon:.6f}, {lat:.6f})"
        gaode_address = sensing_data.get('address', '未知街道') if sensing_data else '解析中...'
        
        if active_polygons:
            poly_str = " | ".join(active_polygons)
            print(f"📡 [1. LOCATION DETECTOR] 正在扫描经纬度 {coord_str} [{gaode_address}]... 命中！🎯 [{poly_str}]")
        else:
            print(f"📡 [1. LOCATION DETECTOR] 正在扫描经纬度 {coord_str} [{gaode_address}]... -> ☁️ 空间开阔，未命中预设多边形")
        
        # 维持 sensing_data 的状态更新
        if sensing_data is not None:
            # 这里的 integration 作为主标识，如果命中了多标，取第一个（通常是最小的或最先定义的）
            sensing_data['integration'] = active_polygons[0] if active_polygons else gaode_address
            sensing_data['active_polygons'] = active_polygons
            
        self.last_sensing_data = sensing_data
        return active_polygons
