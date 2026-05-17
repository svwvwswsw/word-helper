from flask import Flask, render_template, jsonify, request
import json
import random
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # 加载 .env 里的密钥

app = Flask(__name__)

# 1. 启动时加载单词库
with open("words.json", "r", encoding="utf-8") as f:
    words = json.load(f)

# 2. 主页路由：返回我们的可爱界面
@app.route("/")
def index():
    return render_template("index.html")

# 3. API：随机返回一个单词（前端会调用这个接口）
@app.route("/get_word")
def get_word():
    word = random.choice(words)
    return jsonify(word)

# 4. API：AI 助记功能（接收单词，返回记忆技巧）
@app.route("/ai_tip", methods=["POST"])
def ai_tip():
    data = request.get_json()
    word = data.get("word", "")

    # 使用智谱 GLM-4-Flash（兼容 OpenAI SDK）
    client = OpenAI(
        api_key=os.getenv("ZHIPU_API_KEY"),
        base_url="https://open.bigmodel.cn/api/paas/v4/"
    )

    prompt = f"请用中文，为初中生写一段轻松有趣的记忆技巧来记住英语单词 '{word}'，要求在50字以内，语气俏皮可爱。"

    response = client.chat.completions.create(
        model="glm-4-flash",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=150,
        temperature=0.9
    )

    tip = response.choices[0].message.content
    return jsonify({"tip": tip})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)