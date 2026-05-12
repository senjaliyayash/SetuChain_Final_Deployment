import streamlit as st
import joblib
import pandas as pd
from blockchain import Blockchain
import qrcode
import cv2
import numpy as np
import json
from PIL import Image
import uuid
import hashlib
import os
import pycountry
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet
from streamlit_option_menu import option_menu
import altair as alt

# --- ML MODELS LOAD ---
try:
    ml_model = joblib.load("model.pkl")
    ml_scaler = joblib.load("scaler.pkl")
except:
    ml_model = None
    ml_scaler = None

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Supply Chain Pro", layout="wide", page_icon="📦", initial_sidebar_state="collapsed")

# --- ENTERPRISE DASHBOARD CSS ---
def apply_custom_css():
    st.markdown("""
    
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

    :root { color-scheme: light; }

    /* Global Typography & Core Background */
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
        background-color: #f8fafc !important;
        color: #0f172a;
    }
    .stApp { background-color: #f8fafc !important; }

    /* Typography Polish */
    h1, h2, h3, h4, h5, h6 { color: #0f172a !important; font-weight: 700; letter-spacing: -0.02em; }
    p, label, .stMarkdown { color: #334155 !important; line-height: 1.6; }

    /* CUSTOM KPI CARDS */
    .kpi-container {
        display: flex;
        gap: 24px;
        margin-bottom: 30px;
        flex-wrap: wrap;
    }
    .kpi-card {
        flex: 1;
        min-width: 220px;
        padding: 26px;
        border-radius: 20px;
        color: white;
        box-shadow: 0 10px 25px -5px rgba(0,0,0,0.1);
        display: flex;
        flex-direction: column;
        justify-content: center;
        position: relative;
        overflow: hidden;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
    .kpi-card::after {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0; bottom: 0;
        background: linear-gradient(135deg, rgba(255,255,255,0.3) 0%, rgba(255,255,255,0) 100%);
        pointer-events: none;
    }
    .kpi-card::before {
        content: '';
        position: absolute;
        top: -50%; left: -50%; width: 200%; height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.15) 0%, transparent 60%);
        transform: rotate(45deg);
        pointer-events: none;
    }
    .kpi-card:hover { 
        transform: translateY(-8px) scale(1.03); 
        box-shadow: 0 25px 35px -10px rgba(0,0,0,0.25);
    }
    .kpi-title { font-size: 1.1rem; font-weight: 600; opacity: 0.95; margin-bottom: 8px; z-index: 1; text-transform: uppercase; letter-spacing: 0.05em;}
    .kpi-value { font-size: 3rem; font-weight: 800; margin: 0; color: white !important; z-index: 1; letter-spacing: -2px; line-height: 1.1;}
    .kpi-sub { font-size: 0.9rem; font-weight: 500; opacity: 0.9; margin-top: 8px; z-index: 1; background: rgba(0,0,0,0.15); padding: 4px 10px; border-radius: 20px; display: inline-block; width: fit-content;}
    
    .bg-yellow { background: linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%); }
    .bg-purple { background: linear-gradient(135deg, #8b5cf6 0%, #c084fc 100%); }
    .bg-green  { background: linear-gradient(135deg, #10b981 0%, #34d399 100%); }
    .bg-red    { background: linear-gradient(135deg, #ef4444 0%, #f87171 100%); }

    /* Ultra-Modern Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #4f46e5 0%, #6366f1 100%) !important; 
        color: #ffffff !important;
        border-radius: 10px !important;
        border: none !important;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        letter-spacing: 0.02em;
        width: 100%;
        box-shadow: 0 4px 15px -3px rgba(79, 70, 229, 0.4);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important; 
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #4338ca 0%, #4f46e5 100%) !important; 
        transform: translateY(-3px); 
        box-shadow: 0 8px 20px -5px rgba(79, 70, 229, 0.5);
    }
    
    /* Secondary/Action Buttons (e.g. Download) */
    div[data-testid="stDownloadButton"] > button {
        background: #ffffff !important; 
        color: #4f46e5 !important;
        border: 2px solid #e0e7ff !important;
        box-shadow: 0 2px 5px rgba(0,0,0,0.02);
    }
    div[data-testid="stDownloadButton"] > button:hover { 
        background: #e0e7ff !important; 
        border-color: #c7d2fe !important;
    }

    /* Elevated Containers & Glassmorphism */
    div[data-testid="stVerticalBlock"] > div.stContainer > div {
        background: rgba(255, 255, 255, 0.95) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(226, 232, 240, 0.8) !important;
        border-radius: 16px !important;
        box-shadow: 0 10px 30px -10px rgba(15, 23, 42, 0.05); 
        padding: 24px;
        transition: box-shadow 0.3s ease;
    }
    div[data-testid="stVerticalBlock"] > div.stContainer > div:hover {
        box-shadow: 0 15px 40px -10px rgba(15, 23, 42, 0.08); 
    }

    /* Refined Expanders */
    div[data-testid="stExpander"] {
        background-color: #ffffff !important;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        margin-bottom: 16px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.02);
        overflow: hidden;
    }
    div[data-testid="stExpander"] summary {
        font-weight: 600;
        padding: 16px 20px;
        background-color: #f8fafc;
        color: #1e293b !important;
        transition: background-color 0.2s ease;
    }
    div[data-testid="stExpander"] summary:hover { background-color: #f1f5f9; }

    /* Forms & Inputs with Focus Rings */
    div[data-baseweb="input"] > div, 
    div[data-baseweb="select"] > div,
    .stTextInput>div>div>input, 
    .stNumberInput>div>div>input {
        background-color: #f8fafc !important; 
        color: #0f172a !important; 
        -webkit-text-fill-color: #0f172a !important;
        border-radius: 10px !important;
        border: 1.5px solid #cbd5e1 !important; 
        transition: all 0.2s ease;
        padding: 12px;
    }
    div[data-baseweb="input"] > div:focus-within, 
    div[data-baseweb="select"] > div:focus-within {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.2) !important;
        background-color: #ffffff !important;
    }

    /* Dashboard Profile Card */
    .profile-card {
        padding: 24px;
        border-radius: 16px;
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        text-align: center;
        margin-bottom: 24px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.03);
    }
    .profile-avatar {
        width: 72px;
        height: 72px;
        background: linear-gradient(135deg, #4f46e5 0%, #6366f1 100%);
        color: #ffffff !important;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 32px;
        font-weight: 800;
        margin: 0 auto 15px auto;
        box-shadow: 0 8px 15px -3px rgba(79, 70, 229, 0.3);
    }

    /* Sticky Navbar Enhancement */
    div.element-container:has(iframe[title="streamlit_option_menu.option_menu"]) {
        position: sticky !important;
        top: 2.5rem !important;
        z-index: 999 !important;
        padding-bottom: 12px;
        background: rgba(248, 250, 252, 0.85); 
        backdrop-filter: blur(12px);
        border-bottom: 1px solid rgba(226, 232, 240, 0.5);
    }
    
    /* Elegant Side Panel Details */
    .detail-title {
        font-size: 1.5rem;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 8px;
        border-bottom: 2px solid #f1f5f9;
        padding-bottom: 15px;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .detail-badge {
        padding: 6px 12px;
        border-radius: 8px;
        font-size: 0.85rem;
        font-weight: 700;
        background-color: #f1f5f9;
        color: #334155;
        border: 1px solid #cbd5e1;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
    }
    .detail-section-header {
        font-size: 1.1rem;
        font-weight: 800;
        color: #1e293b;
        margin-top: 30px;
        margin-bottom: 16px;
        padding-bottom: 8px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        border-bottom: 2px solid #e2e8f0;
        display: inline-block;
    }
    .detail-data-row {
        margin-bottom: 14px;
        font-size: 1rem;
        background: #f8fafc;
        padding: 12px 16px;
        border-radius: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border: 1px solid transparent;
        transition: border-color 0.2s;
    }
    .detail-data-row:hover { border-color: #cbd5e1; }
    .detail-label { color: #64748b; font-weight: 600; }
    .detail-value { color: #0f172a; font-weight: 700; }
    
    /* GORGEOUS MODERN DATA TABLE */
    .modern-table-wrapper {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        box-shadow: 0 10px 25px -5px rgba(0,0,0,0.05);
        overflow: hidden; /* Important for rounding corners of the table inside */
        margin-bottom: 30px;
    }
    .modern-table {
        width: 100%;
        border-collapse: collapse;
        text-align: left;
    }
    .modern-table th {
        background-color: #f8fafc;
        color: #475569;
        font-weight: 700;
        font-size: 0.85rem;
        padding: 18px 24px;
        border-bottom: 2px solid #e2e8f0;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .modern-table td {
        padding: 18px 24px;
        color: #1e293b;
        font-weight: 500;
        font-size: 0.95rem;
        border-bottom: 1px solid #f1f5f9;
        vertical-align: middle;
        transition: background-color 0.2s;
    }
    .modern-table tr:hover td { background-color: #f8fafc; cursor: pointer; }
    .modern-table tr:last-child td { border-bottom: none; }
    
    /* Data Entity Pills */
    .status-pill {
        padding: 8px 14px;
        border-radius: 24px;
        font-size: 0.8rem;
        font-weight: 700;
        display: inline-block;
        box-shadow: inset 0 0 0 1px rgba(0,0,0,0.05);
    }
    .pill-delivered { background-color: #dcfce7; color: #166534; }
    .pill-transit { background-color: #fef9c3; color: #854d0e; }
    .pill-shipped { background-color: #dbeafe; color: #1e40af; }
    .pill-default { background-color: #f1f5f9; color: #475569; }
    
    /* Scrollbar Polish */
    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: #f1f5f9; border-radius: 8px; }
    ::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 8px; }
    ::-webkit-scrollbar-thumb:hover { background: #94a3b8; }
    </style>

    """, unsafe_allow_html=True)

