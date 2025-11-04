import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import os
import face_recognition
import numpy as np
from PIL import Image  # <- Make sure PIL.Image is imported at the top
import cv2
from datetime import datetime

# ---------------- Prepare Known Faces ----------------
def prepare_known_faces(known_faces_dir):
    known_encodings = []
    known_names = []

    if not os.path.exists(known_faces_dir):
        print(f"⚠️ Directory not found: {known_faces_dir}")
        return known_encodings, known_names

    for filename in os.listdir(known_faces_dir):
        if filename.lower().endswith((".jpg", ".jpeg", ".png")):
            img_path = os.path.join(known_faces_dir, filename)
            try:
                # ----------------- ✅ NEW FIX -----------------
                # 1. Load with PIL and explicitly convert to 'RGB'
                # This robustly handles different modes (CMYK, RGBA, 16-bit)
                img_pil = Image.open(img_path).convert("RGB")
                
                # 2. Convert to numpy array, explicitly setting type to 8-bit
                rgb_image_array = np.array(img_pil, dtype=np.uint8)
                # -----------------------------------------------

                # 3. Now encode. This array is guaranteed 8-bit RGB.
                encodings = face_recognition.face_encodings(rgb_image_array)

                if len(encodings) > 0:
                    known_encodings.append(encodings[0])
                    name = os.path.splitext(filename)[0]
                    known_names.append(name)
                    print(f"✅ Loaded and encoded: {name}")
                else:
                    print(f"⚠️ No faces found in {filename}, skipping.")
            
            except Exception as e:
                # This will catch file corruption or other PIL errors
                print(f"❌ Error loading {filename}: {e}")

    return known_encodings, known_names


# ---------------- Load Known Faces ----------------
KNOWN_FACES_DIR = r"D:\Programming\EduSense\dashboard\assets\faces"
known_face_encodings, known_face_names = prepare_known_faces(KNOWN_FACES_DIR)

# ---------------- Streamlit Page Config ----------------
st.set_page_config(
    page_title="EduSense | Smart Attendance",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

# ---------------- Load Custom CSS ----------------
css_path = os.path.join("assets", "style.css")
if os.path.exists(css_path):
    with open(css_path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ---------------- Sidebar ----------------
with st.sidebar:
    st.title("🎓 EduSense")

    st.markdown("### 📍 Track")
    if st.button("📋 Attendance Sheet"):
        st.session_state.page = "Attendance"
    if st.button("📹 Live Camera Track"):
        st.session_state.page = "LiveCamera"

    st.markdown("### 📊 Analyze")
    if st.button("📈 Dashboard"):
        st.session_state.page = "Dashboard"
    if st.button("🧠 Report"):
        st.session_state.page = "Report"

    st.markdown("### ⚙️ Manage")
    if st.button("👥 Students"):
        st.session_state.page = "Students"

    st.divider()
    if st.button("🚪 Logout"):
        st.session_state.page = "Logout"

# ---------------- Page Rendering ----------------
if st.session_state.page == "Dashboard":
    st.subheader("Dashboard")

elif st.session_state.page == "Attendance":
    st.subheader("Attendance Sheet")
    if os.path.exists("attendance_records.xlsx"):
        df = pd.read_excel("attendance_records.xlsx")
        st.dataframe(df)
    else:
        st.info("No attendance records yet.")

elif st.session_state.page == "LiveCamera":
    st.subheader("Live Camera Attendance")
    st.markdown("📷 Capture your face below:")

    img_file_buffer = st.camera_input("Take attendance photo")

    if img_file_buffer is not None:
        try:
            # Convert uploaded image to numpy RGB
            img = Image.open(img_file_buffer).convert("RGB")
            img_array = np.array(img, dtype=np.uint8)

            # Ensure image is 8-bit RGB
            if img_array.dtype != np.uint8:
                img_array = cv2.convertScaleAbs(img_array)

            # Detect and encode
            face_locations = face_recognition.face_locations(img_array)
            face_encodings = face_recognition.face_encodings(img_array, face_locations)

            detected_names = []

            for face_encoding in face_encodings:
                matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
                name = "Unknown"

                face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
                if len(face_distances) > 0:
                    best_match_index = np.argmin(face_distances)
                    if matches[best_match_index]:
                        name = known_face_names[best_match_index]

                detected_names.append(name)

            st.image(img_array)
            if detected_names:
                st.success(f"Detected: {', '.join(detected_names)}")

                # ✅ Record attendance locally
                attendance_file = "attendance_records.xlsx"
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                record = pd.DataFrame({
                    "Name": detected_names,
                    "Time": [now] * len(detected_names),
                    "Status": ["Present"] * len(detected_names)
                })

                if os.path.exists(attendance_file):
                    existing = pd.read_excel(attendance_file)
                    df = pd.concat([existing, record], ignore_index=True)
                else:
                    df = record

                df.to_excel(attendance_file, index=False)
                st.success("✅ Attendance recorded locally!")
            else:
                st.warning("No known faces detected.")

        except Exception as e:
            st.error(f"⚠️ Error processing image: {e}")

elif st.session_state.page == "Report":
    st.subheader("Report")
    st.markdown("Analytics / dropout prediction will go here.")

elif st.session_state.page == "Students":
    st.subheader("Students Management")
    st.markdown("Manage student list here.")

elif st.session_state.page == "Logout":
    st.subheader("You have logged out")


# ---------------- Dashboard Visuals ----------------
st.markdown("<h2 style='color:#f5f5f5;'>Dashboard</h2>", unsafe_allow_html=True)
st.markdown("<p style='color:#aaaaaa;'>Home / Dashboard</p>", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Present | Today", value="145", delta="12% increase")
with col2:
    st.metric(label="Absent | Today", value="32", delta="-5% decrease")
with col3:
    st.metric(label="Attendance | This Month", value="87%", delta="4% increase")

st.write("")

st.subheader("Reports / Today")

time = ["08:00", "09:00", "10:00", "11:00", "12:00", "01:00", "02:00"]
present = [20, 30, 40, 25, 60, 80, 65]
absent = [5, 10, 12, 8, 7, 5, 9]
total = [25, 40, 52, 33, 67, 85, 74]

fig_line = go.Figure()
fig_line.add_trace(go.Scatter(x=time, y=present, mode='lines+markers', name='Present'))
fig_line.add_trace(go.Scatter(x=time, y=absent, mode='lines+markers', name='Absent'))
fig_line.add_trace(go.Scatter(x=time, y=total, mode='lines+markers', name='Total Students'))
fig_line.update_layout(
    xaxis_title="Time",
    yaxis_title="Count",
    template="plotly_dark",
    paper_bgcolor="#040000",
    plot_bgcolor="#040000",
    font_color="#c6c5c5",
    height=350
)
st.plotly_chart(fig_line, use_container_width=True)

st.subheader("Attendance Report | This Month")

categories = ['Class A', 'Class B', 'Class C', 'Class D', 'Class E']
attendance = [85, 90, 75, 88, 82]
target = [90, 90, 90, 90, 90]

fig_radar = go.Figure()
fig_radar.add_trace(go.Scatterpolar(r=attendance, theta=categories, fill='toself', name='Actual Attendance'))
fig_radar.add_trace(go.Scatterpolar(r=target, theta=categories, fill='toself', name='Target Attendance'))
fig_radar.update_layout(
    polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
    showlegend=True,
    template="plotly_dark",
    paper_bgcolor="#040000",
    font_color="#c6c5c5",
    height=400
)
st.plotly_chart(fig_radar, use_container_width=True)
