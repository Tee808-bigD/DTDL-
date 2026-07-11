"""DTDL Customer Intelligence Platform - Professional Edition for The Talent Hack."""
import streamlit as st
import sys
from pathlib import Path
import os
import json
import time
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="DTDL | Customer Intelligence Platform",
    page_icon="https://upload.wikimedia.org/wikipedia/commons/thumb/2/2e/Telekom_Logo_2022.svg/1200px-Telekom_Logo_2022.svg.png",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={
        'Get Help': 'https://github.com/Tee808-bigD/-Intelligence-',
        'Report a bug': 'https://github.com/Tee808-bigD/-Intelligence-/issues',
        'About': '# DTDL Customer Intelligence Platform\nBuilt for The Talent Hack 2026'
    }
)

# ==================== CUSTOM CSS ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

    * { font-family: 'Inter', sans-serif !important; }

    /* Hide default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none !important;}

    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0a0a0f 0%, #12121a 50%, #0d0d14 100%);
    }

    /* Hero section */
    .hero-container {
        text-align: center;
        padding: 2rem 0 1rem 0;
        background: linear-gradient(180deg, rgba(226,0,116,0.1) 0%, transparent 100%);
        border-radius: 0 0 30px 30px;
        margin-bottom: 2rem;
    }

    .hero-title {
        font-size: 3.2rem;
        font-weight: 900;
        background: linear-gradient(135deg, #E20074 0%, #FF6B9D 50%, #E20074 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        letter-spacing: -0.03em;
        margin-bottom: 0.5rem;
    }

    .hero-subtitle {
        font-size: 1.1rem;
        color: #8892b0;
        font-weight: 400;
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }

    .hero-badge {
        display: inline-block;
        background: linear-gradient(135deg, rgba(226,0,116,0.2), rgba(255,107,157,0.2));
        border: 1px solid rgba(226,0,116,0.3);
        color: #E20074;
        padding: 0.4rem 1.2rem;
        border-radius: 50px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-top: 1rem;
        letter-spacing: 0.1em;
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(145deg, rgba(255,255,255,0.03) 0%, rgba(255,255,255,0.01) 100%);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 20px;
        padding: 1.5rem;
        text-align: center;
        position: relative;
        overflow: hidden;
        transition: all 0.3s ease;
    }

    .metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #E20074, #FF6B9D);
        opacity: 0;
        transition: opacity 0.3s ease;
    }

    .metric-card:hover::before {
        opacity: 1;
    }

    .metric-card:hover {
        transform: translateY(-5px);
        border-color: rgba(226,0,116,0.2);
        box-shadow: 0 20px 40px rgba(226,0,116,0.1);
    }

    .metric-icon {
        font-size: 2rem;
        margin-bottom: 0.5rem;
    }

    .metric-value {
        font-size: 2.5rem;
        font-weight: 800;
        color: #ffffff;
        line-height: 1;
    }

    .metric-label {
        font-size: 0.8rem;
        color: #8892b0;
        margin-top: 0.5rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }

    .metric-change {
        font-size: 0.75rem;
        margin-top: 0.3rem;
    }

    .metric-positive { color: #4ade80; }
    .metric-negative { color: #f87171; }

    /* Section headers */
    .section-header {
        font-size: 1.5rem;
        font-weight: 700;
        color: #ffffff;
        margin: 2rem 0 1rem 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .section-line {
        flex: 1;
        height: 1px;
        background: linear-gradient(90deg, rgba(226,0,116,0.3), transparent);
        margin-left: 1rem;
    }

    /* Chat interface */
    .chat-container {
        background: linear-gradient(145deg, rgba(255,255,255,0.02) 0%, rgba(255,255,255,0.01) 100%);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 20px;
        padding: 1.5rem;
        margin-bottom: 1rem;
    }

    .chat-message-user {
        background: linear-gradient(135deg, rgba(30,58,138,0.3) 0%, rgba(30,58,138,0.1) 100%);
        border-left: 3px solid #3b82f6;
        padding: 1rem 1.2rem;
        border-radius: 16px 16px 16px 4px;
        margin: 0.8rem 0;
        color: #e2e8f0;
    }

    .chat-message-bot {
        background: linear-gradient(135deg, rgba(226,0,116,0.15) 0%, rgba(226,0,116,0.05) 100%);
        border-left: 3px solid #E20074;
        padding: 1rem 1.2rem;
        border-radius: 16px 16px 4px 16px;
        margin: 0.8rem 0;
        color: #e2e8f0;
    }

    .chat-avatar {
        width: 32px;
        height: 32px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 1rem;
        margin-right: 0.5rem;
    }

    .chat-avatar-user { background: linear-gradient(135deg, #3b82f6, #1d4ed8); }
    .chat-avatar-bot { background: linear-gradient(135deg, #E20074, #be185d); }

    /* Input styling */
    .stTextArea textarea {
        background: rgba(255,255,255,0.03) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 16px !important;
        color: #e2e8f0 !important;
        font-size: 1rem !important;
        padding: 1rem !important;
    }

    .stTextArea textarea:focus {
        border-color: #E20074 !important;
        box-shadow: 0 0 0 3px rgba(226,0,116,0.15) !important;
    }

    /* Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #E20074 0%, #be185d 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        letter-spacing: 0.02em !important;
        transition: all 0.3s ease !important;
    }

    .stButton>button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 10px 30px rgba(226,0,116,0.3) !important;
    }

    /* Quick action buttons */
    .quick-btn button {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        color: #e2e8f0 !important;
        border-radius: 12px !important;
        font-size: 0.85rem !important;
        padding: 0.6rem 1rem !important;
        transition: all 0.3s ease !important;
    }

    .quick-btn button:hover {
        background: linear-gradient(135deg, #E20074, #be185d) !important;
        border-color: #E20074 !important;
        color: white !important;
        transform: translateY(-2px) !important;
    }

    /* Status indicators */
    .status-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        margin-right: 0.5rem;
        animation: pulse 2s infinite;
    }

    .status-online { background: #4ade80; box-shadow: 0 0 10px #4ade80; }
    .status-offline { background: #f87171; }
    .status-warning { background: #fbbf24; }

    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }

    /* Agent cards */
    .agent-card {
        background: linear-gradient(145deg, rgba(255,255,255,0.03) 0%, rgba(255,255,255,0.01) 100%);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 16px;
        padding: 1.2rem;
        transition: all 0.3s ease;
    }

    .agent-card:hover {
        border-color: rgba(226,0,116,0.3);
        transform: translateY(-3px);
    }

    .agent-status-active {
        border-left: 3px solid #4ade80;
    }

    .agent-status-idle {
        border-left: 3px solid #fbbf24;
    }

    /* Ticket table */
    .ticket-row {
        background: rgba(255,255,255,0.02);
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem 0;
        border: 1px solid rgba(255,255,255,0.05);
        transition: all 0.2s ease;
    }

    .ticket-row:hover {
        background: rgba(255,255,255,0.04);
        border-color: rgba(226,0,116,0.2);
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }

    ::-webkit-scrollbar-track {
        background: rgba(255,255,255,0.02);
    }

    ::-webkit-scrollbar-thumb {
        background: rgba(226,0,116,0.3);
        border-radius: 4px;
    }

    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(255,255,255,0.03) !important;
        border: 1px solid rgba(255,255,255,0.06) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
    }

    /* Dataframe */
    .stDataFrame {
        background: transparent !important;
    }

    .stDataFrame td {
        color: #e2e8f0 !important;
        border-bottom: 1px solid rgba(255,255,255,0.05) !important;
    }

    .stDataFrame th {
        background: rgba(226,0,116,0.1) !important;
        color: #E20074 !important;
        font-weight: 600 !important;
        border-bottom: 2px solid rgba(226,0,116,0.3) !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: rgba(255,255,255,0.02);
        border-radius: 12px;
        padding: 0.5rem;
    }

    .stTabs [data-baseweb="tab"] {
        color: #8892b0 !important;
        border-radius: 8px !important;
        padding: 0.5rem 1rem !important;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #E20074, #be185d) !important;
        color: white !important;
    }

    /* Loading spinner */
    .stSpinner > div {
        border-color: #E20074 !important;
    }

    /* Info/Error boxes */
    .stAlert {
        background: rgba(226,0,116,0.1) !important;
        border: 1px solid rgba(226,0,116,0.2) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
    }

    .stAlert [data-testid="stAlertContent"] {
        color: #e2e8f0 !important;
    }

    /* Success */
    .element-container:has(.stAlert[data-testid="stAlert"][kind="success"]) .stAlert {
        background: rgba(74,222,128,0.1) !important;
        border-color: rgba(74,222,128,0.2) !important;
    }

    /* Error */
    .element-container:has(.stAlert[data-testid="stAlert"][kind="error"]) .stAlert {
        background: rgba(248,113,113,0.1) !important;
        border-color: rgba(248,113,113,0.2) !important;
    }
</style>
""", unsafe_allow_html=True)

# ==================== INITIALIZE SESSION STATE ====================
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "tickets_db" not in st.session_state:
    st.session_state.tickets_db = []
if "orchestrator" not in st.session_state:
    st.session_state.orchestrator = None
    st.session_state.api_ready = False
    st.session_state.api_error = None

# ==================== NAVIGATION ====================
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <div style="font-size: 2rem; font-weight: 900; color: #E20074;">DTDL</div>
        <div style="font-size: 0.75rem; color: #8892b0; letter-spacing: 0.2em; text-transform: uppercase;">Intelligence Platform</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Navigation
    nav_options = {
        "dashboard": "🏠 Dashboard",
        "chat": "💬 Live Chat",
        "tickets": "📋 Tickets",
        "analytics": "📊 Analytics",
        "agents": "🤖 Agent Swarm",
        "system": "⚙️ System"
    }

    for key, label in nav_options.items():
        if st.button(label, use_container_width=True, key=f"nav_{key}"):
            st.session_state.page = key
            st.rerun()

    st.markdown("---")

    # System status
    st.markdown("### System Status")
    if st.session_state.api_ready:
        st.markdown('<span class="status-dot status-online"></span> AI Engine Online', unsafe_allow_html=True)
    else:
        st.markdown('<span class="status-dot status-offline"></span> AI Engine Offline', unsafe_allow_html=True)
        if st.session_state.api_error:
            st.caption(f"Error: {st.session_state.api_error[:50]}...")

    st.markdown("---")
    st.markdown("""
    <div style="font-size: 0.7rem; color: #8892b0; text-align: center;">
        Built for The Talent Hack 2026<br>
        Deutsche Telekom Digital Labs
    </div>
    """, unsafe_allow_html=True)

# Default page
if "page" not in st.session_state:
    st.session_state.page = "dashboard"

page = st.session_state.page

# ==================== INITIALIZE ORCHESTRATOR ====================
def init_orchestrator():
    """Initialize the AI orchestrator with proper error handling."""
    try:
        from orchestrator import AgentOrchestrator
        from rag_knowledge_base import get_knowledge_base
        import json

        # Initialize knowledge bases first
        for category in ["billing", "technical", "retention"]:
            kb = get_knowledge_base(category)
            kb_path = Path(__file__).parent / "knowledge_base" / category / "documents.json"
            if kb_path.exists():
                with open(kb_path, "r") as f:
                    docs = json.load(f)
                kb.add_documents(docs)

        # Initialize orchestrator
        orch = AgentOrchestrator()
        st.session_state.orchestrator = orch
        st.session_state.api_ready = True
        st.session_state.api_error = None
        return True
    except Exception as e:
        st.session_state.orchestrator = None
        st.session_state.api_ready = False
        st.session_state.api_error = str(e)
        return False

# Auto-init on first load
if st.session_state.orchestrator is None:
    with st.spinner("🚀 Initializing AI Engine..."):
        init_orchestrator()

# ==================== DASHBOARD PAGE ====================
if page == "dashboard":
    # Hero section
    st.markdown("""
    <div class="hero-container">
        <div class="hero-title">🤖 DTDL Customer Intelligence</div>
        <div class="hero-subtitle">Multi-Agent AI-Powered Customer Support Platform</div>
        <div class="hero-badge">⚡ The Talent Hack 2026</div>
    </div>
    """, unsafe_allow_html=True)

    # Key metrics
    tickets = st.session_state.tickets_db
    total = len(tickets)
    resolved = len([t for t in tickets if t.get("status") == "resolved"])
    escalated = len([t for t in tickets if t.get("status") == "escalated"])
    open_tickets = len([t for t in tickets if t.get("status") == "open"])

    # Calculate rates
    resolution_rate = (resolved / total * 100) if total > 0 else 0
    escalation_rate = (escalated / total * 100) if total > 0 else 0
    avg_time = sum([t.get("processing_time", 0) for t in tickets]) / total if total > 0 else 0

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">📊</div>
            <div class="metric-value">{total}</div>
            <div class="metric-label">Total Tickets</div>
            <div class="metric-change metric-positive">+{total} today</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">✅</div>
            <div class="metric-value" style="color: #4ade80;">{resolution_rate:.0f}%</div>
            <div class="metric-label">Resolution Rate</div>
            <div class="metric-change metric-positive">AI-powered</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">⚠️</div>
            <div class="metric-value" style="color: #fbbf24;">{escalated}</div>
            <div class="metric-label">Escalated</div>
            <div class="metric-change metric-negative">{escalation_rate:.0f}% rate</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">🔄</div>
            <div class="metric-value" style="color: #60a5fa;">{open_tickets}</div>
            <div class="metric-label">Open Tickets</div>
            <div class="metric-change metric-positive">Active</div>
        </div>
        """, unsafe_allow_html=True)

    with col5:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">⚡</div>
            <div class="metric-value" style="color: #a78bfa;">{avg_time:.1f}s</div>
            <div class="metric-label">Avg Response</div>
            <div class="metric-change metric-positive">Lightning fast</div>
        </div>
        """, unsafe_allow_html=True)

    # Charts section
    st.markdown('<div class="section-header">📈 Analytics Overview<div class="section-line"></div></div>', unsafe_allow_html=True)

    if tickets:
        col1, col2 = st.columns(2)

        with col1:
            intents = {}
            for t in tickets:
                intents[t.get("intent", "general")] = intents.get(t.get("intent", "general"), 0) + 1

            fig = px.pie(
                values=list(intents.values()),
                names=list(intents.keys()),
                hole=0.6,
                color_discrete_sequence=px.colors.sequential.RdPu_r
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='#e2e8f0',
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=-0.1),
                margin=dict(t=30, b=30, l=30, r=30),
                height=350
            )
            fig.update_traces(textfont_size=12, textfont_color='#e2e8f0')
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            priorities = {}
            for t in tickets:
                priorities[t.get("priority", "medium")] = priorities.get(t.get("priority", "medium"), 0) + 1

            colors = {"low": "#4ade80", "medium": "#fbbf24", "high": "#f87171", "critical": "#a78bfa"}
            fig = px.bar(
                x=list(priorities.keys()),
                y=list(priorities.values()),
                color=list(priorities.keys()),
                color_discrete_map=colors,
                text=list(priorities.values())
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='#e2e8f0',
                showlegend=False,
                height=350,
                xaxis_title="Priority",
                yaxis_title="Count"
            )
            fig.update_traces(textfont_color='#e2e8f0', textposition='outside')
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("💡 Start a conversation in Live Chat to generate analytics data")

    # Recent activity
    st.markdown('<div class="section-header">🕐 Recent Activity<div class="section-line"></div></div>', unsafe_allow_html=True)

    if tickets:
        recent = sorted(tickets, key=lambda x: x.get("timestamp", ""), reverse=True)[:5]
        for t in recent:
            status_color = {"resolved": "#4ade80", "escalated": "#f87171", "open": "#fbbf24", "in_progress": "#60a5fa"}
            color = status_color.get(t.get("status", "open"), "#fbbf24")
            st.markdown(f"""
            <div class="ticket-row">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <span style="font-family: monospace; color: #E20074; font-weight: 600;">{t.get('ticket_id', 'N/A')}</span>
                        <span style="color: #8892b0; margin-left: 1rem;">{t.get('customer_name', 'Customer')}</span>
                    </div>
                    <div style="display: flex; align-items: center; gap: 1rem;">
                        <span style="background: rgba(226,0,116,0.1); color: #E20074; padding: 0.2rem 0.6rem; border-radius: 20px; font-size: 0.75rem; font-weight: 600;">{t.get('intent', 'general').upper()}</span>
                        <span style="color: {color}; font-weight: 600; font-size: 0.85rem;">● {t.get('status', 'open').upper()}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No recent activity")

# ==================== LIVE CHAT PAGE ====================
elif page == "chat":
    st.markdown("""
    <div class="hero-container">
        <div class="hero-title">💬 Live Customer Support</div>
        <div class="hero-subtitle">Experience the power of Multi-Agent AI</div>
    </div>
    """, unsafe_allow_html=True)

    # Customer info
    with st.expander("👤 Customer Information"):
        col1, col2, col3 = st.columns(3)
        customer_name = col1.text_input("Customer Name", value="John Doe", key="cust_name")
        customer_phone = col2.text_input("Phone Number", value="+91-98765-43210", key="cust_phone")
        customer_id = col3.text_input("Customer ID (Optional)", key="cust_id")

    # Chat display
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)

    for chat in st.session_state.chat_history:
        if chat["role"] == "user":
            st.markdown(f"""
            <div class="chat-message-user">
                <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                    <span class="chat-avatar chat-avatar-user">👤</span>
                    <strong style="color: #60a5fa;">{chat.get('customer_name', 'Customer')}</strong>
                </div>
                {chat['message']}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="chat-message-bot">
                <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                    <span class="chat-avatar chat-avatar-bot">🤖</span>
                    <strong style="color: #E20074;">DTDL AI Agent</strong>
                </div>
                {chat['message']}
            </div>
            """, unsafe_allow_html=True)

            with st.expander("🔍 Processing Details"):
                cols = st.columns(4)
                cols[0].metric("Intent", chat.get("intent", "N/A").upper())
                cols[1].metric("Confidence", f"{chat.get('confidence', 0):.0%}")
                cols[2].metric("Sentiment", f"{chat.get('sentiment', 0):.2f}")
                cols[3].metric("Response Time", f"{chat.get('processing_time', 0)}s")

                if chat.get("ticket_id"):
                    st.code(f"🎫 Ticket ID: {chat['ticket_id']}", language=None)
                if chat.get("requires_escalation"):
                    st.warning(f"⚠️ Escalated: {chat.get('escalation_reason', '')}")

    st.markdown('</div>', unsafe_allow_html=True)

    # Input area
    st.markdown("---")
    message = st.text_area("Type your message...", height=100, 
                          placeholder="Describe your issue or try a quick test below...",
                          key="chat_input")

    col1, col2 = st.columns([1, 6])
    with col1:
        send = st.button("📤 Send Message", use_container_width=True)

    # Quick test buttons
    st.markdown("<div style='margin-top: 1rem;'><strong>🧪 Quick Test Scenarios:</strong></div>", unsafe_allow_html=True)
    quick = st.columns(4)
    tests = [
        ("💰 Billing Query", "My bill is higher than usual. Can you explain the charges?"),
        ("📡 Technical Issue", "I have no network signal since morning. Please help!"),
        ("😠 Churn Risk", "I want to port out to Jio. Your service is terrible!"),
        ("🆘 Escalation", "I want to speak to a manager. This is fraud!")
    ]

    for i, (label, test_msg) in enumerate(tests):
        with quick[i]:
            if st.button(label, use_container_width=True, key=f"qt_{i}"):
                message = test_msg
                send = True

    # Process message
    if send and message:
        if not st.session_state.api_ready:
            st.error("❌ AI Engine not initialized. Check NVIDIA_API_KEY in secrets.")
        else:
            st.session_state.chat_history.append({
                "role": "user", 
                "message": message, 
                "customer_name": customer_name
            })

            with st.spinner("🤖 AI Agents processing your request..."):
                try:
                    result = st.session_state.orchestrator.process_message(
                        message=message,
                        customer_context={
                            "customer_name": customer_name,
                            "customer_phone": customer_phone,
                            "customer_id": customer_id
                        }
                    )
                    st.session_state.tickets_db.append(result)
                    st.session_state.chat_history.append({
                        "role": "bot", 
                        "message": result.get("response", ""), 
                        **result
                    })
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")

            st.rerun()

    if st.button("🗑️ Clear Conversation", type="secondary"):
        st.session_state.chat_history = []
        st.session_state.tickets_db = []
        st.rerun()

# ==================== TICKETS PAGE ====================
elif page == "tickets":
    st.markdown("""
    <div class="hero-container">
        <div class="hero-title">📋 Ticket Management</div>
        <div class="hero-subtitle">Track and manage all customer interactions</div>
    </div>
    """, unsafe_allow_html=True)

    # Filters
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        status_filter = st.selectbox("Filter by Status", ["All", "open", "resolved", "escalated", "in_progress", "closed"])
    with col2:
        intent_filter = st.selectbox("Filter by Intent", ["All", "billing", "technical", "retention", "sales", "general"])
    with col3:
        st.write("")
        st.write("")
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()

    tickets = st.session_state.tickets_db

    # Filter tickets
    filtered = tickets
    if status_filter != "All":
        filtered = [t for t in filtered if t.get("status") == status_filter]
    if intent_filter != "All":
        filtered = [t for t in filtered if t.get("intent") == intent_filter]

    if filtered:
        # Summary stats
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Showing", len(filtered))
        col2.metric("Resolved", len([t for t in filtered if t.get("status") == "resolved"]))
        col3.metric("Escalated", len([t for t in filtered if t.get("status") == "escalated"]))
        col4.metric("Avg Confidence", f"{sum([t.get('confidence', 0) for t in filtered])/len(filtered):.0%}")

        # Display tickets
        for t in filtered:
            status_colors = {
                "resolved": ("#4ade80", "✅"),
                "escalated": ("#f87171", "⚠️"),
                "open": ("#fbbf24", "🔄"),
                "in_progress": ("#60a5fa", "⏳"),
                "closed": ("#8892b0", "🔒")
            }
            color, icon = status_colors.get(t.get("status", "open"), ("#fbbf24", "🔄"))

            with st.container():
                st.markdown(f"""
                <div class="ticket-row">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                        <div style="flex: 1;">
                            <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
                                <span style="color: {color}; font-size: 1.2rem;">{icon}</span>
                                <span style="font-family: monospace; color: #E20074; font-weight: 700; font-size: 1.1rem;">{t.get('ticket_id', 'N/A')}</span>
                                <span style="background: rgba(226,0,116,0.1); color: #E20074; padding: 0.15rem 0.5rem; border-radius: 20px; font-size: 0.7rem; font-weight: 600; text-transform: uppercase;">{t.get('intent', 'general')}</span>
                            </div>
                            <div style="color: #e2e8f0; margin-bottom: 0.3rem;"><strong>Customer:</strong> {t.get('customer_name', 'N/A')} ({t.get('customer_id', 'N/A')})</div>
                            <div style="color: #8892b0; font-size: 0.9rem; margin-bottom: 0.5rem;">📝 {t.get('message', 'No message')[:100]}...</div>
                            <div style="display: flex; gap: 1rem; font-size: 0.8rem; color: #8892b0;">
                                <span>📊 Confidence: {t.get('confidence', 0):.0%}</span>
                                <span>😊 Sentiment: {t.get('sentiment', 0):.2f}</span>
                                <span>⏱️ Time: {t.get('processing_time', 0)}s</span>
                            </div>
                        </div>
                        <div style="text-align: right;">
                            <div style="color: {color}; font-weight: 700; font-size: 0.85rem; text-transform: uppercase;">{t.get('status', 'open').upper()}</div>
                            <div style="color: #8892b0; font-size: 0.75rem; margin-top: 0.3rem;">{t.get('timestamp', 'N/A')[:10]}</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("📝 No tickets match your filters. Start a conversation in Live Chat to create tickets.")

# ==================== ANALYTICS PAGE ====================
elif page == "analytics":
    st.markdown("""
    <div class="hero-container">
        <div class="hero-title">📊 Advanced Analytics</div>
        <div class="hero-subtitle">Deep insights into AI agent performance</div>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.orchestrator:
        stats = st.session_state.orchestrator.get_system_stats()

        if stats and stats.get("agents"):
            # Agent performance cards
            st.markdown('<div class="section-header">🤖 Agent Performance<div class="section-line"></div></div>', unsafe_allow_html=True)

            agent_cols = st.columns(len(stats["agents"]))
            for i, (name, metrics) in enumerate(stats["agents"].items()):
                with agent_cols[i]:
                    efficiency = (metrics["tickets_resolved"] / metrics["tickets_handled"] * 100) if metrics["tickets_handled"] > 0 else 0
                    st.markdown(f"""
                    <div class="agent-card agent-status-active">
                        <div style="font-weight: 700; color: #E20074; margin-bottom: 0.5rem;">{metrics['agent_name']}</div>
                        <div style="font-size: 2rem; font-weight: 800; color: white;">{metrics['tickets_handled']}</div>
                        <div style="font-size: 0.75rem; color: #8892b0; margin-bottom: 0.5rem;">Tickets Handled</div>
                        <div style="display: flex; justify-content: space-between; font-size: 0.8rem;">
                            <span style="color: #4ade80;">✅ {metrics['tickets_resolved']}</span>
                            <span style="color: #f87171;">⚠️ {metrics['tickets_escalated']}</span>
                        </div>
                        <div style="margin-top: 0.5rem; background: rgba(255,255,255,0.05); border-radius: 8px; padding: 0.3rem;">
                            <div style="font-size: 0.7rem; color: #8892b0;">Efficiency</div>
                            <div style="font-weight: 700; color: {'#4ade80' if efficiency > 80 else '#fbbf24' if efficiency > 50 else '#f87171'};">{efficiency:.0f}%</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

            # Performance chart
            st.markdown('<div class="section-header">📈 Performance Trends<div class="section-line"></div></div>', unsafe_allow_html=True)

            agent_data = []
            for name, metrics in stats["agents"].items():
                agent_data.append({
                    "Agent": metrics["agent_name"],
                    "Handled": metrics["tickets_handled"],
                    "Resolved": metrics["tickets_resolved"],
                    "Escalated": metrics["tickets_escalated"],
                    "Avg Response (s)": round(metrics["avg_response_time"], 2)
                })

            df = pd.DataFrame(agent_data)

            fig = make_subplots(rows=1, cols=2, subplot_titles=("Ticket Volume", "Response Time"))

            fig.add_trace(
                go.Bar(name="Handled", x=df["Agent"], y=df["Handled"], marker_color="#E20074"),
                row=1, col=1
            )
            fig.add_trace(
                go.Bar(name="Resolved", x=df["Agent"], y=df["Resolved"], marker_color="#4ade80"),
                row=1, col=1
            )
            fig.add_trace(
                go.Bar(name="Escalated", x=df["Agent"], y=df["Escalated"], marker_color="#f87171"),
                row=1, col=1
            )

            fig.add_trace(
                go.Scatter(x=df["Agent"], y=df["Avg Response (s)"], mode="lines+markers",
                          line=dict(color="#60a5fa", width=3), marker=dict(size=10)),
                row=1, col=2
            )

            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='#e2e8f0',
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=-0.2),
                height=400
            )

            st.plotly_chart(fig, use_container_width=True)

            # Escalation queue
            st.markdown('<div class="section-header">⚠️ Escalation Queue<div class="section-line"></div></div>', unsafe_allow_html=True)
            queue_count = stats.get("escalation_queue", 0)
            st.metric("Pending Escalations", queue_count)
    else:
        st.error("AI Engine not initialized")

# ==================== AGENTS PAGE ====================
elif page == "agents":
    st.markdown("""
    <div class="hero-container">
        <div class="hero-title">🤖 Agent Swarm</div>
        <div class="hero-subtitle">Intelligent multi-agent orchestration</div>
    </div>
    """, unsafe_allow_html=True)

    agents_info = [
        ("🎯", "Ingestion Agent", "Receives and preprocesses all customer messages", "general"),
        ("🔍", "Classifier Agent", "Determines customer intent using NLP", "general"),
        ("💰", "Billing Agent", "Handles billing, payments, and plan queries", "billing"),
        ("📡", "Technical Agent", "Resolves network, device, and SIM issues", "technical"),
        ("😊", "Retention Agent", "Prevents churn with personalized offers", "retention"),
        ("🚨", "Escalation Agent", "Routes complex cases to human specialists", "escalation"),
        ("✨", "Formatter Agent", "Personalizes and formats final responses", "general")
    ]

    for emoji, name, desc, category in agents_info:
        col1, col2 = st.columns([1, 4])
        with col1:
            st.markdown(f"<div style='font-size: 3rem; text-align: center;'>{emoji}</div>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="agent-card" style="margin-bottom: 1rem;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <div style="font-size: 1.2rem; font-weight: 700; color: #E20074;">{name}</div>
                        <div style="color: #8892b0; font-size: 0.9rem; margin-top: 0.3rem;">{desc}</div>
                    </div>
                    <span style="background: rgba(226,0,116,0.1); color: #E20074; padding: 0.3rem 0.8rem; border-radius: 20px; font-size: 0.75rem; font-weight: 600; text-transform: uppercase;">{category}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Architecture diagram
    st.markdown('<div class="section-header">🏗️ System Architecture<div class="section-line"></div></div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="background: linear-gradient(145deg, rgba(255,255,255,0.03) 0%, rgba(255,255,255,0.01) 100%); border: 1px solid rgba(255,255,255,0.06); border-radius: 20px; padding: 2rem; text-align: center;">
        <div style="display: flex; flex-direction: column; align-items: center; gap: 1rem;">
            <div style="background: linear-gradient(135deg, #3b82f6, #1d4ed8); padding: 1rem 2rem; border-radius: 12px; color: white; font-weight: 600;">👤 Customer Message</div>
            <div style="color: #E20074; font-size: 1.5rem;">↓</div>
            <div style="background: linear-gradient(135deg, #E20074, #be185d); padding: 1rem 2rem; border-radius: 12px; color: white; font-weight: 600;">🎯 Ingestion Agent</div>
            <div style="color: #E20074; font-size: 1.5rem;">↓</div>
            <div style="background: linear-gradient(135deg, #a78bfa, #7c3aed); padding: 1rem 2rem; border-radius: 12px; color: white; font-weight: 600;">🔍 Classifier Agent</div>
            <div style="color: #E20074; font-size: 1.5rem;">↓</div>
            <div style="display: flex; gap: 1rem; flex-wrap: wrap; justify-content: center;">
                <div style="background: linear-gradient(135deg, #fbbf24, #f59e0b); padding: 0.8rem 1.5rem; border-radius: 12px; color: white; font-weight: 600; font-size: 0.9rem;">💰 Billing</div>
                <div style="background: linear-gradient(135deg, #60a5fa, #3b82f6); padding: 0.8rem 1.5rem; border-radius: 12px; color: white; font-weight: 600; font-size: 0.9rem;">📡 Technical</div>
                <div style="background: linear-gradient(135deg, #4ade80, #22c55e); padding: 0.8rem 1.5rem; border-radius: 12px; color: white; font-weight: 600; font-size: 0.9rem;">😊 Retention</div>
            </div>
            <div style="color: #E20074; font-size: 1.5rem;">↓</div>
            <div style="background: linear-gradient(135deg, #f87171, #ef4444); padding: 1rem 2rem; border-radius: 12px; color: white; font-weight: 600;">🚨 Escalation (if needed)</div>
            <div style="color: #E20074; font-size: 1.5rem;">↓</div>
            <div style="background: linear-gradient(135deg, #E20074, #be185d); padding: 1rem 2rem; border-radius: 12px; color: white; font-weight: 600;">✨ Formatter Agent → Response</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ==================== SYSTEM PAGE ====================
elif page == "system":
    st.markdown("""
    <div class="hero-container">
        <div class="hero-title">⚙️ System Status</div>
        <div class="hero-subtitle">Platform diagnostics and configuration</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="agent-card">
            <div style="font-weight: 700; color: #E20074; margin-bottom: 1rem; font-size: 1.1rem;">🔍 Environment</div>
        </div>
        """, unsafe_allow_html=True)

        nvidia_key = os.environ.get('NVIDIA_API_KEY', '')
        st.write(f"NVIDIA_API_KEY: {'✅ Configured' if nvidia_key else '❌ Missing'}")
        st.write(f"NVIDIA_BASE_URL: {os.environ.get('NVIDIA_BASE_URL', 'Not Set')}")
        st.write(f"Python Version: {sys.version.split()[0]}")
        st.write(f"Working Directory: {os.getcwd()}")

    with col2:
        st.markdown("""
        <div class="agent-card">
            <div style="font-weight: 700; color: #E20074; margin-bottom: 1rem; font-size: 1.1rem;">🤖 Orchestrator Status</div>
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.orchestrator:
            st.success("✅ Orchestrator initialized successfully")
            st.write(f"Total Tickets: {len(st.session_state.tickets_db)}")
            st.write(f"Chat Messages: {len(st.session_state.chat_history)}")
        else:
            st.error(f"❌ Failed to initialize")
            if st.session_state.api_error:
                st.code(st.session_state.api_error)
            if st.button("🔄 Retry Initialization"):
                with st.spinner("Retrying..."):
                    init_orchestrator()
                st.rerun()

    # Knowledge base status
    st.markdown('<div class="section-header">📚 Knowledge Base Status<div class="section-line"></div></div>', unsafe_allow_html=True)

    kb_cols = st.columns(3)
    categories = ["billing", "technical", "retention"]

    for i, cat in enumerate(categories):
        with kb_cols[i]:
            kb_path = Path(__file__).parent / "knowledge_base" / cat / "documents.json"
            exists = kb_path.exists()
            st.markdown(f"""
            <div class="agent-card" style="text-align: center;">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">{'✅' if exists else '❌'}</div>
                <div style="font-weight: 700; color: #E20074;">{cat.title()}</div>
                <div style="color: #8892b0; font-size: 0.8rem;">{'Documents loaded' if exists else 'Not found'}</div>
            </div>
            """, unsafe_allow_html=True)

    if st.button("🔄 Full System Refresh"):
        st.session_state.orchestrator = None
        st.session_state.api_ready = False
        st.rerun()