apply_custom_css()

# --- DATABASE CONNECTION ---
from pymongo import MongoClient

try:
    mongo_client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
    db = mongo_client["scm_db"]
    users_col = db["users_collection"]
except Exception as e:
    st.error(f"Database connection failed: {e}")
    st.stop()

def load_users(): 
    try:
        data = {}
        for x in users_col.find():
            data[x["username"]] = {"password": x["password"], "role": x["role"]}
        return data
    except:
        return {}

def save_users(users):
    try:
        users_col.delete_many({})
        docs = []
        for k, v in users.items():
            docs.append({"username": k, "password": v["password"], "role": v["role"]})
        if docs:
            users_col.insert_many(docs)
    except:
        pass

def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

users_db = load_users()

# Session Persistence Check
if not st.session_state.logged_in and "session_user" in st.query_params:
    q_user = st.query_params["session_user"]
    if q_user in users_db:
        st.session_state.logged_in = True
        st.session_state.user = q_user
        user_data = users_db[q_user]
        st.session_state.role = user_data.get("role", "Retailer") if isinstance(user_data, dict) else "Retailer"

# Ensure admin exists
if "admin" not in users_db:
    users_db["admin"] = {"password": hash_password("admin"), "role": "Admin"}
    save_users(users_db)

# --- AUTHENTICATION SCREEN ---
if not st.session_state.logged_in:
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown("""
        <div style="text-align: center; margin-bottom: 30px;">
            <div style="font-size: 3rem; margin-bottom: 10px;">📦</div>
            <h1 style='font-weight: 800; margin-bottom: 5px; color: #0f172a;'>Supply Chain Pro</h1>
            <p style='font-size: 1.1rem; color: #475569;'>Secure, Transparent, and Trackable Platform</p>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🔐 Sign In", "📝 Create Account"])
        
        with tab1:
            with st.form("login_form", clear_on_submit=False):
                st.markdown("<h4 style='margin-top: 0;'>Account Login</h4>", unsafe_allow_html=True)
                u = st.text_input("Username", placeholder="Enter your username")
                p = st.text_input("Password", type="password", placeholder="••••••••")
                st.markdown("<br>", unsafe_allow_html=True)
                submit_login = st.form_submit_button("Sign In to Portal")
                
                if submit_login:
                    user_data = users_db.get(u)
                    
                    if user_data:
                        if isinstance(user_data, dict):
                            valid = (user_data["password"] == hash_password(p))
                            role = user_data.get("role", "Retailer")
                        else:
                            valid = (user_data == hash_password(p))
                            role = "Retailer"
                            
                        if valid:
                            st.session_state.logged_in = True
                            st.session_state.user = u
                            st.session_state.role = role
                            st.query_params["session_user"] = u
                            st.rerun()
                        else:
                            st.error("Invalid credentials.")
                    else:
                        st.error("Invalid credentials.")
                        
        with tab2:
            with st.form("signup_form", clear_on_submit=False):
                st.markdown("<h4 style='margin-top: 0;'>New Registration</h4>", unsafe_allow_html=True)
                new_u = st.text_input("New Username")
                new_p = st.text_input("New Password", type="password")
                role_choice = st.selectbox("Assign Organizational Role", ["Manufacturer", "Retailer"])
                st.markdown("<br>", unsafe_allow_html=True)
                submit_signup = st.form_submit_button("Register Account")
                
                if submit_signup:
                    if new_u in users_db:
                        st.warning("Username already exists.")
                    elif not new_u or not new_p:
                        st.warning("Please fill all required fields.")
                    else:
                        users_db[new_u] = {"password": hash_password(new_p), "role": role_choice}
                        save_users(users_db)
                        st.success("Account successfully created! You may now sign in.")
    st.stop()

# --- PREPARE DATA ---
retailers_list = []
for k, v in users_db.items():
    if isinstance(v, dict) and v.get("role") == "Retailer":
        retailers_list.append(k)

if "bc" not in st.session_state:
    st.session_state.bc = Blockchain()

st.session_state.bc.chain = st.session_state.bc.load_chain()
bc = st.session_state.bc

# --- SIDEBAR COMPONENT ---
with st.sidebar:
    st.markdown(f"""
    <div class="profile-card">
        <div class="profile-avatar">{st.session_state.user[0].upper()}</div>
        <h3 style="margin: 0; font-weight: 700; color: #0f172a;">{st.session_state.user}</h3>
        <p style="margin: 5px 0 0 0; font-size: 0.9rem; font-weight: 600; color: #1d4ed8;">{st.session_state.role} Portal</p>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

# Role-based menus
if st.session_state.role == "Admin":
    menu_options = ["Overview", "All System Products", "Blockchain Ledger", "Account Settings"]
    menu_icons = ["speedometer2", "list-ul", "grid-3x3", "gear"]
elif st.session_state.role == "Manufacturer":
    menu_options = ["Overview", "Product Management", "My Products", "Account Settings"]
    menu_icons = ["speedometer2", "plus-circle", "box-seam", "gear"]
else: # Retailer
    menu_options = ["Overview", "My Purchases", "QR Scanner", "Account Settings"]
    menu_icons = ["speedometer2", "box-seam", "upc-scan", "gear"]

# --- RENDER STICKY TOP NAVBAR WITH LOGO ---
menu = option_menu(
    menu_title="📦 Supply Chain Pro",  
    options=menu_options,
    icons=menu_icons,
    default_index=0,
    orientation="horizontal",
    styles={
        "container": {
            "padding": "0!important", 
            "background-color": "#ffffff", 
            "border": "1px solid #cbd5e1", 
            "border-radius": "8px", 
            "box-shadow": "0 4px 10px rgba(0,0,0,0.05)",
            "max-width": "100%",
            "margin": "0"
        },
        "menu-title": {
            "color": "#0f172a", 
            "font-weight": "800", 
            "font-size": "1.3rem",
            "padding-left": "20px",
            "margin-right": "auto" 
        },
        "icon": {
            "color": "#475569", 
            "font-size": "16px"
        },
        "nav-link": {
            "font-size": "14px", 
            "text-align": "center", 
            "margin":"0px", 
            "color": "#0f172a", 
            "font-weight": "600", 
            "--hover-color": "#f1f5f9"
        },
        "nav-link-selected": {
            "background-color": "#1d4ed8", 
            "color": "#ffffff", 
            "font-weight": "700"
        }
    }
)

with st.sidebar:
    st.divider()
    auto_sync = st.toggle("🔄 Live Auto-Sync (10s)", value=False, help="Automatically checks the blockchain for new nodes every 10 seconds.")
    if auto_sync:
        st.components.v1.html(
            """
            <script>
                setTimeout(function() {
                    window.parent.location.reload();
                }, 10000);
            </script>
            """,
            height=0
        )
        
    st.markdown("<br><br><br><br>", unsafe_allow_html=True) 
    if st.button("🚪 Log out", use_container_width=True):
        st.session_state.logged_in = False
        if "session_user" in st.query_params:
            del st.query_params["session_user"]
        st.rerun()

# --- HELPER FUNCTIONS ---
def generate_pdf(product):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer) 
    styles = getSampleStyleSheet()
    items = []
    items.append(Paragraph("<b>Supply Chain Origin Report</b>", styles["Heading1"]))
    items.append(Spacer(1, 10))
    for k, v in product.items():
        if k != "history": 
            items.append(Paragraph(f"<b>{k.replace('_', ' ').title()}:</b> {v}", styles["Normal"]))
    items.append(Spacer(1, 20))
    qr = qrcode.make(json.dumps({"product_id": product["product_id"]}))
    temp = f"temp_{product['product_id']}.png"
    qr.save(temp)
    items.append(RLImage(temp, width=120, height=120))
    doc.build(items)
    buffer.seek(0)
    if os.path.exists(temp): os.remove(temp)
    return buffer

