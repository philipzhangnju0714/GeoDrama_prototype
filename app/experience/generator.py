# app/experience/generator.py
import os
from openai import OpenAI
from config import Config

class NarrativeGenerator:
    """
    [GENERATOR] 叙事生成：负责将空间记忆与实时感知合成为文学语境。
    """
    def __init__(self):
        self.client = OpenAI(
            api_key=Config.ARK_API_KEY,
            base_url=Config.TEXT_BASE_URL
        )
        self.model = Config.TEXT_MODEL

    def generate_story_merged(self, locations_data, lang="zh", previous_context="", visual_context="", current_address="", username="Anonymous"):
        """
        Non-streaming version for backward compatibility.
        """
        full_text = []
        for sentence in self.generate_story_stream(locations_data, lang, previous_context, visual_context, current_address, username):
            full_text.append(sentence)
        return " ".join(full_text)

    def generate_story_stream(self, locations_data, lang="zh", previous_context="", visual_context="", current_address="", username="Anonymous"):
        """
        Streaming generation of the story, yielding sentences one by one.
        """
        # 整合位置信息
        loc_str = ""
        for i, loc in enumerate(locations_data):
            # 将原来繁琐的拼接和 "查询历史背景:" 去除，直接放出提取出的“对象: 描述”核心要素
            loc_str += f"{i+1}. {loc.get('historical_background', '暂无')}\n"

        context_prompt = ""
        if previous_context:
            context_prompt = f"\n[上一段未完成的创作和叙事余韵]: “{previous_context}”\n请紧接上述末尾的意象、氛围和感官继续书写，像电影的长镜头一样平滑切换，不要重复开篇套路和在输出中包含上述回声内容。"

        if lang == "en":
            lang_instruction = "将以下所有内容翻译成英文后进行相应的英文叙事创作: "
            word_limit = "150-200 words"
        else:
            lang_instruction = ""
            word_limit = "120-150 字"

        prompt = f"""
        {lang_instruction}请结合以下信息，创作沉浸式的连续叙事。能够试图挖掘与 [位置/空间文本] 产生有趣关联的内容，引导式为用户讲述故事或小说片段。
        [位置/空间文本]:
        {loc_str}
        [上一段未完成的创作和叙事余韵]: “{previous_context}”

        [创作任务]:
        1. 风格：为用户进行故事化的讲解历史内容。将查询到的历史背景内容融入当下的叙事，不要重复开篇套路和在输出中包含[叙事余韵]的重复词句。
        2. 字数长度在 {word_limit} 之间。
        3. 具有连贯性，顺着[叙事余韵]继续创作，保持叙事的呼吸感。
        [注意点]:
        1. 只输出叙事正文。
        """

        print("\n" + "═"*60)
        print(" [NARRATOR PROMPT] ".center(60, "═"))
        print(prompt.strip())
        print("═"*60 + "\n")

        try:
            print(f"[Narrator] Calling AI (Model: {self.model})...")
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": f"{lang_instruction}你是一个沉浸式说书先生和历史叙事写作专家，只输出小说正文。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.85,
                max_tokens=1024,
                stream=True
            )
            
            sentence_buffer = ""
            zh_punctuation = ['。', '！', '？', '……', '\n']
            en_punctuation = ['.', '!', '?']
            
            def save_narrative(text):
                from pathlib import Path
                safe_user = "".join([c for c in username if c.isalnum() or c in " _-"]).strip()
                if not safe_user: safe_user = "Anonymous"
                user_dir = Path(f"userdata/{safe_user}")
                user_dir.mkdir(parents=True, exist_ok=True)
                with open(user_dir / "narrative.txt", "a", encoding="utf-8") as f:
                    f.write(text + "\n")

            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    char = chunk.choices[0].delta.content
                    sentence_buffer += char
                    
                    # Yield Logic:
                    # 1. Chinese/General punctuation
                    if any(p in char for p in zh_punctuation):
                        sentence = sentence_buffer.strip().replace('\n', '')
                        if sentence:
                            save_narrative(sentence)
                            yield sentence
                        sentence_buffer = ""
                    # 2. English punctuation (., !, ?, ,, ;)
                    elif any(p in char for p in en_punctuation + [',', ';']):
                        # Avoid yielding very short English fragments (e.g. < 30 chars) to prevent choppy audio
                        if lang == "en" and len(sentence_buffer) < 30:
                            continue
                            
                        sentence = sentence_buffer.strip().replace('\n', '')
                        if sentence:
                            save_narrative(sentence)
                            yield sentence
                        sentence_buffer = ""
            
            if sentence_buffer.strip():
                final_s = sentence_buffer.strip().replace('\n', '')
                save_narrative(final_s)
                yield final_s
                
        except Exception as e:
            print(f"[Narrator] ERROR: {str(e)}")
            # No yield here to prevent poisoning the story with error messages
            return
