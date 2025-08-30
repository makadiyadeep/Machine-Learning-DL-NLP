import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import random
import time
from datetime import datetime, timedelta

# Page config
st.set_page_config(
    page_title="🔋 Battery Cell Monitor",
    page_icon="🔋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better aesthetics
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        color: white;
        text-align: center;
        margin: 0;
        font-size: 3rem;
    }
    .cell-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .state-indicator {
        padding: 0.5rem 1rem;
        border-radius: 20px;
        color: white;
        font-weight: bold;
        text-align: center;
        margin: 0.5rem 0;
    }
    .charging { background-color: #4CAF50; }
    .discharging { background-color: #F44336; }
    .idle { background-color: #FF9800; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'cells_data' not in st.session_state:
    st.session_state.cells_data = {}
    st.session_state.monitoring = False
    st.session_state.history = []
    st.session_state.current_state_index = 0
    st.session_state.states = ['charging', 'idle', 'discharging', 'idle']
    st.session_state.state_colors = {
        'charging': '#4CAF50',
        'discharging': '#F44336',
        'idle': '#FF9800'
    }

# Header
st.markdown('<div class="main-header"><h1>🔋 Battery Cell Monitor</h1></div>', unsafe_allow_html=True)

# Sidebar for cell configuration
with st.sidebar:
    st.header("⚙️ Cell Configuration")
    
    # Number of cells selector
    num_cells = st.selectbox("Number of Cells", options=range(1, 9), index=3)

    
    # Cell type inputs
    st.subheader("Cell Types")
    cell_types = []
    for i in range(num_cells):
        cell_type = st.selectbox(
            f"Cell {i+1} Type",
            options=['lfp', 'nmc'],
            key=f"cell_type_{i}"
        )
        cell_types.append(cell_type)
    
    # Generate cells button
    if st.button("🔄 Generate Cells", type="primary"):
        cells_data = {}
        for idx, cell_type in enumerate(cell_types, start=1):
            cell_key = f"cell_{idx}_{cell_type}"
            voltage = 3.2 if cell_type == "lfp" else 3.6
            min_voltage = 2.8 if cell_type == "lfp" else 3.2
            max_voltage = 3.6 if cell_type == "lfp" else 4.0
            current = 0.0
            temp = round(random.uniform(25, 40), 1)
            capacity = round(voltage * current, 2)
            
            cells_data[cell_key] = {
                "voltage": voltage,
                "current": current,
                "temp": temp,
                "capacity": capacity,
                "min_voltage": min_voltage,
                "max_voltage": max_voltage
            }
        
        st.session_state.cells_data = cells_data
        st.success("✅ Cells generated successfully!")

# Main content
if st.session_state.cells_data:
    # Current configuration section
    st.subheader("🔧 Current Configuration")
    
    # Allow current input for each cell
    cols = st.columns(min(len(st.session_state.cells_data), 4))
    for idx, (key, values) in enumerate(st.session_state.cells_data.items()):
        with cols[idx % 4]:
            current = st.number_input(
                f"Current for {key}",
                min_value=-10.0,
                max_value=10.0,
                value=values["current"],
                step=0.1,
                key=f"current_{key}"
            )
            # Update current and capacity
            st.session_state.cells_data[key]["current"] = current
            st.session_state.cells_data[key]["capacity"] = round(values["voltage"] * current, 2)
    
    # Control buttons
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("▶️ Start Monitoring", type="primary"):
            st.session_state.monitoring = True
            st.session_state.history = []
            st.session_state.current_state_index = 0
    
    with col2:
        if st.button("⏸️ Stop Monitoring"):
            st.session_state.monitoring = False
    
    with col3:
        if st.button("🗑️ Clear Data"):
            st.session_state.history = []
    
    # Current state display
    if st.session_state.monitoring:
        current_state = st.session_state.states[st.session_state.current_state_index % 4]
        st.markdown(f"""
        <div class="state-indicator {current_state}">
            Current State: {current_state.upper()}
        </div>
        """, unsafe_allow_html=True)
    
    # Live monitoring and data display
    if st.session_state.monitoring:
        # Simulate live data updates
        if len(st.session_state.history) % 10 == 0:  # Change state every 10 data points
            st.session_state.current_state_index += 1
        
        current_state = st.session_state.states[st.session_state.current_state_index % 4]
        
        # Update cell data based on current state
        updated_data = {}
        for key, values in st.session_state.cells_data.items():
            voltage_change = 0
            current_change = 0
            
            if current_state == 'charging':
                voltage_change = random.uniform(0.01, 0.05)
                current_change = random.uniform(0.1, 0.5)
            elif current_state == 'discharging':
                voltage_change = random.uniform(-0.05, -0.01)
                current_change = random.uniform(-0.5, -0.1)
            else:  # idle
                voltage_change = random.uniform(-0.01, 0.01)
                current_change = random.uniform(-0.1, 0.1)
            
            new_voltage = max(values["min_voltage"], 
                            min(values["max_voltage"], 
                                values["voltage"] + voltage_change))
            new_current = values["current"] + current_change
            new_temp = values["temp"] + random.uniform(-1, 1)
            new_capacity = round(new_voltage * new_current, 2)
            
            updated_data[key] = {
                "voltage": round(new_voltage, 2),
                "current": round(new_current, 2),
                "temp": round(new_temp, 1),
                "capacity": new_capacity,
                "min_voltage": values["min_voltage"],
                "max_voltage": values["max_voltage"],
                "state": current_state
            }
        
        st.session_state.cells_data = updated_data
        
        # Add to history
        timestamp = datetime.now()
        history_entry = {
            "timestamp": timestamp,
            "state": current_state,
            **{f"{key}_{param}": value for key, data in updated_data.items() 
               for param, value in data.items() if param not in ['min_voltage', 'max_voltage']}
        }
        st.session_state.history.append(history_entry)
        
        # Keep only last 100 entries
        if len(st.session_state.history) > 100:
            st.session_state.history.pop(0)
    
    # Display current cell data
    st.subheader("📊 Current Cell Data")
    
    # Create cards for each cell
    cols = st.columns(min(len(st.session_state.cells_data), 2))
    for idx, (key, values) in enumerate(st.session_state.cells_data.items()):
        with cols[idx % 2]:
            state_class = values.get('state', 'idle')
            st.markdown(f"""
            <div class="cell-card">
                <h4>{key.upper()}</h4>
                <div class="state-indicator {state_class}" style="font-size: 0.8rem; margin: 0.2rem 0;">
                    {state_class.upper()}
                </div>
                <p><strong>Voltage:</strong> {values['voltage']}V</p>
                <p><strong>Current:</strong> {values['current']}A</p>
                <p><strong>Temperature:</strong> {values['temp']}°C</p>
                <p><strong>Capacity:</strong> {values['capacity']}W</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Live graphs
    if st.session_state.history:
        st.subheader("📈 Live Monitoring Graphs")
        
        df = pd.DataFrame(st.session_state.history)
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Voltage Over Time', 'Current Over Time', 
                          'Temperature Over Time', 'Capacity Over Time'),
            vertical_spacing=0.1,
            horizontal_spacing=0.1
        )
        
        # Color mapping for states
        colors = {'charging': '#4CAF50', 'discharging': '#F44336', 'idle': '#FF9800'}
        
        # Get cell keys for plotting
        cell_keys = list(st.session_state.cells_data.keys())
        
        # Voltage plot
        for key in cell_keys:
            voltage_col = f"{key}_voltage"
            if voltage_col in df.columns:
                fig.add_trace(
                    go.Scatter(x=df['timestamp'], y=df[voltage_col], 
                             mode='lines+markers', name=f'{key} Voltage',
                             line=dict(width=2)),
                    row=1, col=1
                )
        
        # Current plot
        for key in cell_keys:
            current_col = f"{key}_current"
            if current_col in df.columns:
                fig.add_trace(
                    go.Scatter(x=df['timestamp'], y=df[current_col], 
                             mode='lines+markers', name=f'{key} Current',
                             line=dict(width=2)),
                    row=1, col=2
                )
        
        # Temperature plot
        for key in cell_keys:
            temp_col = f"{key}_temp"
            if temp_col in df.columns:
                fig.add_trace(
                    go.Scatter(x=df['timestamp'], y=df[temp_col], 
                             mode='lines+markers', name=f'{key} Temp',
                             line=dict(width=2)),
                    row=2, col=1
                )
        
        # Capacity plot
        for key in cell_keys:
            capacity_col = f"{key}_capacity"
            if capacity_col in df.columns:
                fig.add_trace(
                    go.Scatter(x=df['timestamp'], y=df[capacity_col], 
                             mode='lines+markers', name=f'{key} Capacity',
                             line=dict(width=2)),
                    row=2, col=2
                )
        
        # Update layout
        fig.update_layout(
            height=800,
            showlegend=True,
            title_text="Battery Cell Monitoring Dashboard",
            title_x=0.5
        )
        
        # Update axes
        fig.update_xaxes(title_text="Time")
        fig.update_yaxes(title_text="Voltage (V)", row=1, col=1)
        fig.update_yaxes(title_text="Current (A)", row=1, col=2)
        fig.update_yaxes(title_text="Temperature (°C)", row=2, col=1)
        fig.update_yaxes(title_text="Capacity (W)", row=2, col=2)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # State timeline
        st.subheader("🔄 State Timeline")
        
        # Create state timeline
        state_fig = go.Figure()
        
        # Add state changes as colored background
        for i, entry in enumerate(df.itertuples()):
            color = colors.get(entry.state, '#808080')
            state_fig.add_trace(
                go.Scatter(
                    x=[entry.timestamp, entry.timestamp],
                    y=[0, 1],
                    mode='lines',
                    line=dict(color=color, width=10),
                    name=entry.state.capitalize(),
                    showlegend=i == 0 or df.iloc[i-1]['state'] != entry.state
                )
            )
        
        state_fig.update_layout(
            title="Battery State Over Time",
            xaxis_title="Time",
            yaxis_title="State",
            yaxis=dict(tickvals=[0.5], ticktext=["State"]),
            height=200
        )
        
        st.plotly_chart(state_fig, use_container_width=True)
    
    # Auto-refresh for live monitoring
    if st.session_state.monitoring:
        time.sleep(1)
        st.rerun()

else:
    st.info("👈 Please configure your cells in the sidebar and click 'Generate Cells' to start!")
    
    # Show sample data structure
    st.subheader("📋 Sample Configuration")
    sample_data = {
        "cell_1_lfp": {
            "voltage": 3.2,
            "current": 0.0,
            "temp": 32.5,
            "capacity": 0.0,
            "min_voltage": 2.8,
            "max_voltage": 3.6,
            "state": "idle"
        },
        "cell_2_nmc": {
            "voltage": 3.6,
            "current": 0.0,
            "temp": 28.9,
            "capacity": 0.0,
            "min_voltage": 3.2,
            "max_voltage": 4.0,
            "state": "idle" 
        }
    }
    
    cols = st.columns(2)
    for idx, (key, values) in enumerate(sample_data.items()):
        with cols[idx % 2]:
            st.markdown(f"""
            <div class="cell-card">
                <h4>{key.upper()}</h4>
                <div class="state-indicator {values['state']}" style="font-size: 0.8rem; margin: 0.2rem 0;">
                    {values['state'].upper()}
                </div>
                <p><strong>Voltage:</strong> {values['voltage']}V</p>
                <p><strong>Current:</strong> {values['current']}A</p>
                <p><strong>Temperature:</strong> {values['temp']}°C</p>
                <p><strong>Capacity:</strong> {values['capacity']}W</p>
            </div>
            """, unsafe_allow_html=True)