def predict_risk(prod_block):
    if ml_model is None or ml_scaler is None:
        return None, 0.0
    
    amount = float(prod_block.get('amount', 0))
    qty = int(prod_block.get('quantity', 0))
    
    payment_str = prod_block.get('payment', 'Pending')
    if payment_str == 'Paid': p_val = 1
    elif payment_str == 'Overdue': p_val = -1
    else: p_val = 0
    
    status_str = prod_block.get('status', 'Shipped')
    if status_str == 'Delivered': s_val = 0
    else: s_val = 1
    
    mismatch = 0
    time_to_del = 7 
    if status_str == 'Customs Hold': 
        time_to_del = 14
        s_val = 1
        
    features = pd.DataFrame([{
        "Quantity Mismatch": mismatch,
        "Time to Delivery": time_to_del,
        "Order Amount": amount,
        "Quantity Shipped": qty,
        "Payment Status": p_val,
        "Order Status": s_val
    }])
    
    f_scaled = ml_scaler.transform(features)
    
    pred = ml_model.predict(f_scaled)[0]
    prob = ml_model.predict_proba(f_scaled)[0][1]
    return pred, prob

def render_beautiful_table(df):
    """Generates a stunning HTML table matching the reference design, now using Rupees."""
    if df.empty:
        st.info("No data available to display.")
        return
        
    html = '<div class="modern-table-wrapper"><table class="modern-table"><thead><tr>'
    
    # Headers
    for col in df.columns:
        html += f"<th>{col.replace('_', ' ')}</th>"
    html += "</tr></thead><tbody>"
    
    # Rows
    for _, row in df.iterrows():
        html += "<tr>"
        for col in df.columns:
            val = row[col]
            if col.lower() == 'status':
                badge_class = "pill-default"
                if val == "Delivered": badge_class = "pill-delivered"
                elif val == "In Transit": badge_class = "pill-transit"
                elif val == "Shipped": badge_class = "pill-shipped"
                html += f"<td><span class='status-pill {badge_class}'>● {val}</span></td>"
            elif col.lower() in ['amount', 'price']:
                # Replaced $ with ₹
                try: html += f"<td><b>₹{float(val):,.2f}</b></td>"
                except: html += f"<td>{val}</td>"
            elif col.lower() == 'product_id':
                html += f"<td><span style='color: #1d4ed8; font-weight: 600;'>{val}</span></td>"
            else:
                html += f"<td>{val}</td>"
        html += "</tr>"
        
    html += "</tbody></table></div>"
    st.markdown(html, unsafe_allow_html=True)

