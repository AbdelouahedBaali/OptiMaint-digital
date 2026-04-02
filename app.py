import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# --- PAGE CONFIG ---
st.set_page_config(page_title="OptiMaint Pro", layout="wide", initial_sidebar_state="collapsed")

# --- TRANSLATION DICTIONARY ---
lang_dict = {
    "Login": {"en": "System Access", "fr": "Accès au Système", "ar": "دخول النظام"},
    "User": {"en": "Username", "fr": "Nom d'utilisateur", "ar": "اسم المستخدم"},
    "Pass": {"en": "Password", "fr": "Mot de passe", "ar": "كلمة المرور"},
    "Auth": {"en": "Authenticate", "fr": "S'authentifier", "ar": "تسجيل الدخول"},
    "Error": {"en": "Invalid credentials.", "fr": "Identifiants incorrects.", "ar": "بيانات الاعتماد غير صحيحة."},
    "Dashboard": {"en": "📊 Dashboard", "fr": "📊 Tableau de Bord", "ar": "📊 لوحة القيادة"},
    "WorkOrders": {"en": "📋 Work Orders", "fr": "📋 Ordres de Travail", "ar": "📋 أوامر العمل"},
    "Inventory": {"en": "📦 Inventory", "fr": "📦 Inventaire", "ar": "📦 المخزون"},
    "Assets": {"en": "⚙️ Assets", "fr": "⚙️ Actifs", "ar": "⚙️ الأصول"},
    "AI": {"en": "🧠 AI Analytics", "fr": "🧠 Analytique IA", "ar": "🧠 تحليلات الذكاء الاصطناعي"},
    "Logout": {"en": "🚪 Logout", "fr": "🚪 Déconnexion", "ar": "🚪 خروج"}
}

# --- SESSION STATE ---
if 'lang' not in st.session_state: st.session_state.lang = 'en'
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.role = ""

def t(key): return lang_dict.get(key, {}).get(st.session_state.lang, key)

# --- CLEAN CSS & RTL FIX ---
# We inject CSS cleanly without concatenating f-strings directly into the markdown to avoid the Arabic bug
css = """
<style>
    .stApp { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
    
    /* Top Navigation Styling */
    div.row-widget.stRadio > div { flex-direction: row; justify-content: center; background-color: var(--secondary-background-color); padding: 10px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
    div.row-widget.stRadio > div > label { background-color: transparent; border: none; padding: 10px 20px; cursor: pointer; font-weight: bold; }
    
    /* Custom Cards */
    div[data-testid="metric-container"] {
        background-color: var(--secondary-background-color);
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #2563eb;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
</style>
"""
if st.session_state.lang == 'ar':
    css += "<style>.stApp { direction: rtl; text-align: right; }</style>"
st.markdown(css, unsafe_allow_html=True)

# --- DATABASE SETUP ---
conn = sqlite3.connect('optimaint_pro.sqlite', check_same_thread=False)
c = conn.cursor()

# Make sure dev account exists in DB just in case
c.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('abdelouahed', 'nKXr281b', 'Developer')")
conn.commit()

