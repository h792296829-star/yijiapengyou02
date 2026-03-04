from __future__ import annotations

import streamlit as st

from models import Friend
import db
from agent import generate_reply

st.set_page_config(page_title="Friends Agents Chat", page_icon="💬", layout="wide")


def sidebar_friend_selector(friends):
    st.sidebar.header("👥 朋友列表")
    if not friends:
        st.sidebar.info("还没有朋友档案。先在「➕ 新建朋友」里创建一个。")
        return None

    options = {f"{f.avatar_emoji} {f.name} (id={f.id})": f.id for f in friends}
    label = st.sidebar.selectbox("选择一个朋友", list(options.keys()))
    return options[label]


def friend_editor(selected: Friend | None):
    st.sidebar.divider()
    st.sidebar.header("🛠️ 朋友档案")

    if selected is None:
        st.sidebar.caption("新建朋友或选择朋友后编辑。")
        return

    with st.sidebar.expander("编辑档案", expanded=True):
        name = st.text_input("名字", value=selected.name)
        avatar = st.text_input("头像 emoji", value=selected.avatar_emoji)

        background = st.text_area("背景/关系/经历", value=selected.background, height=100)
        traits = st.text_input("性格关键词（逗号分隔）", value=selected.traits)
        speaking_style = st.text_input("说话风格（如：温柔/理性/毒舌/中二/学术/搞笑）", value=selected.speaking_style)
        likes = st.text_input("喜欢（逗号分隔）", value=selected.likes)
        dislikes = st.text_input("雷点/不喜欢（逗号分隔）", value=selected.dislikes)
        rules = st.text_area("额外规则（可空）", value=selected.rules, height=90)
        catchphrases = st.text_input("口头禅（逗号分隔，可空）", value=selected.catchphrases)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("💾 保存", use_container_width=True):
                selected.name = name.strip() or selected.name
                selected.avatar_emoji = avatar.strip() or selected.avatar_emoji
                selected.background = background
                selected.traits = traits
                selected.speaking_style = speaking_style
                selected.likes = likes
                selected.dislikes = dislikes
                selected.rules = rules
                selected.catchphrases = catchphrases
                db.upsert_friend(selected)
                st.success("已保存")
                st.rerun()
        with col2:
            if st.button("🗑️ 删除这个朋友", use_container_width=True):
                db.delete_friend(selected.id)
                st.warning("已删除")
                st.rerun()

    with st.sidebar.expander("聊天记录", expanded=False):
        c1, c2 = st.columns(2)
        with c1:
            if st.button("🧹 清空聊天记录", use_container_width=True):
                db.clear_messages(selected.id)
                st.success("已清空")
                st.rerun()
        with c2:
            st.caption("（聊天会自动保存到 SQLite）")


def new_friend_panel():
    st.sidebar.divider()
    st.sidebar.header("➕ 新建朋友")
    with st.sidebar.form("new_friend_form", clear_on_submit=True):
        name = st.text_input("名字（必填）")
        avatar = st.text_input("头像 emoji", value="🙂")
        background = st.text_area("背景/关系/经历", height=80)
        traits = st.text_input("性格关键词（逗号分隔）", value="温柔,靠谱")
        speaking_style = st.text_input("说话风格", value="温柔")
        likes = st.text_input("喜欢", value="电影,散步")
        dislikes = st.text_input("雷点/不喜欢", value="")
        rules = st.text_area("额外规则", value="遇到我焦虑时先安慰再给建议。", height=60)
        catchphrases = st.text_input("口头禅", value="好嘛,我懂了")

        submitted = st.form_submit_button("创建", use_container_width=True)
        if submitted:
            if not name.strip():
                st.error("名字必填")
            else:
                f = Friend(
                    name=name.strip(),
                    avatar_emoji=(avatar.strip() or "🙂"),
                    background=background,
                    traits=traits,
                    speaking_style=speaking_style,
                    likes=likes,
                    dislikes=dislikes,
                    rules=rules,
                    catchphrases=catchphrases,
                )
                db.upsert_friend(f)
                st.success("创建成功")
                st.rerun()


def settings_panel():
    st.sidebar.divider()
    st.sidebar.header("⚙️ 模型设置")

    use_openai = st.sidebar.toggle("使用 OpenAI 外部 API（需要 OPENAI_API_KEY）", value=True)
    model = st.sidebar.text_input("model", value="gpt-4.1-mini")
    temperature = st.sidebar.slider("temperature", min_value=0.0, max_value=1.5, value=0.8, step=0.1)

    st.sidebar.caption("提示：如果没配置 OPENAI_API_KEY，会自动回退到本地规则型回复。")
    return use_openai, model, temperature


def render_chat(friend: Friend, use_openai: bool, model: str, temperature: float):
    st.title(f"{friend.avatar_emoji} {friend.name}")

    msgs = db.get_messages(friend.id, limit=120)
    for m in msgs:
        with st.chat_message("user" if m.role == "user" else "assistant"):
            st.markdown(m.content)

    user_text = st.chat_input(f"和 {friend.name} 说点什么…")
    if user_text:
        db.add_message(friend.id, "user", user_text)

        msgs2 = db.get_messages(friend.id, limit=120)
        reply = generate_reply(friend, msgs2, user_text, use_openai=use_openai, model=model, temperature=temperature)

        db.add_message(friend.id, "friend", reply)
        st.rerun()


def main():
    db.init_db()

    friends = db.list_friends()
    selected_id = sidebar_friend_selector(friends)

    new_friend_panel()
    use_openai, model, temperature = settings_panel()

    selected_friend = db.get_friend(selected_id) if selected_id else None
    friend_editor(selected_friend)

    if selected_friend is None:
        st.title("💬 Friends Agents Chat")
        st.write("左侧新建一个朋友档案，然后就可以开始聊天啦。")
        st.markdown("""**你可以做什么**
- 建立不同朋友档案（背景、性格、说话风格、雷点、口头禅…）
- 每个朋友独立聊天记录（SQLite 持久化）
- 可接入 OpenAI API（未配置 Key 会自动回退本地回复）
""")
        return

    render_chat(selected_friend, use_openai=use_openai, model=model, temperature=temperature)


if __name__ == "__main__":
    main()