def render_detail_panel(prod_block):
    """Renders the right-side detail panel mimicking the reference image."""
    with st.container(border=True):
        pid = prod_block['product_id']
        status = prod_block.get('status', 'Unknown')
        
        st.markdown(f"""
        <div class="detail-title">
            Order {pid} <span class="detail-badge">{status}</span>
        </div>
        """, unsafe_allow_html=True)
        
        tab_ship, tab_ai, tab_block, tab_docs = st.tabs(["Shipping", "AI Risk Analysis", "Blockchain", "Documentation"])
        
        with tab_ship:
            st.markdown("<div class='detail-section-header'>Shipping Information</div>", unsafe_allow_html=True)
            orig_country = prod_block.get('origin_country', 'N/A')
            orig_state = prod_block.get('origin_state', 'N/A')
            dest_country = prod_block.get('country', 'N/A')
            dest_state = prod_block.get('state', 'N/A')
            st.markdown(f"""
                <div class="detail-data-row"><span class="detail-label">🛫 Origin (Supplier):</span> <span class="detail-value">{prod_block.get('supplier', 'N/A')}</span></div>
                <div class="detail-data-row"><span class="detail-label">Origin Location:</span> <span class="detail-value">{orig_state}, {orig_country}</span></div>
                <div class="detail-data-row"><span class="detail-label">🛬 Destination (Buyer):</span> <span class="detail-value">{prod_block.get('buyer', 'N/A')}</span></div>
                <div class="detail-data-row"><span class="detail-label">Destination Location:</span> <span class="detail-value">{dest_state}, {dest_country}</span></div>
            """, unsafe_allow_html=True)
            
            st.markdown("<div class='detail-section-header'>Order Information</div>", unsafe_allow_html=True)
            st.markdown(f"""
                <div class="detail-data-row"><span class="detail-label">Commodity:</span> <span class="detail-value">{prod_block.get('product_name', 'N/A')}</span></div>
                <div class="detail-data-row"><span class="detail-label">Category:</span> <span class="detail-value">{prod_block.get('category', 'N/A')}</span></div>
                <div class="detail-data-row"><span class="detail-label">Quantity:</span> <span class="detail-value">{prod_block.get('quantity', 0)} Units</span></div>
                <div class="detail-data-row"><span class="detail-label">Total Value:</span> <span class="detail-value" style="color: #10b981;">₹{prod_block.get('amount', 0):,.2f}</span></div>
                <div class="detail-data-row"><span class="detail-label">Payment:</span> <span class="detail-value">{prod_block.get('payment', 'N/A')}</span></div>
            """, unsafe_allow_html=True) # Replaced $ with ₹ here too
            
        with tab_ai:
            st.markdown("<div class='detail-section-header'>Machine Learning Risk Assessment</div>", unsafe_allow_html=True)
            pred, prob = predict_risk(prod_block)
            
            if pred is None:
                st.warning("⚠️ Prediction models (model.pkl / scaler.pkl) could not be loaded. Please ensure models are trained.")
            else:
                risk_level = "High Risk" if pred == 1 else "Low Risk"
                color = "#ef4444" if pred == 1 else "#10b981"
                
                st.markdown(f"""
                <div style="padding: 20px; border-radius: 8px; border: 1px solid {color}; background-color: {color}10; text-align: center; margin-bottom: 15px;">
                    <h3 style="color: {color}; margin: 0; font-weight: 800;">{risk_level}</h3>
                    <p style="margin: 5px 0 0 0; font-size: 1.1rem; color: #0f172a;">Risk Probability: <strong>{prob*100:.1f}%</strong></p>
                </div>
                """, unsafe_allow_html=True)
                
                if pred == 1:
                    st.info("💡 **Recommendation:** Flagged for potential delay or payment issue. Audit shipment path and verify supplier.")
                else:
                    st.success("💡 **Recommendation:** Status is optimal. Expected to proceed securely on schedule.")
            
        with tab_block:
            st.markdown("<div class='detail-section-header'>Immutable Tracking History</div>", unsafe_allow_html=True)
            history = prod_block.get("history", [])
            if not history:
                st.info("Origin block verified. No physical sub-block movement recorded yet.")
            else:
                for i, h in enumerate(history):
                    timestamp = h.get('time', 'Unknown Time')
                    updater = h.get('updated_by', 'System')
                    with st.expander(f"Step {i+1}: {timestamp} ({updater})", expanded=(i==len(history)-1)):
                        st.json(h)
                        
            if st.session_state.role in ["Manufacturer", "Admin", "Retailer"]:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("📍 Update Logistics Status", use_container_width=True, key=f"upd_{pid}"):
                    update_product_modal(selected_pid=pid)

        with tab_docs:
            st.markdown("<div class='detail-section-header'>Cryptographic Manifests</div>", unsafe_allow_html=True)
            pdf = generate_pdf(prod_block)
            st.download_button("📥 Download Official PDF Manifest", data=pdf, file_name=f"{pid}_manifest.pdf", mime="application/pdf", key=f"dl_{pid}", use_container_width=True)
            
            qr = qrcode.make(json.dumps({"product_id": pid}))
            buffer = BytesIO()
            qr.save(buffer, format="PNG")
            st.download_button("🎫 Download Check-In QR Tag", data=buffer.getvalue(), file_name=f"{pid}_qr.png", mime="image/png", key=f"rawqr_{pid}", use_container_width=True)


