"""Streamlit Dashboard for DTDL Customer Intelligence Platform."""
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json
import time

st.set_page_config(
    page_title="DTDL Customer Intelligence Platform",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_BASE_URL = "http://localhost:8000"

st.markdown("""
<style>
    .main-header {
        font-size: 2.8rem;
        font-weight: 700;
        color: #E20074;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stButton>button {
        background-color: #E20074;
        color: white;
        border-radius: 10px;
        font-weight: 600;
    }
    .stButton>button:hover {
        background-color: #C10064;
    }
</style>
""", unsafe_allow_html=True)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "auto_refresh" not in st.session_state:
    st.session_state.auto_refresh = False

def fetch_api(endpoint, method="GET", data=None):
    try:
        url = f"{API_BASE_URL}{endpoint}"
        if method == "GET":
            response = requests.get(url, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=30)
        elif method == "PATCH":
            response = requests.patch(url, json=data, timeout=10)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

with st.sidebar:
    st.title("DTDL")
    st.markdown("Customer Intelligence Platform")
    page = st.radio("", ["🏠 Dashboard", "💬 Live Chat", "📋 Tickets", "📊 Analytics", "🤖 Agents", "📚 Knowledge Base", "⚙️ System"])
    st.session_state.auto_refresh = st.toggle("Auto Refresh", value=st.session_state.auto_refresh)
    st.markdown("---")
    st.markdown("**Powered by**")
    st.markdown("- NVIDIA NIM (Llama 3.1)")
    st.markdown("- RAG + FAISS")
    st.markdown("- FastAPI + Streamlit")
    health = fetch_api("/health")
    if health:
        st.success("API Online")
    else:
        st.error("API Offline")

if st.session_state.auto_refresh:
    time.sleep(0.1)
    st.rerun()

# DASHBOARD
if page == "🏠 Dashboard":
    st.markdown('<div class="main-header">🤖 DTDL Customer Intelligence Platform</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">AI-Powered Multi-Agent Customer Support</div>', unsafe_allow_html=True)

    analytics = fetch_api("/api/v1/analytics/dashboard")
    stats = fetch_api("/api/v1/stats")

    if analytics:
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Total Tickets", analytics.get("total_tickets", 0))
        c2.metric("Resolution Rate", f"{analytics.get('resolution_rate', 0)}%")
        c3.metric("Escalated", analytics.get("escalated", 0))
        c4.metric("Open", analytics.get("open_tickets", 0))
        queue = stats.get("escalation_queue", 0) if stats else 0
        c5.metric("In Queue", queue)

        st.markdown("---")
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Intent Distribution")
            intents = analytics.get("intents", {})
            if intents and sum(intents.values()) > 0:
                fig = px.pie(values=list(intents.values()), names=list(intents.keys()), hole=0.5)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data yet")

        with col2:
            st.subheader("Priority Distribution")
            priorities = analytics.get("priorities", {})
            if priorities and sum(priorities.values()) > 0:
                fig = px.bar(x=list(priorities.keys()), y=list(priorities.values()))
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data yet")
    else:
        st.info("Connect API to see metrics")

# LIVE CHAT
elif page == "💬 Live Chat":
    st.markdown('<div class="main-header">💬 Live Customer Support</div>', unsafe_allow_html=True)

    with st.expander("Customer Info"):
        c1, c2, c3 = st.columns(3)
        customer_name = c1.text_input("Name", value="John Doe")
        customer_phone = c2.text_input("Phone", value="+91-98765-43210")
        customer_id = c3.text_input("Customer ID")

    for chat in st.session_state.chat_history:
        if chat["role"] == "user":
            st.info(f"👤 **{chat.get('customer_name', 'Customer')}**: {chat['message']}")
        else:
            st.success(f"🤖 **DTDL AI**: {chat['message']}")
            with st.expander("Details"):
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Intent", chat.get("intent", "N/A"))
                c2.metric("Confidence", f"{chat.get('confidence', 0):.0%}")
                c3.metric("Sentiment", f"{chat.get('sentiment', 0):.2f}")
                c4.metric("Time", f"{chat.get('processing_time', 0)}s")
                if chat.get("ticket_id"):
                    st.code(f"Ticket: {chat['ticket_id']}")

    message = st.text_area("Type message...", height=80)
    c1, c2 = st.columns([1, 5])
    send = c1.button("Send", use_container_width=True)

    quick = st.columns(4)
    tests = [
        ("Billing", "My bill is higher than usual. Can you explain?"),
        ("Technical", "I have no network signal. Help!"),
        ("Retention", "I want to port out. Your service is terrible!"),
        ("Escalation", "I want a manager. This is fraud!")
    ]
    for i, (label, test_msg) in enumerate(tests):
        if quick[i].button(label, use_container_width=True, key=f"qt_{i}"):
            message = test_msg
            send = True

    if send and message:
        st.session_state.chat_history.append({"role": "user", "message": message, "customer_name": customer_name})
        with st.spinner("Processing..."):
            result = fetch_api("/api/v1/process", method="POST", data={
                "message": message, "customer_name": customer_name,
                "customer_phone": customer_phone, "customer_id": customer_id if customer_id else None
            })
        if result:
            st.session_state.chat_history.append({"role": "bot", "message": result.get("response", ""), **result})
            st.rerun()
        else:
            st.error("API error")

    if st.button("Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()

# TICKETS
elif page == "📋 Tickets":
    st.markdown('<div class="main-header">📋 Ticket Management</div>', unsafe_allow_html=True)

    c1, c2, c3 = st.columns([2, 2, 1])
    status_filter = c1.selectbox("Status", ["All", "open", "resolved", "escalated", "in_progress", "closed"])
    intent_filter = c2.selectbox("Intent", ["All", "billing", "technical", "retention", "sales", "general"])
    limit = c3.selectbox("Show", [10, 25, 50, 100])

    endpoint = f"/api/v1/tickets?limit={limit}"
    if status_filter != "All": endpoint += f"&status={status_filter}"
    if intent_filter != "All": endpoint += f"&intent={intent_filter}"

    tickets_data = fetch_api(endpoint)
    if tickets_data and tickets_data.get("tickets"):
        df = pd.DataFrame(tickets_data["tickets"])
        st.dataframe(df, use_container_width=True, hide_index=True)

        selected = st.selectbox("Select Ticket", [t["ticket_id"] for t in tickets_data["tickets"]])
        if selected:
            ticket = fetch_api(f"/api/v1/tickets/{selected}")
            if ticket:
                c1, c2 = st.columns(2)
                c1.write(f"**Ticket:** `{ticket['ticket_id']}`")
                c1.write(f"**Customer:** {ticket['customer_name']}")
                c1.write(f"**Intent:** {ticket['intent']}")
                c2.write(f"**Status:** {ticket['status']}")
                c2.write(f"**Priority:** {ticket['priority']}")
                c2.write(f"**Sentiment:** {ticket['sentiment']:.2f}")
                st.write(f"**Message:** {ticket['message']}")
                st.write(f"**Response:** {ticket['response']}")

                new_status = st.selectbox("Update", ["open", "in_progress", "resolved", "escalated", "closed"],
                    index=["open", "in_progress", "resolved", "escalated", "closed"].index(ticket['status']))
                if st.button("Update"):
                    fetch_api(f"/api/v1/tickets/{selected}", method="PATCH", data={"status": new_status})
                    st.success("Updated!")
                    st.rerun()
    else:
        st.info("No tickets yet")

# ANALYTICS
elif page == "📊 Analytics":
    st.markdown('<div class="main-header">📊 Analytics</div>', unsafe_allow_html=True)
    stats = fetch_api("/api/v1/stats")
    if stats and stats.get("agents"):
        agent_data = []
        for name, metrics in stats["agents"].items():
            agent_data.append({
                "Agent": metrics["agent_name"], "Handled": metrics["tickets_handled"],
                "Resolved": metrics["tickets_resolved"], "Escalated": metrics["tickets_escalated"],
                "Avg Response (s)": round(metrics["avg_response_time"], 2)
            })
        df = pd.DataFrame(agent_data)
        st.dataframe(df, use_container_width=True, hide_index=True)

        fig = go.Figure()
        fig.add_trace(go.Bar(name="Handled", x=df["Agent"], y=df["Handled"]))
        fig.add_trace(go.Bar(name="Resolved", x=df["Agent"], y=df["Resolved"]))
        fig.add_trace(go.Bar(name="Escalated", x=df["Agent"], y=df["Escalated"]))
        fig.update_layout(barmode="group", height=400)
        st.plotly_chart(fig, use_container_width=True)

    escalations = fetch_api("/api/v1/escalations")
    if escalations and escalations.get("queue"):
        st.subheader("Escalation Queue")
        for esc in escalations["queue"]:
            with st.expander(f"{esc['ticket_id']} - {esc['priority'].upper()}"):
                st.write(f"Reason: {esc['reason']}")
                st.write(f"Customer: {esc['customer_id']}")

# AGENTS
elif page == "🤖 Agents":
    st.markdown('<div class="main-header">🤖 Agent Swarm</div>', unsafe_allow_html=True)
    stats = fetch_api("/api/v1/stats")
    if stats and stats.get("agents"):
        for name, metrics in stats["agents"].items():
            status = "active" if metrics["tickets_handled"] > 0 else "idle"
            c1, c2, c3, c4, c5 = st.columns([3, 1, 1, 1, 1])
            c1.write(f"**{metrics['agent_name']}** ({metrics.get('category', 'general')})")
            c2.write(f"Handled: {metrics['tickets_handled']}")
            c3.write(f"Resolved: {metrics['tickets_resolved']}")
            c4.write(f"Escalated: {metrics['tickets_escalated']}")
            c5.write(f"Avg: {metrics['avg_response_time']:.2f}s")
            st.markdown("---")
    else:
        st.info("No agent data")

# KNOWLEDGE BASE
elif page == "📚 Knowledge Base":
    st.markdown('<div class="main-header">📚 Knowledge Base</div>', unsafe_allow_html=True)
    for category in ["billing", "technical", "retention"]:
        with st.expander(f"{category.title()}"):
            stats = fetch_api(f"/api/v1/knowledge-base/{category}/stats")
            if stats:
                st.metric("Documents", stats.get("documents", 0))
            query = st.text_input(f"Query {category}", key=f"q_{category}")
            if query and st.button(f"Search", key=f"s_{category}"):
                results = fetch_api(f"/api/v1/knowledge-base/{category}?query={query}&k=3")
                if results and results.get("results"):
                    for i, r in enumerate(results["results"]):
                        st.write(f"Result {i+1}: {r['metadata'].get('title', 'Untitled')}")
                        st.write(r["content"][:300] + "...")

    st.markdown("---")
    st.subheader("Add Document")
    add_cat = st.selectbox("Category", ["billing", "technical", "retention"])
    title = st.text_input("Title")
    content = st.text_area("Content", height=150)
    source = st.text_input("Source")
    if st.button("Add"):
        if title and content:
            fetch_api(f"/api/v1/knowledge-base/{add_cat}", method="POST", data={
                "category": add_cat, "documents": [{"title": title, "content": content, "source": source or "Manual"}]
            })
            st.success("Added!")

# SYSTEM
elif page == "⚙️ System":
    st.markdown('<div class="main-header">⚙️ System Status</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Health")
        health = fetch_api("/health")
        if health:
            st.json(health)
        else:
            st.error("API offline")
    with c2:
        st.subheader("Stats")
        stats = fetch_api("/api/v1/stats")
        if stats:
            st.json(stats)
    if st.button("Refresh"):
        st.rerun()
