# app/knowledge/corpus.py
import os
import random
import json

class HistoricalCorpus:
    """
    [KNOWLEDGE] 3. 历史语料库: 提供基于地理标记和语义相似度的背景资料。
    已升级为全内存字典检索，支持 JSONL 动态加载，彻底解决数据库首位效应和霸权问题。
    """
    def __init__(self, jsonl_path="./app/knowledge/Geodrama_knowledge.jsonl"):
        self.jsonl_path = jsonl_path
        self.knowledge_dict = {}
        self.has_db = False
        
        try:
            if os.path.exists(self.jsonl_path):
                self._load_jsonl()
                self.has_db = True
                print(f"📚 [3. KNOWLEDGE] 内存知识库已就绪: 成功加载 {len(self.knowledge_dict)} 个地标的语料。")
            else:
                # 备选路径搜索
                alt_path = "Geodrama_knowledge.jsonl"
                if os.path.exists(alt_path):
                    self.jsonl_path = alt_path
                    self._load_jsonl()
                    self.has_db = True
                    print(f"📚 [3. KNOWLEDGE] 内存知识库(备选路径)已就绪。")
                else:
                    print(f"⚠️ [3. KNOWLEDGE WARNING] 知识库文件不存在: {jsonl_path}")
        except Exception as e:
            print(f"⚠️ [3. KNOWLEDGE ERROR] 知识库加载失败: {e}")

    def _load_jsonl(self):
        """将 JSONL 加载为 {poi_name: [record1, record2...]} 格式"""
        count = 0
        with open(self.jsonl_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line: continue
                try:
                    data = json.loads(line)
                    poi_name = data.get("poi")
                    if poi_name:
                        if poi_name not in self.knowledge_dict:
                            self.knowledge_dict[poi_name] = []
                        self.knowledge_dict[poi_name].append(data)
                        count += 1
                except Exception:
                    continue

    def query_unified(self, location_names, situation_text=None):
        """
        [PIPELINE] 3. 统一聚合检索: 
        1. 针对每一个命中的 POI 进行公平采样 (每地标最多随机 5 条)。
        2. 全局混合后再从选出的候选集中随机抽取最终 3 条。
        """
        if not location_names:
            return []

        # 终端调试信息 (保持原有风格)
        search_focus = situation_text[:15] + "..." if situation_text else "默认氛围"
        print(f"📚 [3. KNOWLEDGE] 开始跨地标检索: {location_names} | 语义焦点: {search_focus}")

        if not self.has_db:
            # 基础降级逻辑
            return [{"name": name, "description": name, "historical_background": "时空回响加载中..."} for name in location_names]

        try:
            combined_candidates = []
            
            # 第一阶段：分层采样 (按照 POI 分别公平抽取，解决霸权问题)
            for poi in location_names:
                all_records = self.knowledge_dict.get(poi, [])
                if all_records:
                    # 针对该 POI 全量数据进行随机抽样 (最多 5 条)
                    sample_count = min(5, len(all_records))
                    poi_samples = random.sample(all_records, sample_count)
                    combined_candidates.extend(poi_samples)

            if not combined_candidates:
                return [{"name": name, "description": name, "historical_background": "关于此地的历史折射较为模糊。"} for name in location_names]

            # 第二阶段：最终池抽稀 (从所有各个 POI 贡献出的选票中，抽取 3 条给到 AI)
            final_sample_size = min(3, len(combined_candidates))
            selected_items = random.sample(combined_candidates, final_sample_size)

            final_data = []
            sampled_pois = set()

            for item in selected_items:
                poi = item.get('poi', '未知地标')
                obj_name = item.get('对象', '时空碎片')
                doc = item.get('描述', '')
                sampled_pois.add(poi)
                
                # 保持原有的字段拼装逻辑
                if obj_name and obj_name != "时空碎片":
                    full_content = f"{obj_name}: {doc}"
                    desc = f"感知到的相关时空节点: {obj_name}"
                else:
                    full_content = doc
                    desc = ""
                
                final_data.append({
                    "name": poi,
                    "description": desc,
                    "historical_background": full_content
                })

            # 打印最终命中摘要 (保持原有风格)
            candidate_pois = list(set([item.get('poi') for item in combined_candidates]))
            print(f"📚 [3. KNOWLEDGE] 候选池内匹配到 {len(candidate_pois)} 种 POI数据: {candidate_pois} | 随机盲盒抽中 {len(final_data)} 条语料，分属 POI: {list(sampled_pois)}")
            
            return final_data

        except Exception as e:
            print(f"❌ [3. KNOWLEDGE ERROR] 检索失败: {e}")
            return [{"name": name, "description": name, "historical_background": "检索过程发生偏差。"} for name in location_names]