# Parse data
data = [b["data"] for b in bc.chain if "product_id" in b.get("data", {})] 

if st.session_state.role == "Manufacturer":
    user_data = [d for d in data if d.get("supplier") == st.session_state.user]
elif st.session_state.role == "Retailer":
    user_data = [d for d in data if d.get("buyer") == st.session_state.user]
else:
    user_data = data 

# --- MODALS ---
@st.dialog("📦 Mint New Product Asset")
def add_product_modal():
    st.markdown("Enter the origin details for the new product to hash it onto the ledger.")
    name = st.text_input("Product Name")
    
    available_categories = ["Electronics", "Pharmaceuticals", "Automotive", "Textiles", "Food & Bev", "General Logistics"]
    category = st.selectbox("Commodity Category", available_categories)
    
    col1, col2 = st.columns(2)
    with col1:
        supplier = st.session_state.user
        st.text_input("Origin Supplier", value=supplier, disabled=True)
    with col2:
        buyer = st.selectbox("Primary Buyer / Partner Target", [""] + sorted(retailers_list))

    col3, col4 = st.columns(2)
    with col3:
        quantity = st.number_input("Unit Quantity", min_value=1)
    with col4:
        amount = st.number_input("Total Valuation (₹)", min_value=0.0) # Replaced $ with ₹
        
    st.divider()
    col_orig, col_dest = st.columns(2)
    
    countries = [country.name for country in pycountry.countries]
    
    with col_orig:
        st.markdown("##### 🛫 Origin Facility")
        origin_country = st.selectbox("Origin Country", [""] + sorted(countries), key="orig_c")
        origin_states = []
        if origin_country:
            selected_country_code = pycountry.countries.get(name=origin_country).alpha_2
            subdivisions = pycountry.subdivisions.get(country_code=selected_country_code)
            origin_states = [sub.name for sub in subdivisions] if subdivisions else []
        origin_state = st.selectbox("Origin State / Province", [""] + sorted(origin_states), disabled=(not origin_states and origin_country != ""), key="orig_s")

    with col_dest:
        st.markdown("##### 🛬 Destination Checkpoint")
        country_selected = st.selectbox("Destination Country", [""] + sorted(countries), key="dest_c")
        states = []
        if country_selected:
            selected_country_code = pycountry.countries.get(name=country_selected).alpha_2
            subdivisions = pycountry.subdivisions.get(country_code=selected_country_code)
            states = [sub.name for sub in subdivisions] if subdivisions else []
        state_selected = st.selectbox("Destination State / Prov", [""] + sorted(states), disabled=(not states and country_selected != ""), key="dest_s")

    st.divider()
    col5, col6 = st.columns(2)
    with col5:
        status = st.selectbox("Initial Logistics Status", ["Shipped", "In Transit", "Delivered"])
    with col6:
        payment = st.selectbox("Payment Status", ["Paid", "Pending", "Overdue"])

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚀 Finalize & Mint to Blockchain"): 
        if not name or not buyer:
            st.error("Name and Buyer are required constraints.")
            return

        pid = "P-" + str(uuid.uuid4())[:8]
        bc.add_block({
            "type": "CREATE",
            "product_id": pid,
            "product_name": name,
            "category": category,
            "supplier": supplier,
            "buyer": buyer,
            "quantity": quantity,
            "amount": amount,
            "origin_country": origin_country,
            "origin_state": origin_state,
            "country": country_selected,
            "state": state_selected,
            "status": status,
            "payment": payment
        })
        st.success(f"Successfully Minted Block: {pid}")
        st.rerun()

