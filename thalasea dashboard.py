import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np
import time
from plotly.subplots import make_subplots

# Page configuration
st.set_page_config(
    page_title="MAREYE Dashboard",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for enhanced styling
st.markdown("""
<style>
    .main > div {
        padding-top: 2rem;
    }
    
    .stMetric {
        background-color: rgba(28, 131, 225, 0.1);
        border: 1px solid rgba(28, 131, 225, 0.2);
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        transition: transform 0.2s ease;
    }
    
    .stMetric:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.15);
    }
    
    .logo-container {
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 2rem;
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        border-radius: 1rem;
        margin-bottom: 2rem;
        color: white;
    }
    
    .dashboard-header {
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #4CAF50, #2196F3, #00BCD4);
        background-size: 200% 100%;
        animation: gradientShift 3s ease infinite;
        border-radius: 1rem;
        color: white;
        margin-bottom: 2rem;
    }
    
    @keyframes gradientShift {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }
    
    .status-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 1rem;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        transition: all 0.3s ease;
    }
    
    .status-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.3);
    }
    
    .drone-status {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
    }
    
    .marbin-status {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    .buoy-status {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    }
    
    .alert-high {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.8; }
    }
    
    .section-header {
        background: linear-gradient(90deg, #4CAF50, #2196F3);
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        text-align: center;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'page' not in st.session_state:
    st.session_state.page = 'landing'
if 'report_submitted' not in st.session_state:
    st.session_state.report_submitted = False

# Sample data generation functions
def generate_drone_data():
    return {
        'drone_1': {'battery': 72, 'status': 'Active', 'location': 'Sector A-1', 'last_detection': '2025-08-29 14:23:32'},
        'drone_2': {'battery': 45, 'status': 'Active', 'location': 'Sector B-2', 'last_detection': '2025-08-29 12:32:50'},
        'drone_3': {'battery': 89, 'status': 'Charging', 'location': 'Base Station', 'last_detection': '2025-08-29 16:14:20'}
    }

def generate_marbin_data():
    return [
        {'id': 'MarBin 1', 'oil_spill': 30, 'trash_collected': 70, 'battery': 60, 'status': 'Normal', 'last_update': '17:52:20', 'alerts': []},
        {'id': 'MarBin 2', 'oil_spill': 80, 'trash_collected': 30, 'battery': 38, 'status': 'Alert', 'last_update': '17:52:20', 'alerts': ['High Oil Spill', 'Trash Full']},
        {'id': 'MarBin 3', 'oil_spill': 5, 'trash_collected': 95, 'battery': 25, 'status': 'Warning', 'last_update': '17:52:20', 'alerts': ['Battery Low']}
    ]

def generate_buoy_data():
    base_time = datetime.now()
    dates = [base_time - timedelta(days=x) for x in range(20, 0, -1)]
    
    return {
        'buoy_1': {
            'location': 'Coordinates: 2.4261°N, 101.9424°E',
            'metrics': {
                'ph': {'current': 7.2, 'min': 0, 'max': 14},
                'salinity': {'current': 35, 'min': 0, 'max': 50},
                'turbidity': {'current': 120, 'min': 0, 'max': 250},
                'calcium': {'current': 180, 'min': 0, 'max': 300},
                'magnesium': {'current': 850, 'min': 0, 'max': 1000},
                'do_levels': {'current': 7.5, 'min': 0, 'max': 14},
                'ammonia': {'current': 0.03, 'min': 0, 'max': 1.0},
                'temperature': {'current': 28.5, 'min': 0, 'max': 40}
            },
            'time_series': {
                'dates': dates,
                'ph': np.random.uniform(6.8, 8.2, 20),
                'salinity': np.random.uniform(30, 40, 20),
                'turbidity': np.random.uniform(50, 200, 20),
                'magnesium': np.random.uniform(800, 900, 20),
                'do_levels': np.random.uniform(6, 9, 20),
                'ammonia': np.random.uniform(0.01, 0.1, 20),
                'temperature': np.random.uniform(25, 32, 20)
            }
        }
    }

# Landing Page
def show_landing_page():
    st.markdown("""
    <div class="logo-container">
        <div style="text-align: center;">
            <h1 style="font-size: 4rem; margin-bottom: 1rem; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">🌊 MAREYE</h1>
            <p style="font-size: 1.5rem; opacity: 0.9;">Marine Environmental Monitoring System</p>
            <p style="font-size: 1.2rem; opacity: 0.8; margin-top: 1rem;">Advanced Ocean Monitoring with AI-Powered Insights</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Start Monitoring", key="start_btn", help="Launch MAREYE Dashboard", use_container_width=True):
            st.session_state.page = 'dashboard'
            st.rerun()

# Main Dashboard
def show_main_dashboard():
    st.markdown("""
    <div class="dashboard-header">
        <h1>🌊 MAREYE Dashboard</h1>
        <p>Real-time Marine Environmental Monitoring</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Navigation tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🚁 Drone Operations", "🗂️ MarBin Status", "🌊 Smart Buoy", "📋 Authorities"])
    
    with tab1:
        show_drone_section()
    
    with tab2:
        show_marbin_section()
    
    with tab3:
        show_buoy_section()
    
    with tab4:
        show_authorities_section()

def show_drone_section():
    st.markdown('<div class="section-header">Drone Monitoring & Control</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Drone Fleet")
        drone_data = generate_drone_data()
        
        selected_drone = st.selectbox(
            "Select Drone",
            options=list(drone_data.keys()),
            format_func=lambda x: f"Drone {x.split('_')[1]}"
        )
        
        st.markdown("### Drone Details")
        drone_info = drone_data[selected_drone]
        
        # Battery status with color coding
        battery_color = "🟢" if drone_info['battery'] > 70 else "🟡" if drone_info['battery'] > 30 else "🔴"
        st.metric("Battery Level", f"{drone_info['battery']}% {battery_color}")
        st.metric("Status", drone_info['status'])
        st.metric("Current Location", drone_info['location'])
        st.metric("Last Detection", drone_info['last_detection'])
        
        # Coverage area info
        st.markdown("### Coverage Statistics")
        st.metric("Area Covered", "37 km²")
        st.metric("Location Updates", "Every 10 seconds")
    
    with col2:
        st.subheader("Real-time Detection Feed")
        
        # Create a radar-style visualization
        fig = go.Figure()
        
        # Add radar circles
        for r in [1, 2, 3, 4, 5]:
            fig.add_shape(
                type="circle",
                x0=-r, y0=-r, x1=r, y1=r,
                line=dict(color="rgba(0,255,255,0.3)", width=1),
            )
        
        # Add drone positions
        drone_positions = {
            'drone_1': {'x': 2, 'y': 3, 'active': True},
            'drone_2': {'x': -3, 'y': 1, 'active': True},
            'drone_3': {'x': 0, 'y': -4, 'active': False}
        }
        
        for drone, pos in drone_positions.items():
            color = "lime" if pos['active'] else "gray"
            fig.add_trace(go.Scatter(
                x=[pos['x']], y=[pos['y']],
                mode='markers+text',
                marker=dict(size=15, color=color, symbol='triangle-up'),
                text=[f"Drone {drone.split('_')[1]}"],
                textposition="bottom center",
                name=f"Drone {drone.split('_')[1]}"
            ))
        
        # Add detection points
        detection_x = np.random.uniform(-5, 5, 8)
        detection_y = np.random.uniform(-5, 5, 8)
        fig.add_trace(go.Scatter(
            x=detection_x, y=detection_y,
            mode='markers',
            marker=dict(size=8, color='red', symbol='x'),
            name='Recent Detections'
        ))
        
        fig.update_layout(
            title="Drone Coverage Map",
            xaxis=dict(range=[-6, 6], showgrid=False, zeroline=False),
            yaxis=dict(range=[-6, 6], showgrid=False, zeroline=False),
            plot_bgcolor='rgba(0,0,0,0.8)',
            paper_bgcolor='rgba(0,0,0,0)',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Recent detections list
        st.subheader("Recent Detections")
        detections = [
            {"id": "PNG 252871", "type": "Plastic", "time": "2025-08-29 14:23:32", "status": "High"},
            {"id": "PNG 543210", "type": "Oil", "time": "2025-08-29 12:32:50", "status": "Medium"},
            {"id": "PNG 658779", "type": "Plastic", "time": "2025-08-29 16:14:20", "status": "High"},
            {"id": "PNG 742830", "type": "Oil", "time": "2025-08-29 10:30:05", "status": "High"}
        ]
        
        for detection in detections:
            status_color = "🔴" if detection['status'] == 'High' else "🟡" if detection['status'] == 'Medium' else "🟢"
            st.markdown(f"""
            <div style="background: rgba(255,255,255,0.1); padding: 1rem; margin: 0.5rem 0; border-radius: 0.5rem; border-left: 4px solid {'#ff4444' if detection['status'] == 'High' else '#ffaa00' if detection['status'] == 'Medium' else '#44ff44'};">
                <strong>{detection['id']}</strong> - {detection['type']} {status_color}<br>
                <small>{detection['time']}</small>
                <button style="float: right; background: #4CAF50; color: white; border: none; padding: 0.2rem 0.8rem; border-radius: 0.3rem;">View Details</button>
            </div>
            """, unsafe_allow_html=True)

def show_marbin_section():
    st.markdown('<div class="section-header">Marine Bin Monitoring</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Location Control")
        
        # Location visualization (simplified)
        fig_map = go.Figure()
        
        # Add MarBin locations
        marbin_locs = [
            {'name': 'MarBin 1', 'lat': 2.42, 'lon': 101.94, 'status': 'Normal'},
            {'name': 'MarBin 2', 'lat': 2.43, 'lon': 101.95, 'status': 'Alert'},
            {'name': 'MarBin 3', 'lat': 2.41, 'lon': 101.93, 'status': 'Warning'}
        ]
        
        for marbin in marbin_locs:
            color = 'green' if marbin['status'] == 'Normal' else 'red' if marbin['status'] == 'Alert' else 'orange'
            fig_map.add_trace(go.Scatter(
                x=[marbin['lon']], y=[marbin['lat']],
                mode='markers+text',
                marker=dict(size=20, color=color),
                text=[marbin['name']],
                textposition="bottom center",
                name=marbin['name']
            ))
        
        fig_map.update_layout(
            title="MarBin Locations",
            xaxis_title="Longitude",
            yaxis_title="Latitude",
            height=300,
            plot_bgcolor='rgba(0,50,100,0.8)'
        )
        
        st.plotly_chart(fig_map, use_container_width=True)
        
        # Location info
        st.markdown("### Coverage Info")
        st.metric("Total Area Covered", "37 km²")
        st.metric("Update Frequency", "Every 10 seconds")
        st.metric("Last Update", "31-08-25 17:33:30")
    
    with col2:
        st.subheader("MarBin Status Overview")
        
        marbin_data = generate_marbin_data()
        
        for marbin in marbin_data:
            # Status card styling based on alerts
            if marbin['alerts']:
                card_class = "status-card alert-high"
            else:
                card_class = "status-card marbin-status"
            
            st.markdown(f"""
            <div class="{card_class}">
                <h3>🗂️ {marbin['id']}</h3>
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <p><strong>Battery:</strong> {marbin['battery']}% {'🔋' if marbin['battery'] > 50 else '🪫'}</p>
                        <p><strong>Status:</strong> {marbin['status']} {'✅' if marbin['status'] == 'Normal' else '⚠️' if marbin['status'] == 'Warning' else '🚨'}</p>
                        <p><strong>Last Update:</strong> {marbin['last_update']}</p>
                        {f"<p><strong>Alerts:</strong> {', '.join(marbin['alerts'])}</p>" if marbin['alerts'] else ""}
                    </div>
                    <div style="text-align: center;">
                        <p><strong>Oil Spill: {marbin['oil_spill']}%</strong></p>
                        <div style="background: #333; border-radius: 10px; height: 20px; width: 100px; position: relative;">
                            <div style="background: {'#ff4444' if marbin['oil_spill'] > 60 else '#ffaa00' if marbin['oil_spill'] > 30 else '#44ff44'}; height: 100%; width: {marbin['oil_spill']}%; border-radius: 10px;"></div>
                        </div>
                        <br>
                        <p><strong>Trash: {marbin['trash_collected']}%</strong></p>
                        <div style="background: #333; border-radius: 10px; height: 20px; width: 100px; position: relative;">
                            <div style="background: {'#ff4444' if marbin['trash_collected'] > 80 else '#ffaa00' if marbin['trash_collected'] > 50 else '#44ff44'}; height: 100%; width: {marbin['trash_collected']}%; border-radius: 10px;"></div>
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

def show_buoy_section():
    st.markdown('<div class="section-header">Smart Buoy Water Quality Monitoring</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        st.subheader("Buoy Selection")
        
        buoy_options = ["Buoy 1", "Buoy 2", "Buoy 3"]
        selected_buoy = st.selectbox("Select Buoy", buoy_options)
        
        st.markdown("### Buoy Location")
        st.markdown("📍 **Can edit location**")
        st.text_input("Coordinates", value="2.4261°N, 101.9424°E", key="buoy_location")
        
        st.markdown("### Last Reading")
        st.markdown("**30-08-2025 at 08:16:18**")
        st.markdown("*Updates every 10 minutes*")
    
    with col2:
        buoy_data = generate_buoy_data()['buoy_1']
        
        # Current metrics in gauge format
        st.subheader(f"Current Water Quality Metrics - {selected_buoy}")
        
        # Create 2x4 grid of gauges
        gauge_cols = st.columns(4)
        metrics = list(buoy_data['metrics'].items())
        
        for i, (metric, data) in enumerate(metrics):
            with gauge_cols[i % 4]:
                # Create gauge chart
                fig_gauge = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = data['current'],
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': metric.upper()},
                    gauge = {
                        'axis': {'range': [data['min'], data['max']]},
                        'bar': {'color': "darkblue"},
                        'steps': [
                            {'range': [data['min'], data['max']*0.5], 'color': "lightgray"},
                            {'range': [data['max']*0.5, data['max']*0.8], 'color': "gray"}
                        ],
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': data['max']*0.9
                        }
                    }
                ))
                
                fig_gauge.update_layout(height=200, margin=dict(l=20, r=20, t=40, b=20))
                
                # Special coloring for turbidity (highlighted in red as per sketch)
                if metric == 'turbidity':
                    fig_gauge.update_traces(gauge_bar_color="red")
                
                st.plotly_chart(fig_gauge, use_container_width=True)
        
        # Time series statistics
        st.subheader("Historical Trends")
        
        # Create time series chart
        fig_ts = go.Figure()
        
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2']
        
        for i, (param, values) in enumerate(buoy_data['time_series'].items()):
            if param != 'dates':
                fig_ts.add_trace(go.Scatter(
                    x=buoy_data['time_series']['dates'],
                    y=values,
                    mode='lines+markers',
                    name=param.upper(),
                    line=dict(color=colors[i % len(colors)], width=2),
                    marker=dict(size=4)
                ))
        
        fig_ts.update_layout(
            title="Water Quality Parameters Over Time",
            xaxis_title="Date",
            yaxis_title="Value",
            height=400,
            hovermode='x unified',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        st.plotly_chart(fig_ts, use_container_width=True)

def show_authorities_section():
    st.markdown('<div class="section-header">Report to Authorities</div>', unsafe_allow_html=True)
    
    if not st.session_state.report_submitted:
        st.subheader("Submit Environmental Report")
        st.markdown("*Write your report in English for environmental authorities*")
        
        # Report form
        with st.form("authority_report"):
            report_text = st.text_area(
                "Write your report here",
                height=300,
                placeholder="Describe the environmental issue, location, severity, and any immediate actions taken..."
            )
            
            # File upload
            uploaded_file = st.file_uploader(
                "📎 Add Media (Photos, Videos, Documents)",
                type=['jpg', 'jpeg', 'png', 'mp4', 'pdf', 'doc', 'docx']
            )
            
            # Urgency level
            urgency = st.selectbox(
                "Urgency Level",
                ["Low", "Medium", "High", "Critical"],
                index=1
            )
            
            # Location
            location = st.text_input(
                "Incident Location",
                placeholder="Enter coordinates or describe location"
            )
            
            submit_button = st.form_submit_button("📤 Submit Report", use_container_width=True)
            
            if submit_button and report_text:
                st.session_state.report_submitted = True
                st.rerun()
    
    else:
        # Thank you page
        st.markdown("""
        <div style="text-align: center; padding: 3rem; background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%); border-radius: 1rem; color: white; margin: 2rem 0;">
            <h2>🎉 Report Submitted Successfully!</h2>
            <p style="font-size: 1.2rem; margin: 1rem 0;">We will review your report</p>
            <p style="font-size: 1.1rem;">Thank you for concerning and help others</p>
            <p style="font-style: italic; opacity: 0.9;">Your contribution helps protect our marine environment</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Emoji feedback section
        st.markdown("""
        <div style="text-align: center; padding: 2rem; border: 2px solid #4CAF50; border-radius: 1rem; margin: 2rem 0;">
            <h3>Thank you! 🙏</h3>
            <div style="font-size: 3rem; margin: 1rem 0;">
                🎉 😊 🌊 ✨
            </div>
            <p style="color: #4CAF50; font-weight: bold;">Your report helps keep our oceans clean!</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("📝 Submit Another Report", use_container_width=True):
            st.session_state.report_submitted = False
            st.rerun()

# Main app logic
def main():
    # Sidebar navigation
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 1rem; color: white; margin-bottom: 2rem;">
            <h2>🌊 MAREYE</h2>
            <p>Marine Monitoring</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.session_state.page == 'dashboard':
            if st.button("🏠 Return to Home", use_container_width=True):
                st.session_state.page = 'landing'
                st.rerun()
        
        # System status
        st.markdown("### System Status")
        st.success("🟢 All Systems Operational")
        st.info("📊 3 Drones Active")
        st.info("🗂️ 3 MarBins Monitored")
        st.info("🌊 1 Smart Buoy Online")
        
        # Quick stats
        st.markdown("### Quick Statistics")
        st.metric("Total Detections Today", "47")
        st.metric("Area Monitored", "37 km²")
        st.metric("Water Quality", "Good ✅")
    
    # Main content
    if st.session_state.page == 'landing':
        show_landing_page()
    else:
        show_main_dashboard()

if __name__ == "__main__":
    main()