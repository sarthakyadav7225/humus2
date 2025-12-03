import streamlit as st
from auth import AuthManager
from db import DatabaseManager
import pandas as pd

st.set_page_config(
    page_title="User Dashboard - Healthcare Management",
    page_icon="👤",
    layout="wide"
)

# Check authentication
if 'authenticated' not in st.session_state or not st.session_state.authenticated:
    st.error("❌ Please login first")
    st.stop()

if st.session_state.role != "user":
    st.error("❌ Access Denied - This page is for users only")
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
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown(f"### 👤 {st.session_state.username}")
    st.markdown(f"**Role:** {st.session_state.role.capitalize()}")
    st.markdown("---")
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

# Page content
st.markdown("""
<div class="main-header">
    <h1>👤 User Dashboard</h1>
    <p>Book and manage your healthcare appointments</p>
</div>
""", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📅 Book Appointment", "📋 My Appointments"])

with tab1:
    st.subheader("📅 Book a New Appointment")
    
    with st.form("booking_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            apt_date = st.date_input("📅 Appointment Date")
        
        with col2:
            apt_time = st.time_input("⏰ Appointment Time")
        
        reason = st.text_area("📝 Reason for Visit", height=100)
        
        submitted = st.form_submit_button("✅ Book Appointment", use_container_width=True)
        
        if submitted:
            if reason:
                if DatabaseManager.create_appointment(st.session_state.user_id, 
                                                     str(apt_date), str(apt_time), reason):
                    st.success("✅ Appointment booked successfully! Awaiting admin approval.")
                    st.rerun()
                else:
                    st.error("❌ Failed to book appointment")
            else:
                st.error("❌ Please fill all fields")

with tab2:
    st.subheader("📋 My Appointments")
    
    user_apts = DatabaseManager.get_user_appointments(st.session_state.user_id)
    
    if user_apts:
        for apt in user_apts:
            status_color = {
                'pending': '#fff3cd',
                'approved': '#d4edda',
                'rejected': '#f8d7da'
            }
            
            status_text_color = {
                'pending': '#856404',
                'approved': '#155724',
                'rejected': '#721c24'
            }
            
            st.markdown(f"""
            <div class="card">
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
                    <div>
                        <p><strong>📅 Date:</strong> {apt['appointment_date']}</p>
                        <p><strong>⏰ Time:</strong> {apt['appointment_time']}</p>
                        <p><strong>📝 Reason:</strong> {apt['reason']}</p>
                    </div>
                    <div>
                        <p><strong>👨‍⚕️ Doctor:</strong> {apt['doctor_assigned'] or 'Not assigned yet'}</p>
                        <p><strong>📋 Status:</strong> <span style="background: {status_color.get(apt['status'], '#e9ecef')}; color: {status_text_color.get(apt['status'], '#495057')}; padding: 6px 12px; border-radius: 20px; font-size: 0.85em; font-weight: 600;">{apt['status'].upper()}</span></p>
                        <p><strong>📅 Booked on:</strong> {apt['created_at']}</p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("ℹ️ You have no appointments yet. Book one to get started!")