@st.dialog("🚚 Append Status Update (Sub-Block)")
def update_product_modal(selected_pid=""):
    st.markdown("Log movement or status changes securely to the blockchain.")
    managed_pids = list(set([d["product_id"] for d in user_data]))
    default_idx = managed_pids.index(selected_pid) + 1 if selected_pid in managed_pids else 0
    
    pid = st.selectbox("Target Product ID", [""] + managed_pids, index=default_idx)
    
    st.markdown("##### 📍 New Telemetry")
    status = st.selectbox("Log New Condition", ["Shipped", "In Transit", "Delivered", "Customs Hold"])
    location = st.text_input("Current Facility Location / Code")

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("💾 Commit Sub-Block Update"): 
        if pid:
            success = bc.update_sub_block(pid, {
                "type": "UPDATE",
                "product_id": pid,
                "status": status,
                "location": location,
                "updated_by": st.session_state.user,
                "updater_role": st.session_state.role
            })
            if success:
                st.success("Successfully Appended Sub-Block securely.")
                st.rerun()
            else:
                st.error("Invalid Product ID. Not matching any origin block.")
        else:
            st.error("Provide a valid Product ID.")

@st.dialog("⚙️ Update Security Credentials")
def update_credentials_modal():
    st.info("Modify your login details securely below.")
    new_u = st.text_input("New Username (Leave blank to keep current)")
    new_p = st.text_input("New Password", type="password")
    
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Apply & Securely Relogin"):
        if not new_p:
            st.error("You must set a new password.")
        else:
            old_u = st.session_state.user
            target_u = new_u if new_u else old_u
            
            if target_u != old_u and target_u in users_db:
                st.error("That username is already taken. Please select another.")
                return
                
            role = users_db[old_u]["role"]
            
            if target_u != old_u:
                del users_db[old_u]
                
                for block in bc.chain:
                    data_obj = block.get("data", {})
                    if "product_id" in data_obj:
                        modified = False
                        if data_obj.get("supplier") == old_u:
                            data_obj["supplier"] = target_u
                            modified = True
                        if data_obj.get("buyer") == old_u:
                            data_obj["buyer"] = target_u
                            modified = True
                        
                        for h in data_obj.get("history", []):
                            if h.get("updated_by") == old_u:
                                h["updated_by"] = target_u
                                modified = True
                        
                        if modified:
                            block["data"] = data_obj
                bc.save_chain()
                
            users_db[target_u] = {"password": hash_password(new_p), "role": role}
            save_users(users_db)
            
            st.session_state.logged_in = False
            st.success("Credentials updated successfully! Returning to login...")
            st.rerun()


