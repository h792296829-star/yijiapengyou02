# Friends Agents Chat

一个可直接上传到 GitHub 的小项目：建立不同朋友的档案与性格特色，并与他们的“智能体”聊天（每个朋友独立聊天记录，SQLite 持久化）。

## 运行（本地）
Python 3.10+ 推荐

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 可选：配置 OpenAI Key（不配会自动回退本地回复）
export OPENAI_API_KEY="你的key"  # Windows PowerShell: setx OPENAI_API_KEY "你的key"

streamlit run app.py
```

## 说明
- 数据存储：项目根目录会生成 `friends_agents.sqlite`
- 模型接入：`agent.py` 中 `generate_reply_openai()` 使用 OpenAI Responses API；失败自动回退本地规则型回复
- 你可以把 `generate_reply_openai()` 换成任意外部 API / 本地大模型
