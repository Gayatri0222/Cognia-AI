import uuid
import json
import streamlit as st
import streamlit.components.v1 as components

from langchain_core.messages import HumanMessage, AIMessage
from src.chatbot.chain import create_chatbot

st.set_page_config(
    page_title="Cognia AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

ss = st.session_state
dark = ss.get("dark", False)

# Colour palettes: page, sidebar, card, text, border, user bubble
bg, side, card, text, line, bubble = (
    ("#171226", "#1F1833", "#2A2142", "#F1EBFF", "#44366A", "#3B2D63") if dark else
    ("#F7F4FB", "#EDE7F6", "#FFFFFF", "#3B3252", "#DDD5EA", "#E7DFF3")
)

glow = "#3A2466" if dark else "#E8E0F3"
pink = "#4A2148" if dark else "#F1E4EE"
grad = ("linear-gradient(135deg,#8B5CF6,#EC79C4)" if dark else
        "linear-gradient(135deg,#7F6DBF,#B088BD)")

st.markdown(f"""
<style>
.stApp {{background:radial-gradient(circle at 85% 5%,{pink},transparent 38%),
    radial-gradient(circle at 20% 95%,{glow},transparent 45%),{bg}; color:{text};}}
[data-testid="stHeader"], [data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {{background:transparent !important;}}
[data-testid="stHeader"] * {{color:{text};}}
[data-testid="stDecoration"], [data-testid="stAppDeployButton"], footer {{display:none;}}
.block-container {{max-width:800px; padding:3.5rem 1rem 1rem;}}
[data-testid="stBottomBlockContainer"] {{max-width:800px; padding:.5rem 1rem 1.2rem;}}

/* Sidebar */
[data-testid="stSidebar"] {{background:{side}; border-right:1px solid {line};}}
[data-testid="stSidebar"] * {{color:{text};}}
.brand span {{color:transparent;}}
[data-testid="stSidebar"] label:has(input:checked) > div:first-of-type {{background:#9F6BEF !important;}}
[data-testid="stSidebar"] button {{justify-content:flex-start; background:transparent;
    border:0; border-radius:12px; min-height:38px; padding:4px 12px;}}
[data-testid="stSidebar"] button > div {{justify-content:flex-start;}}
[data-testid="stSidebar"] button:hover, [data-testid="stSidebar"] button[kind="primary"]
    {{background:{bubble} !important;}}
.st-key-new button {{background:{grad} !important; box-shadow:0 4px 14px #A66BE055;}}
.st-key-new button * {{color:#FFF !important; font-weight:600;}}
.brand span, .hello span {{background:{grad}; -webkit-background-clip:text;
    background-clip:text; -webkit-text-fill-color:transparent;}}
.brand {{font:700 25px Georgia,serif; padding:0 4px 8px;}}
.label {{font-size:12px; line-height:30px; opacity:.6; padding:12px 12px 0;}}

/* Messages */
[data-testid="stChatMessage"] {{background:{card}; border:1px solid {line};
    border-radius:18px; padding:14px 16px;}}
[class*="st-key-user"] [data-testid="stChatMessage"] {{background:{bubble};}}
[data-testid="stChatMessage"] :is(p,li,h1,h2,h3,td,th) {{color:{text};}}

/* Input box */
[data-testid="stChatInput"] > div {{background:{card} !important; border:1.5px solid {line} !important;
    border-radius:22px !important; box-shadow:0 8px 28px #8B5CF62E;}}
[data-testid="stChatInput"] > div:focus-within {{border-color:#A77BF3 !important;}}
[data-testid="stChatInput"] div {{background:transparent; border-color:transparent;}}
[data-testid="stChatInput"] textarea {{color:{text}; -webkit-text-fill-color:{text}; caret-color:#A77BF3;}}
[data-testid="stChatInput"] textarea::placeholder {{color:{text}; -webkit-text-fill-color:{text}; opacity:.55;}}
[data-testid="stChatInput"] button {{background:{grad} !important; color:#FFF !important;}}
[data-testid="stChatInput"] button:disabled {{opacity:.45;}}

/* Rename chat */
[data-testid="stSidebar"] input {{background:{card}; color:{text}; -webkit-text-fill-color:{text};}}
[data-testid="stSidebar"] [data-baseweb="input"], [data-testid="stSidebar"] [data-baseweb="base-input"]
    {{background:{card}; border-color:{line}; border-radius:10px;}}
[data-testid="stSidebar"] [data-baseweb="input"]:focus-within {{border-color:#A77BF3 !important; box-shadow:none;}}
[data-testid="stSidebar"] :is([class*="st-key-ren_"], [class*="st-key-del_"]) button
    {{width:32px; min-height:32px; padding:0; opacity:.55;}}
[data-testid="stSidebar"] :is([class*="st-key-ren_"], [class*="st-key-del_"]) button:hover {{opacity:1;}}
[data-testid="stSidebar"] [class*="st-key-dy_"] button {{background:#C75B7A !important; justify-content:center;}}
[data-testid="stSidebar"] [class*="st-key-dy_"] button * {{color:#FFF !important;}}
[data-testid="stSidebar"] [class*="st-key-dn_"] button {{border:1px solid {line}; justify-content:center;}}
[data-testid="stSidebar"] [class*="st-key-rs_"] button {{background:{grad} !important; justify-content:center;}}
[data-testid="stSidebar"] [class*="st-key-rs_"] button * {{color:#FFF !important;}}
[data-testid="stSidebar"] [class*="st-key-rc_"] button {{border:1px solid {line}; justify-content:center;}}

/* Welcome screen */
.hero-icon {{width:58px; height:58px; margin:0 auto 16px; border-radius:19px; background:{grad};
    display:grid; place-items:center; box-shadow:0 10px 26px #8B5CF63A;}}
.hello {{text-align:center; font:600 clamp(28px,3.2vw,42px) Georgia,serif; padding:22vh 0 18px;}}
[class*="st-key-idea"] button {{background:{card}; color:{text}; border:1px solid {line};
    border-radius:16px; min-height:52px;}}
[class*="st-key-idea"] button:hover {{background:{bubble}; color:{text}; border-color:#A77BF3;}}

/* Message action icons */
[class*="st-key-actions"] {{margin-top:-10px; padding:0 8px;}}
[class*="st-key-actions"] iframe {{display:block; color-scheme:normal;}}
[class*="st-key-edit_"]:not([class*="st-key-edit_text"]) button {{width:32px; height:32px; min-height:32px;
    padding:0; background:transparent; border:0; border-radius:9px; color:{text}; opacity:.7;}}
[class*="st-key-edit_"]:not([class*="st-key-edit_text"]) button:hover {{background:{bubble}; color:{text}; opacity:1;}}

/* Edit panel */
[class*="st-key-edit_text"] label p {{color:{text};}}
[class*="st-key-edit_text"] [data-baseweb="textarea"], [class*="st-key-edit_text"] [data-baseweb="base-input"]
    {{background:{card}; border-color:{line};}}
[class*="st-key-edit_text"] textarea {{background:{card}; color:{text}; -webkit-text-fill-color:{text};}}
[class*="st-key-cancel_"] button {{background:{card}; color:{text}; border:1px solid {line}; border-radius:10px;}}
[class*="st-key-save_"] button {{background:{grad}; color:#FFF; border:0; border-radius:10px;}}
</style>
""", unsafe_allow_html=True)


def new_chat():
    # Reuse an empty chat instead of piling up blank ones
    for cid, c in ss.chats.items():
        if not c["messages"]:
            ss.active = cid
            return

    chat_id = str(uuid.uuid4())
    ss.active = chat_id
    ss.chats[chat_id] = {
        "title": "New chat",
        "messages": [],
        "thread_id": chat_id,
        "rebuild": False
    }


def delete_chat(chat_id):
    ss.chats.pop(chat_id, None)
    ss.delete_id = None
    ss.edit_index = None
    if ss.active == chat_id:
        left = [k for k, v in ss.chats.items() if v["messages"]]
        if left:
            ss.active = left[-1]
        else:
            new_chat()


if "chats" not in ss:
    ss.chatbot = create_chatbot()
    ss.chats = {}
    ss.edit_index = None
    new_chat()

# Sidebar
with st.sidebar:
    st.markdown(
        '<div class="brand">🧠 <span>Cognia AI</span></div>',
        unsafe_allow_html=True
    )

    st.toggle("🌙 Dark mode", key="dark")

    st.button(
        "New chat",
        key="new",
        icon=":material/add_circle:",
        on_click=new_chat,
        use_container_width=True
    )

    st.markdown('<div class="label">Recents</div>', unsafe_allow_html=True)

    for cid, c in reversed(list(ss.chats.items())):
        if not c["messages"]:
            continue

        # Rename mode: text box with Save / Cancel
        if ss.get("rename_id") == cid:
            new_name = st.text_input(
                "Chat name", value=c["title"], key=f"rn_{cid}",
                max_chars=40, label_visibility="collapsed"
            )
            save_col, cancel_col = st.columns(2)
            if save_col.button("Save", key=f"rs_{cid}", use_container_width=True):
                c["title"] = new_name.strip() or c["title"]
                ss.rename_id = None
                st.rerun()
            if cancel_col.button("Cancel", key=f"rc_{cid}", use_container_width=True):
                ss.rename_id = None
                st.rerun()
            continue

        # Delete mode: ask before removing
        if ss.get("delete_id") == cid:
            st.caption(f"Delete \u201c{c['title']}\u201d?")
            yes_col, no_col = st.columns(2)
            if yes_col.button("Delete", key=f"dy_{cid}", use_container_width=True):
                delete_chat(cid)
                st.rerun()
            if no_col.button("Cancel", key=f"dn_{cid}", use_container_width=True):
                ss.delete_id = None
                st.rerun()
            continue

        name_col, edit_col, del_col = st.columns(
            [6, 1, 1], vertical_alignment="center", gap="xxsmall"
        )

        if name_col.button(
            c["title"],
            key=cid,
            use_container_width=True,
            type="primary" if cid == ss.active else "secondary"
        ):
            ss.active = cid
            ss.edit_index = None
            st.rerun()

        if edit_col.button("", key=f"ren_{cid}", icon=":material/edit:", help="Rename chat"):
            ss.rename_id = cid
            ss.delete_id = None
            st.rerun()

        if del_col.button("", key=f"del_{cid}", icon=":material/delete:", help="Delete chat"):
            ss.delete_id = cid
            ss.rename_id = None
            st.rerun()


chat = ss.chats[ss.active]


def copy_button(message, key):
    # Small copy icon; shows a tick after copying.
    safe_message = json.dumps(message).replace("<", "\\u003c")

    components.html(
        f"""
        <style>
          body {{margin:0; background:transparent;}}
          button {{width:32px; height:32px; display:grid; place-items:center; padding:0;
              background:transparent; border:0; border-radius:9px; color:{text};
              opacity:.7; cursor:pointer;}}
          button:hover {{background:{bubble}; opacity:1;}}
        </style>
        <button id="copy_{key}" title="Copy" aria-label="Copy">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor"
               stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="9" y="9" width="12" height="12" rx="2"/>
            <path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/>
          </svg>
        </button>
        <script>
        const messageText = {safe_message};
        const btn = document.getElementById("copy_{key}");
        const icon = btn.innerHTML;

        btn.addEventListener("click", async () => {{
            try {{
                await navigator.clipboard.writeText(messageText);
            }} catch (error) {{
                const area = document.createElement("textarea");
                area.value = messageText;
                document.body.appendChild(area);
                area.select();
                document.execCommand("copy");
                area.remove();
            }}
            btn.textContent = "✓";
            setTimeout(() => btn.innerHTML = icon, 1500);
        }});
        </script>
        """,
        width=32,
        height=32
    )


def show(i, role, message):
    with st.container(key=f"{role}_{i}"):

        with st.chat_message(
            role,
            avatar="🧠" if role == "assistant" else "👤"
        ):
            st.markdown(message)

        # Icons sit right under the bubble: user on the right, AI on the left
        with st.container(
            key=f"actions_{i}",
            horizontal=True,
            horizontal_alignment="right" if role == "user" else "left",
            vertical_alignment="center",
            gap="xxsmall"
        ):
            copy_button(message, f"{i}_{role}")

            if role == "user":
                if st.button(
                    "",
                    key=f"edit_{i}",
                    icon=":material/edit:",
                    help="Edit message"
                ):
                    ss.edit_index = i
                    st.rerun()

        if ss.edit_index == i and role == "user":
            edited_text = st.text_area(
                "Edit your message",
                value=message,
                key=f"edit_text_{i}",
                height=100
            )

            row = st.container(horizontal=True, horizontal_alignment="right")
            cancel_col, save_col = row.container(width="content"), row.container(width="content")

            with save_col:
                if st.button("Save and regenerate", key=f"save_{i}"):
                    if edited_text.strip():
                        # Keep messages before the edited question.
                        chat["messages"] = chat["messages"][:i]

                        # Add the edited question.
                        chat["messages"].append({
                            "role": "user",
                            "content": edited_text.strip()
                        })

                        # Create a fresh LangGraph conversation thread.
                        chat["thread_id"] = str(uuid.uuid4())
                        chat["rebuild"] = True

                        if i == 0:
                            chat["title"] = edited_text.strip()[:28]

                        ss.edit_index = None
                        st.rerun()

            with cancel_col:
                if st.button("Cancel", key=f"cancel_{i}"):
                    ss.edit_index = None
                    st.rerun()


# Main area
# The welcome screen lives in one slot that is emptied as soon as a chat has
# messages, so no faded leftovers show while the AI is thinking.
welcome = st.empty()
question = None

if not chat["messages"]:

    with welcome.container():

        st.markdown(
            '''<div class="hello"><div class="hero-icon">
                <svg width="28" height="28" viewBox="0 0 24 24" fill="#fff" stroke="#fff"
                     stroke-width="1.4" stroke-linejoin="round">
                  <path d="M10 3l1.8 5.2L17 10l-5.2 1.8L10 17l-1.8-5.2L3 10l5.2-1.8z"/>
                  <path d="M18 14l.9 2.1L21 17l-2.1.9L18 20l-.9-2.1L15 17l2.1-.9z"/>
                </svg></div><span>How can I help you today?</span></div>''',
            unsafe_allow_html=True
        )

        question = st.chat_input("Message Cognia AI...")

        ideas = [
            "💡 Explain an idea",
            "✍️ Help me write",
            "📚 Teach me something"
        ]

        for n, (col, idea) in enumerate(zip(st.columns(3), ideas)):
            if col.button(idea, key=f"idea{n}", use_container_width=True):
                question = idea[2:].strip()

else:
    for i, m in enumerate(chat["messages"]):
        show(i, m["role"], m["content"])

    question = st.chat_input("Reply to Cognia AI...")


# Receive a new question
if question:
    if not chat["messages"]:
        chat["title"] = question[:28]

    chat["messages"].append({
        "role": "user",
        "content": question
    })

    st.rerun()


# Generate the response
if chat["messages"] and chat["messages"][-1]["role"] == "user":

    with st.spinner("Cognia is thinking..."):

        try:
            # When editing, rebuild the new thread using the
            # conversation messages up to the edited question.
            if chat.get("rebuild", False):

                history = []

                for message in chat["messages"]:
                    if message["role"] == "user":
                        history.append(
                            HumanMessage(content=message["content"])
                        )
                    else:
                        history.append(
                            AIMessage(content=message["content"])
                        )

                input_messages = history
                chat["rebuild"] = False

            else:
                # Normal message: send only the latest question.
                input_messages = [
                    HumanMessage(
                        content=chat["messages"][-1]["content"]
                    )
                ]

            result = ss.chatbot.invoke(
                {"messages": input_messages},
                config={
                    "configurable": {
                        "thread_id": chat["thread_id"]
                    }
                }
            )

            answer = result["messages"][-1].content

        except Exception as error:
            print("Chatbot error:", repr(error))
            answer = (
                f"Sorry, something went wrong:\n\n"
                f"`{str(error)}`"
            )

    chat["messages"].append({
        "role": "assistant",
        "content": answer
    })

    st.rerun()