# --- DASHBOARD / OVERVIEW ---
if menu == "Overview":
    
    if not user_data:
        st.info("No activity found for your account infrastructure yet. Start by interacting with the ecosystem.")
    else:
        total_items = len(set([d["product_id"] for d in user_data]))
        active_volume = sum([d.get("quantity", 0) for d in user_data])
        total_value = sum([d.get("amount", 0.0) for d in user_data])
        
        high_risk_count = 0
        if ml_model is not None:
            for d in user_data:
                pred, _ = predict_risk(d)
                if pred == 1:
                    high_risk_count += 1
        
        st.markdown(f"""
        <div class="kpi-container">
            <div class="kpi-card bg-yellow">
                <div class="kpi-title">Total Shipments 📦</div>
                <div class="kpi-value">{total_items}</div>
                <div class="kpi-sub">Active ledger entities</div>
            </div>
            <div class="kpi-card bg-purple">
                <div class="kpi-title">Logistics Volume 📊</div>
                <div class="kpi-value">{active_volume:,}</div>
                <div class="kpi-sub">Total units tracked</div>
            </div>
            <div class="kpi-card bg-green">
                <div class="kpi-title">Monetary Pipeline 💵</div>
                <div class="kpi-value">₹{total_value:,.2f}</div>
                <div class="kpi-sub">Total financial payload</div>
            </div>
            <div class="kpi-card bg-red">
                <div class="kpi-title">Risk Flags ⚠️</div>
                <div class="kpi-value">{high_risk_count}</div>
                <div class="kpi-sub">ML Flagged Shipments</div>
            </div>
        </div>
        """, unsafe_allow_html=True) # Replaced $ with ₹ here
        
        df_full = pd.DataFrame(user_data)
        
        col_main, col_side = st.columns([1.8, 1])
        
        with col_main:
            st.markdown("<h4 style='font-weight: 700; color: #0f172a; margin-bottom: 15px;'>Recent Active Ledger</h4>", unsafe_allow_html=True)
            recent = user_data[-15:][::-1] 
            clean_recent = [{k:v for k,v in r.items() if k != "history"} for r in recent]
            df = pd.DataFrame(clean_recent)
            
            # Using the NEW Custom HTML Table
            df_display = df[["product_id", "product_name", "category", "quantity", "amount", "status"]].copy()
            render_beautiful_table(df_display)

        with col_side:
            with st.container(border=True):
                st.markdown("<h5 style='font-weight: 700; color: #0f172a; text-align: center;'>Operational Pipeline</h5>", unsafe_allow_html=True)
                if "status" in df_full.columns:
                    status_counts = df_full["status"].value_counts().reset_index()
                    status_counts.columns = ["Status", "Count"]
                    donut_chart = alt.Chart(status_counts).mark_arc(innerRadius=50).encode(
                        theta=alt.Theta(field="Count", type="quantitative"),
                        color=alt.Color(field="Status", type="nominal", scale=alt.Scale(range=['#1d4ed8', '#10b981', '#f59e0b', '#ef4444']), legend=alt.Legend(orient="bottom")),
                        tooltip=['Status', 'Count']
                    ).properties(height=260)
                    st.altair_chart(donut_chart, use_container_width=True)

            with st.container(border=True):
                st.markdown("<h5 style='font-weight: 700; color: #0f172a; text-align: center;'>Global Distribution</h5>", unsafe_allow_html=True)
                if "country" in df_full.columns:
                    country_counts = df_full["country"].value_counts().reset_index()
                    country_counts.columns = ["Country", "Count"]
                    bar_chart = alt.Chart(country_counts).mark_bar(color="#8b5cf6", cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
                        x=alt.X('Country', sort='-y', axis=alt.Axis(labelAngle=-45, title=None)),
                        y=alt.Y('Count', axis=alt.Axis(title=None)),
                        tooltip=['Country', 'Count']
                    ).properties(height=260)
                    st.altair_chart(bar_chart, use_container_width=True)

# --- MANUFACTURER UI ---
elif menu == "Product Management":
    st.markdown("<h2 style='font-weight: 800; color: #0f172a;'>Product Logistics Matrix</h2>", unsafe_allow_html=True)
    st.markdown("Originate new assets into the blockchain ecosystem, or update telemetry on currently moving artifacts.")
    
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("<h3 style='color:#1d4ed8;'>📦 Origin Setup</h3>", unsafe_allow_html=True)
            st.write("Generate a fresh, cryptographically verifiable product identifier.")
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("➕ Mint New Product Asset", use_container_width=True):
                add_product_modal()
                
    with c2:
        with st.container(border=True):
            st.markdown("<h3 style='color:#1d4ed8;'>🛰️ Traceability</h3>", unsafe_allow_html=True)
            st.write("Log physical movement or change destination status via sub-block appending.")
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🚚 Post Sub-Block Status Update", use_container_width=True):
                update_product_modal()

# --- ADMIN UI: ALL SYSTEM PRODUCTS ---
elif menu == "All System Products":
    st.markdown("<h2 style='font-weight: 800; color: #0f172a;'>Global Product Array</h2>", unsafe_allow_html=True)
    st.markdown("Enterprise master-detail view of all active ecosystem assets.")
    st.markdown("<br>", unsafe_allow_html=True)
    
    unique_pids = list(set([d["product_id"] for d in user_data]))
    
    if not unique_pids:
        st.info("The system holds zero assets assigned to this scope.")
    else:
        col_list, col_details = st.columns([1.8, 1.2])
        
        with col_list:
            st.markdown("<h4 style='color: #0f172a; margin-bottom: 10px;'>Master Ledger Items</h4>", unsafe_allow_html=True)
            df = pd.DataFrame(user_data)
            df_display = df[["product_id", "supplier", "buyer", "status", "quantity", "amount"]].copy()
            
            # Using the NEW Custom HTML Table
            render_beautiful_table(df_display)
            
        with col_details:
            selected_pid = st.selectbox("Select Asset ID to View Details", [""] + unique_pids)
            if selected_pid:
                prod_block = next((d for d in user_data if d["product_id"] == selected_pid), None)
                if prod_block:
                    render_detail_panel(prod_block)
            else:
                with st.container(border=True):
                    st.info("👈 Select a Product ID from the dropdown to view its Blockchain Ledger and Shipping documentation.")


