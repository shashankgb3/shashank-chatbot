import datetime as dt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Shashank G B | Chatbot", page_icon="🤖", layout="wide")

NAME = "Shashank G B"

# ---------- Session state ----------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": f"Hi! I'm {NAME}'s assistant. Ask me anything."}
    ]
if "log" not in st.session_state:
    st.session_state.log = []  # (timestamp, user_text, reply_len)


def get_reply(prompt: str) -> str:
    """Uses Anthropic API if a key is in st.secrets, else a simple fallback."""
    key = st.secrets.get("ANTHROPIC_API_KEY") if hasattr(st, "secrets") else None
    if key:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=key)
            history = [m for m in st.session_state.messages if m["role"] in ("user", "assistant")]
            resp = client.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=800,
                system=f"You are a helpful assistant for {NAME}'s chatbot website.",
                messages=history + [{"role": "user", "content": prompt}],
            )
            return resp.content[0].text
        except Exception as e:
            return f"API error: {e}"
    p = prompt.lower()
    if any(w in p for w in ("hi", "hello", "hey")):
        return f"Hello! 👋 I'm {NAME}'s chatbot. How can I help?"
    if "name" in p or "who" in p:
        return f"This site belongs to {NAME}."
    return "I'm running in demo mode (no API key set). Add ANTHROPIC_API_KEY in Streamlit secrets for full answers."


# ---------- Sidebar ----------
st.sidebar.title("🤖 Navigation")
page = st.sidebar.radio("Go to", ["Chat", "Dashboard", "About"])
if st.sidebar.button("🗑️ Clear chat"):
    st.session_state.messages = st.session_state.messages[:1]
    st.session_state.log = []
    st.rerun()

# ---------- Chat ----------
if page == "Chat":
    st.title("💬 Chatbot")
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
    if prompt := st.chat_input("Type your message..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            reply = get_reply(prompt)
            st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.session_state.log.append((dt.datetime.now(), prompt, len(reply)))

# ---------- Dashboard ----------
elif page == "Dashboard":
    st.title("📊 Dashboard")
    msgs = st.session_state.messages
    user_msgs = [m for m in msgs if m["role"] == "user"]
    bot_msgs = [m for m in msgs if m["role"] == "assistant"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total messages", len(msgs))
    c2.metric("Your messages", len(user_msgs))
    c3.metric("Bot replies", len(bot_msgs))
    avg = sum(len(m["content"]) for m in bot_msgs) / max(len(bot_msgs), 1)
    c4.metric("Avg reply length (chars)", f"{avg:.0f}")

    st.divider()
    left, right = st.columns(2)
    with left:
        st.subheader("Reply length per exchange")
        if st.session_state.log:
            df = pd.DataFrame(st.session_state.log, columns=["time", "prompt", "reply_chars"])
            df["exchange"] = range(1, len(df) + 1)
            st.bar_chart(df.set_index("exchange")["reply_chars"])
        else:
            st.info("No chats yet. Go to the Chat page and send a message.")
    with right:
        st.subheader("Recent prompts")
        if st.session_state.log:
            st.dataframe(
                pd.DataFrame(st.session_state.log, columns=["Time", "Prompt", "Reply chars"])
                .sort_values("Time", ascending=False),
                use_container_width=True, hide_index=True,
            )
        else:
            st.caption("Nothing to show yet.")

    if st.session_state.messages:
        st.download_button(
            "⬇️ Download chat (CSV)",
            pd.DataFrame(st.session_state.messages).to_csv(index=False),
            "chat_history.csv",
        )

# ---------- About ----------
else:
    st.title("ℹ️ About")
    st.subheader(NAME)
    st.write(
        f"Hi, I'm **{NAME}**. This is my AI chatbot project, built with Python and Streamlit. "
        "It includes a chat interface and a dashboard that tracks conversation activity."
    )
    st.markdown("**Built with:** Python · Streamlit · Anthropic API")
