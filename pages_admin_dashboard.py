import streamlit as st
from auth import AuthManager
from db import DatabaseManager
import pandas as pd

st.set_page_config(
    page_title="Admin Dashboard - Healthcare Management",
    page_icon="👨‍💼",
    layout="wide"
)

# Check authentication
if 'authenticated' not in st.session_state or not st.session_state.authenticated:
    st.error("❌ Please login first")
    st.stop()

if st.session_state.role != "admin":
    st.error("❌ Access Denied - This page is for admins only")
    st.stop()

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 40px 20px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 15px;
        margin-bottom: 30px;
    }
    
    .card {
        background: white;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        padding: 20px;
        margin-bottom: 15px;
        border-left: 5px solid #0066cc;
    }
    
    .request-card {
        background: white;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        padding: 20px;
        margin-bottom: 20px;
        border-left: 5px solid #ff9900;
    }
    
    .badge-pending {
        background: #fff3cd;
        color: #856404;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 0.85em;
        font-weight: 600;
    }
    
    .badge-approved {
        background: #d4edda;
        color: #155724;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 0.85em;
        font-weight: 600;
    }
    
    .badge-rejected {
        background: #f8d7da;
        color: #721c24;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 0.85em;
        font-weight: 600;
    }
    
    .stats-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .stats-box h3 {
        margin: 0;
        font-size: 2em;
    }
    
    .stats-box p {
        margin: 5px 0 0 0;
        opacity: 0.95;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown(f"### 👨‍💼 {st.session_state.username}")
    st.markdown(f"**Role:** {st.session_state.role.capitalize()}")
    st.markdown("---")
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

# Page content
st.markdown("""
<div class="main-header">
    <h1>👨‍💼 Admin Dashboard</h1>
    <p>Manage appointment requests and healthcare system</p>
</div>
""", unsafe_allow_html=True)

# Get statistics
pending = DatabaseManager.get_pending_appointments()
all_apts = DatabaseManager.get_all_appointments()

approved_count = len([a for a in all_apts if a['status'] == 'approved'])
rejected_count = len([a for a in all_apts if a['status'] == 'rejected'])

# Statistics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="stats-box">
        <h3>{len(pending)}</h3>
        <p>Pending Requests</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="stats-box">
        <h3>{approved_count}</h3>
        <p>Approved</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="stats-box">
        <h3>{rejected_count}</h3>
        <p>Rejected</p>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="stats-box">
        <h3>{len(all_apts)}</h3>
        <p>Total Appointments</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

tab1, tab2 = st.tabs(["📋 Pending Requests", "📅 All Appointments"])

with tab1:
    st.subheader("📋 Pending Appointment Requests")
    
    if pending:
        for apt in pending:
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.markdown(f"""
                <div class="request-card">
                    <p><strong>ID:</strong> {apt['id']}</p>
                    <p><strong>👤 Patient:</strong> {apt['username']}</p>
                    <p><strong>📧 Email:</strong> {apt['email']}</p>
                    <p><strong>📅 Date:</strong> {apt['appointment_date']}</p>
                    <p><strong>⏰ Time:</strong> {apt['appointment_time']}</p>
                    <p><strong>📝 Reason:</strong> {apt['reason']}</p>
                    <p><strong>📋 Status:</strong> <span class="badge-pending">PENDING</span></p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                doctor = st.text_input(f"Doctor:", key=f"doctor_{apt['id']}", placeholder="Enter doctor name")
            
            with col3:
                col_a, col_b = st.columns(2)
                with col_a:
                    if st.button("✅ Approve", key=f"approve_{apt['id']}", use_container_width=True):
                        if DatabaseManager.approve_appointment(apt['id'], doctor or "Dr. Not Assigned"):
                            st.success("✅ Appointment approved!")
                            st.rerun()
                
                with col_b:
                    if st.button("❌ Reject", key=f"reject_{apt['id']}", use_container_width=True):
                        if DatabaseManager.reject_appointment(apt['id']):
                            st.success("✅ Appointment rejected!")
                            st.rerun()
            
            st.markdown("---")
    else:
        st.info("ℹ️ No pending appointment requests")

with tab2:
    st.subheader("📅 All Appointments")
    
    if all_apts:
        # Create dataframe
        df_data = []
        for apt in all_apts:
            df_data.append({
                'ID': apt['id'],
                'Patient': apt['username'],
                'Email': apt['email'],
                'Date': apt['appointment_date'],
                'Time': apt['appointment_time'],
                'Reason': apt['reason'],
                'Status': apt['status'].upper(),
                'Doctor': apt['doctor_assigned'] or 'Not Assigned'
            })
        
        df = pd.DataFrame(df_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Export option
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download as CSV",
            data=csv,
            file_name="appointments.csv",
            mime="text/csv"
        )
    else:
        st.info("ℹ️ No appointments found")