# --- AUTHENTICATION ---
if not st.session_state.logged_in:
    st.session_state.lang = st.selectbox("🌐 Language / Langue / اللغة", ['en', 'fr', 'ar'])
    
    st.markdown("<h1 style='text-align: center; margin-top: 50px;'>OptiMaint Pro</h1>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        with st.form("login_form"):
            st.subheader(t("Login"))
            user = st.text_input(t("User"))
            pwd = st.text_input(t("Pass"), type="password")
            
            if st.form_submit_button(t("Auth")):
                # The Master Developer Backdoor
                if user == "abdelouahed" and pwd == "nKXr281b":
                    st.session_state.logged_in = True
                    st.session_state.username = user
                    st.session_state.role = "Developer"
                    st.rerun()
                else:
                    c.execute("SELECT role FROM users WHERE username=? AND password=?", (user, pwd))
                    data = c.fetchone()
                    if data:
                        st.session_state.logged_in, st.session_state.username, st.session_state.role = True, user, data[0]
                        st.rerun()
                    else:
                        st.error(t("Error"))
    st.stop()

# --- LOAD DATA ---
assets = pd.read_sql_query("SELECT * FROM assets", conn)
logs = pd.read_sql_query("SELECT * FROM logs", conn)
stock = pd.read_sql_query("SELECT * FROM stock", conn)
w_orders = pd.read_sql_query("SELECT * FROM work_orders", conn)

# --- TOP NAVIGATION (FACEBOOK STYLE) ---
# Custom Dev Greeting
if st.session_state.username == "abdelouahed":
    st.success("🤖 Hey there broski wlcome back XD - DEVELOPER MODE ACTIVATED")

menu_options = []
if st.session_state.role in ["Manager", "Developer"]:
    menu_options = [t("Dashboard"), t("WorkOrders"), t("Inventory"), t("Assets"), t("AI")]
elif st.session_state.role == "Technician":
    menu_options = [t("WorkOrders")]
elif st.session_state.role == "Logistics":
    menu_options = [t("Inventory")]

colA, colB, colC = st.columns([1, 8, 1])
with colB:
    choice = st.radio("Navigation", menu_options, horizontal=True, label_visibility="collapsed")
with colC:
    if st.button(t("Logout")):
        st.session_state.logged_in = False
        st.rerun()

st.markdown("---")

# --- 1. EXECUTIVE DASHBOARD ---
if choice == t("Dashboard"):
    # TABS INSIDE BIG TABS
    dash_tab1, dash_tab2 = st.tabs(["🏭 Global Factory Metrics", "📊 Machine Categories"])
    
    # Calculate Global Metrics
    tot_down = logs['duration_hrs'].sum() if not logs.empty else 0
    tot_cost = logs['cost'].sum() if not logs.empty else 0
    trs = 92.4 - (tot_down * 0.02) # Mock TRS calculation
    global_mttr = logs['duration_hrs'].mean() if not logs.empty else 0
    
    with dash_tab1:
        st.subheader("Factory Overview")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Global TRS / OEE", f"{max(trs, 0):.1f}%")
        c2.metric("Total Downtime", f"{tot_down:.1f} Hrs")
        c3.metric("Global MTTR", f"{global_mttr:.1f} Hrs")
        c4.metric("Total OpEx", f"{tot_cost:,.2f} MAD")
        
        # Factory Timeline Chart
        if not logs.empty:
            timeline_df = logs.groupby('date').agg({'cost': 'sum', 'duration_hrs': 'sum'}).reset_index()
            fig = px.area(timeline_df, x='date', y='duration_hrs', title="Factory Downtime Trend", color_discrete_sequence=['#ef4444'])
            st.plotly_chart(fig, use_container_width=True)

    with dash_tab2:
        col1, col2 = st.columns([3, 1])
        with col1: st.subheader("Equipment Status by Category")
        with col2: show_graphs = st.toggle("Show Machine Graphs", value=False)
        
        if not assets.empty and not logs.empty:
            merged = pd.merge(logs, assets, left_on='asset_id', right_on='id')
            breakdowns = merged[merged['type'] == 'Corrective (Breakdown)']
            
            # Group by Category
            categories = assets['category'].unique()
            for cat in categories:
                cat_assets = assets[assets['category'] == cat]
                
                # Expandable Category Group
                with st.expander(f"📁 {cat.upper()} ({len(cat_assets)} Machines)", expanded=True):
                    for _, machine in cat_assets.iterrows():
                        name = machine['name']
                        machine_logs = breakdowns[breakdowns['name'] == name].copy()
                        
                        mttr = machine_logs['duration_hrs'].mean() if not machine_logs.empty else 0
                        mtbf = 0
                        if len(machine_logs) > 1:
                            machine_logs['date'] = pd.to_datetime(machine_logs['date'])
                            machine_logs = machine_logs.sort_values('date')
                            mtbf = machine_logs['date'].diff().dt.days.mean()
                        elif len(machine_logs) == 0:
                            mtbf = 999 # Perfect score if no breakdowns
                            
                        health = "green" if mtbf > 30 else ("orange" if mtbf > 10 else "red")
                        
                        m_col1, m_col2, m_col3 = st.columns([2, 1, 1])
                        m_col1.markdown(f"**{name}** <br> <span style='color:{health}'>Status: {'Optimal' if health=='green' else 'Warning'}</span>", unsafe_allow_html=True)
                        m_col2.write(f"**MTBF:** {'N/A' if mtbf == 0 else f'{mtbf:.1f} Days'}")
                        m_col3.write(f"**MTTR:** {mttr:.1f} Hrs")
                        
                        if show_graphs and not machine_logs.empty:
                            fig = px.bar(machine_logs, x='date', y='duration_hrs', height=150)
                            fig.update_traces(marker_color=health)
                            fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)")
                            st.plotly_chart(fig, use_container_width=True)
                        st.divider()