# --- COMMON INVENTORY VIEWS: MY PRODUCTS / MY PURCHASES ---
elif menu in ["My Products", "My Purchases"]:
    st.markdown(f"<h2 style='font-weight: 800; color: #0f172a;'>{menu}</h2>", unsafe_allow_html=True)

    unique_pids = list(set([d["product_id"] for d in user_data]))
    
    if not unique_pids:
        st.info("The system holds zero assets assigned to this scope.")
    else:
        col_list, col_details = st.columns([1.8, 1.2])
        
        with col_list:
            c1, c2 = st.columns([3, 1])
            with c1:
                st.markdown("<h4 style='color: #0f172a; margin-bottom: 10px;'>Active Orders</h4>", unsafe_allow_html=True)
            with c2:
                if st.session_state.role == "Retailer":
                    if st.button("🚚 Update Arrival", use_container_width=True):
                        update_product_modal()
            
            df = pd.DataFrame(user_data)
            df_display = df[["product_id", "product_name", "status", "quantity", "amount"]].copy()
            
            # Using the NEW Custom HTML Table
            render_beautiful_table(df_display)
            
        with col_details:
            selected_pid = st.selectbox("Select Order # to View Details", [""] + unique_pids)
            if selected_pid:
                prod_block = next((d for d in user_data if d["product_id"] == selected_pid), None)
                if prod_block:
                    render_detail_panel(prod_block)
            else:
                with st.container(border=True):
                    st.info("👈 Select an Order # from the dropdown above to view Shipping, Blockchain Tracking, and Documentation.")


# --- SETTINGS ---
elif menu == "Account Settings":
    st.markdown("<h2 style='font-weight: 800; color: #0f172a;'>Security & Configuration</h2>", unsafe_allow_html=True)
    st.markdown("Ensure your node portal stays secure.")
    
    with st.container(border=True):
        st.write(f"**Authenticated Node Identity:** `{st.session_state.user}`")
        st.write(f"**Network Authority Level:** `{st.session_state.role}`")
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔐 Modify Authentication Credentials", use_container_width=False):
            update_credentials_modal()

# --- LEDGER ---
elif menu == "Blockchain Ledger":
    st.markdown("<h2 style='font-weight: 800; color: #0f172a;'>Immutable Master Ledger</h2>", unsafe_allow_html=True)
    st.info("Direct administrator view of the cryptographic Master Chain and appended Sub-Block updates.")
    st.markdown("<br>", unsafe_allow_html=True)
    
    for b in bc.chain:
        timestamp = b.get('time', 'Genesis/Unknown Config')
        is_genesis = b["data"].get("msg") == "start"
        label = "Genesis Block" if is_genesis else f"Product Block: {b['data'].get('product_id')}"
        
        with st.expander(f"🔗 Block Sequence {b['index']} - {label}"):
            st.markdown(f"**Timestamping**: `{timestamp}`")
            st.markdown(f"**Previous Node Hash**: `{b.get('prev_hash','')}`")
            st.markdown(f"**Payload Integrity Hash Key**: `{b['hash']}`")
            st.divider()
            
            st.markdown("##### 🧱 Origin Payload Data")
            st.json({k: v for k,v in b["data"].items() if k != "history"})
            
            if not is_genesis and "history" in b["data"] and len(b["data"]["history"]) > 0:
                st.markdown("<br>##### 🔄 Nested Sub-Blocks (Updates)", unsafe_allow_html=True)
                for sub in b["data"]["history"]:
                    st.json(sub)

# --- SCANNER ---
elif menu == "QR Scanner":
    st.markdown("<h2 style='font-weight: 800; color: #0f172a;'>Manifest Check-In Scanner</h2>", unsafe_allow_html=True)
    st.markdown("Upload physical QR tracking codes retrieved from shipping containers to verify payload against the blockchain.")
    
    with st.container(border=True):
        file = st.file_uploader("Upload Digital Image of QR Capture", type=["png", "jpg", "jpeg"])

        if file:
            img = Image.open(file).convert("RGB")
            img = np.array(img)
            data_decoded, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
            
            if data_decoded:
                try:
                    pid = json.loads(data_decoded)["product_id"]
                    st.success(f"✅ Cryptographic Logistics Tag Confirmed: {pid}")
                    
                    global_block = next((d for d in data if d["product_id"] == pid), None)
                    if global_block:
                        # Security Check: Ensure the user is actually the supplier, buyer, or admin
                        if st.session_state.role == "Admin" or global_block.get('supplier') == st.session_state.user or global_block.get('buyer') == st.session_state.user:
                            st.markdown("<br>", unsafe_allow_html=True)
                            render_detail_panel(global_block)
                        else:
                            st.error("🔒 Unauthorized: You are not the assigned corporate entity (supplier or buyer) for this asset payload.")
                    else:
                        st.warning("Asset identifier not found crossing this specific network instance.")
                except:
                    st.error("Format violation. Invalid or corrupted container barcode.")