# scripts/import_corpus.py
import json
import chromadb
from chromadb.utils import embedding_functions
import os

def import_jsonl_to_chroma(jsonl_path, db_path, collection_name):
    # 1. 初始化 ChromaDB
    client = chromadb.PersistentClient(path=db_path)
    # 使用默认 embedding 函数 (Sentence Transformer)
    collection = client.get_or_create_collection(name=collection_name)

    print(f"[*] Loading data from {jsonl_path}...")
    
    documents = []
    metadatas = []
    ids = []
    
    count = 0
    with open(jsonl_path, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            data = json.loads(line)
            # 主文本内容用于特征提取
            doc_text = data.get("描述", "")
            if not doc_text:
                continue
                
            # 元数据用于快速过滤
            metadata = {
                "poi_name": data.get("poi", "unknown"),
                "level": data.get("层级", ""),
                "target": data.get("对象", ""),
                "time_period": data.get("时间", ""),
                "source": data.get("来源", "")
            }
            
            documents.append(doc_text)
            metadatas.append(metadata)
            ids.append(f"doc_{i}")
            
            # 分批次写入，防止内存溢出或 API 限制 (ChromaDB 建议 100-1000 一组)
            if len(documents) >= 500:
                collection.add(
                    documents=documents,
                    metadatas=metadatas,
                    ids=ids
                )
                count += len(documents)
                print(f"[+] Imported {count} items...")
                documents, metadatas, ids = [], [], []

    # 写入剩余部分
    if documents:
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        count += len(documents)

    print(f"[OK] Total {count} items imported into collection '{collection_name}'.")

if __name__ == "__main__":
    # 优先检测用户截图中的路径，若无则使用默认路径
    POSSIBLE_PATHS = [
        "app/knowledge/Geodrama_knowledge.jsonl",
        "geodrama_corpus.jsonl",
        "Geodrama_knowledge.jsonl"
    ]
    
    CORPUS_PATH = None
    for p in POSSIBLE_PATHS:
        if os.path.exists(p):
            CORPUS_PATH = p
            break
            
    if not CORPUS_PATH:
        print("[!] Error: Could not find corpus JSONL file.")
    else:
        DB_PATH = "./data/chroma_db"
        COLLECTION_NAME = "nanjing_historical_corpus"
        
        if not os.path.exists("./data"):
            os.makedirs("./data")
            
        import_jsonl_to_chroma(CORPUS_PATH, DB_PATH, COLLECTION_NAME)