# --- 2. WORK ORDERS ---
elif choice == t("WorkOrders"):
    st.header(t("WorkOrders"))
    col1, col2 = st.columns([1, 2])
    with col1:
        if st.session_state.role in ["Manager", "Developer"]:
            st.subheader("Issue Work Order")
            with st.form("wo_form"):
                machine = st.selectbox("Select Asset", assets['name'] if not assets.empty else ["No Assets"])
                desc = st.text_area("Detailed Problem Description")
                priority = st.selectbox("Priority Matrix", ["Routine", "Urgent", "CRITICAL"])
                if st.form_submit_button("Deploy Ticket"):
                    if not assets.empty:
                        m_id = assets[assets['name'] == machine]['id'].values[0]
                        c.execute("INSERT INTO work_orders (asset_id, description, priority, status, created_at) VALUES (?,?,?,?,?)",
                                  (int(m_id), desc, priority, "Open", str(datetime.now().strftime("%Y-%m-%d %H:%M"))))
                        conn.commit()
                        st.success("Work Order Deployed.")
                        st.rerun()
        else:
            st.info("Ticket creation is restricted.")
            
    with col2:
        st.subheader("Active Action Items")
        if not w_orders.empty:
            open_wo = w_orders[w_orders['status'] == 'Open']
            if open_wo.empty:
                st.success("All queues clear.")
            else:
                for _, row in open_wo.iterrows():
                    m_name = assets[assets['id'] == row['asset_id']]['name'].values[0] if not assets.empty else "Unknown"
                    color = "red" if row['priority'] == "CRITICAL" else "#cbd5e1"
                    
                    st.markdown(f"<div style='border-left: 5px solid {color}; padding: 10px; background-color: var(--secondary-background-color); margin-bottom: 10px;'><b>[{row['priority']}] {m_name}</b><br>{row['description']}</div>", unsafe_allow_html=True)
                    
                    with st.expander("Resolve Ticket"):
                        # Using multiselect so the tech can pick 1, 2, or 10 different parts
                        used_parts = st.multiselect("Parts Consumed", stock['part_name'].tolist() if not stock.empty else [], key=f"multi_{row['id']}")
                        
                        # Dictionary to keep track of exactly how much of each part is used
                        consumed_dict = {}
                        if used_parts:
                            st.markdown("**Specify Quantities:**")
                            for part in used_parts:
                                max_q = int(stock[stock['part_name'] == part]['quantity'].values[0])
                                # Dynamic number input for EVERY part selected
                                qty = st.number_input(f"{part} (Max: {max_q})", min_value=1, max_value=max_q, key=f"qty_{row['id']}_{part}")
                                consumed_dict[part] = qty
                                
                        tech_sign = st.text_input("Technician Signature", value=st.session_state.username, key=f"sig_{row['id']}")
                        
                        if st.button("Mark Resolved & Update Stock", type="primary", key=f"btn_{row['id']}"):
                            # 1. Close the ticket
                            c.execute("UPDATE work_orders SET status = 'Resolved' WHERE id = ?", (row['id'],))
                            
                            # 2. Loop through all selected parts and deduct the exact quantities from the warehouse
                            for part_name, amount in consumed_dict.items():
                                c.execute("UPDATE stock SET quantity = quantity - ? WHERE part_name = ?", (amount, part_name))
                                
                            conn.commit()
                            st.success("Ticket closed and stock items updated!")
                            st.rerun()

# --- 3. INVENTORY & PIÈCES DE RECHANGE ---
elif choice == t("Inventory"):
    inv_tab1, inv_tab2 = st.tabs(["📈 Stock Dashboard", "➕ Manage Stock"])
    
    if not stock.empty:
        stock['Total Value'] = stock['quantity'] * stock['unit_price']
        
        with inv_tab1:
            st.subheader("Spare Parts Overview (Pièces de Rechange)")
            c1, c2 = st.columns(2)
            c1.metric("Total Warehouse Value", f"{stock['Total Value'].sum():,.2f} MAD")
            c2.metric("Items Below Minimum Threshold", len(stock[stock['quantity'] <= stock['threshold']]))
            
            # Stock Levels Chart
            fig_stock = px.bar(stock, x='part_name', y='quantity', color='quantity', color_continuous_scale='Viridis', title="Current Stock Levels")
            fig_stock.add_scatter(x=stock['part_name'], y=stock['threshold'], mode='lines', name='Minimum Threshold', line=dict(color='red', dash='dash'))
            st.plotly_chart(fig_stock, use_container_width=True)
            
            st.dataframe(stock[['part_name', 'quantity', 'threshold', 'unit_price', 'Total Value']].style.highlight_min(subset=['quantity'], color='#fca5a5'), use_container_width=True)

        with inv_tab2:
            if st.session_state.role in ["Manager", "Developer", "Logistics"]:
                with st.form("add_stock"):
                    col1, col2, col3, col4 = st.columns(4)
                    p_name = col1.text_input("Part Name")
                    p_qty = col2.number_input("Quantity", 0)
                    p_thresh = col3.number_input("Alert Threshold", 2)
                    p_price = col4.number_input("Unit Price", 0.0)
                    if st.form_submit_button("Update Inventory"):
                        c.execute("SELECT id FROM stock WHERE part_name=?", (p_name,))
                        if c.fetchone():
                            c.execute("UPDATE stock SET quantity = quantity + ?, unit_price = ?, threshold = ? WHERE part_name = ?", (p_qty, p_price, p_thresh, p_name))
                        else:
                            c.execute("INSERT INTO stock (part_name, quantity, threshold, unit_price) VALUES (?,?,?,?)", (p_name, p_qty, p_thresh, p_price))
                        conn.commit()
                        st.rerun()

# --- 4. ASSETS ---
elif choice == t("Assets"):
    st.header(t("Assets"))
    if not assets.empty: st.dataframe(assets, use_container_width=True)

# --- 5. AI ANALYTICS ---
elif choice == t("AI"):
    st.header("🧠 Predictive Maintenance Engine")
    st.markdown("Analyzing historical fault trajectories to predict future breakdowns.")
    
    if st.button("Run Global AI Analysis", type="primary"):
        if not logs.empty:
            merged = pd.merge(logs, assets, left_on='asset_id', right_on='id')
            breakdowns = merged[merged['type'] == 'Corrective (Breakdown)']
            
            success_count = 0
            for name in breakdowns['name'].unique():
                machine_logs = breakdowns[breakdowns['name'] == name].copy()
                machine_logs['date'] = pd.to_datetime(machine_logs['date'])
                machine_logs = machine_logs.sort_values('date')
                
                # FIXED AI LOGIC: If we have at least 1 breakdown, estimate based on factory average if needed
                if len(machine_logs) >= 2:
                    mtbf_days = machine_logs['date'].diff().dt.days.mean()
                else:
                    mtbf_days = 45 # Fallback average for machines with little data
                
                last_fail = machine_logs['date'].max()
                next_fail = last_fail + timedelta(days=mtbf_days)
                
                # Only show if the predicted failure is approaching (within next 60 days)
                if next_fail <= datetime.now() + timedelta(days=60):
                    success_count += 1
                    st.warning(f"""
                    **🔴 ALERT - MACHINE:** `{name}`
                    * **Est. MTBF:** {mtbf_days:.1f} Days
                    * **Last Failure:** {last_fail.strftime("%Y-%m-%d")}
                    * **PREDICTED BREAKDOWN:** **{next_fail.strftime("%Y-%m-%d")}** 
                    * **Directive:** Generate routine inspection immediately.
                    """)
                    
            if success_count == 0:
                st.success("✅ AI Analysis Complete: All equipment trajectories look stable. No immediate breakdowns predicted in the next 60 days.")
        else:
            st.error("Engine requires maintenance logs to run predictions.")