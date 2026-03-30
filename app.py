"""
Deep Investigator AI
Author: Julia Knopik
GitHub: https://github.com/juliaknopik
Year: 2026
"""

import streamlit as st
from agent_graph import app
import asyncio
from fpdf import FPDF
import requests
import urllib.request
import os
from font_roboto import Roboto  
from fpdf.enums import XPos, YPos
import re
import fpdf

SUCCESS_WORDS = ["POZYTYWNA", "POSITIVE", "POSITIV", "ZATWIERDZONO", "ZAAKCEPTOWANO"]

st.markdown("""
    <style>
    div.stButton > button, 
    div.stDownloadButton > button {    
        border-radius: 10px;
        padding: 0.5rem;
        font-weight: 500;
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        border: 1px solid #e63946; 
        color: #e63946;             
        background-color: rgba(230, 57, 70, 0.05); 
        
    }
    div.stDownloadButton > button {
        background-color: #e63946;
        color: white;
        border: none;
    }
    div.stDownloadButton > button:hover {
        background-color: #c1121f; 
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

if 'history' not in st.session_state:
    st.session_state.history = []
if 'final_state' not in st.session_state:
    st.session_state.final_state = None
if 'current_topic' not in st.session_state:
    st.session_state.current_topic = ""


def create_pdf(topic, report_text, feedback_text):
    pdf = FPDF(orientation='P', unit='mm', format='A4')
    pdf.set_margins(20, 20, 20)
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=20) 
    
    base_path = os.path.dirname(os.path.abspath(__file__))
    font_reg = os.path.join(base_path, "Roboto-Regular.ttf")
    font_bold = os.path.join(base_path, "Roboto-Bold.ttf")

    if os.path.exists(font_reg) and os.path.exists(font_bold):
        pdf.add_font('Roboto', '', font_reg)
        pdf.add_font('Roboto', 'B', font_bold)
        font_main = "Roboto"
    else:
        font_main = "Arial"

    pdf.set_fill_color(199, 45, 48) 
    pdf.rect(0, 0, 210, 35, 'F')
    pdf.set_text_color(255, 255, 255)
    pdf.set_font(font_main, "B", 11)
    pdf.set_y(12)
    pdf.multi_cell(pdf.epw, 5, f"ANALYTICAL REPORT: {topic.upper()}", align="C")
    
    pdf.set_y(45)
    pdf.set_text_color(0, 0, 0)
    
    lines = report_text.split('\n')
    table_data = []
    in_table = False

    for line in lines:
        line = line.strip()
        
        if '|' in line:
            in_table = True
            cells = [c.strip() for c in line.split('|') if c.strip()]
            if cells and not all(re.match(r'^-+$', c) for c in cells):
                table_data.append(cells)
            continue 

        if in_table:
            if table_data:
                pdf.ln(5)
                
                with pdf.table(line_height=8, width=pdf.epw) as table:
                    for i, data_row in enumerate(table_data):
                        row = table.row()
                        for datum in data_row:
                            clean_text = datum.replace('**', '').replace('$', '').strip()
                            
                            if i == 0:
                                row.cell(clean_text, style=fpdf.fonts.FontFace(
                                    emphasis="BOLD", 
                                    color=(255, 255, 255), 
                                    fill_color=(199, 45, 48)
                                ))
                            else:
                                pdf.set_font(font_main, "", 10)
                                pdf.set_text_color(0, 0, 0)
                                row.cell(clean_text, style=fpdf.fonts.FontFace(fill_color=(255, 255, 255)))
                
                pdf.set_text_color(0, 0, 0)
                pdf.ln(5)
            
            table_data = []
            in_table = False

        if not line:
            pdf.ln(4)
            continue
            
        if line.startswith('#'):
            level = line.count('#')
            clean_text = line.lstrip('#').strip()
            pdf.set_x(20)
            if level == 1:
                pdf.ln(2)
                pdf.set_font(font_main, "B", 16)
                pdf.set_text_color(199, 45, 48)
                pdf.multi_cell(pdf.epw, 9, clean_text)
            else:
                pdf.set_font(font_main, "B", 12)
                pdf.set_text_color(44, 62, 80)
                pdf.multi_cell(pdf.epw, 8, clean_text)
            pdf.set_text_color(0, 0, 0)  
        else:
            pdf.set_font(font_main, "", 10)
            clean_line = line.replace('**', '').strip()
            pdf.set_x(20) 
            pdf.multi_cell(pdf.epw, 6, clean_line, align='L')
            pdf.ln(1)

    pdf.ln(10)
    
    if pdf.get_y() > 230: 
        pdf.add_page()
    
    clean_feedback = feedback_text.replace('**', '')
    
    pdf.set_x(20)
    pdf.set_fill_color(245, 245, 245)
    pdf.set_font(font_main, "B", 10)
    pdf.multi_cell(pdf.epw, 8, "CRITIC'S VERDICT:", fill=True, align='L')
    pdf.set_x(20) 
    pdf.set_font(font_main, "", 9)
    pdf.multi_cell(pdf.epw, 6, clean_feedback, fill=True, align='L')

    return bytes(pdf.output()) #fpdf2 returns bytearray by default, Streamlit needs bytes

st.set_page_config(page_title="Deep Investigator AI", page_icon="🔍", layout="wide")
st.title("🔍 Deep Investigator AI")
st.divider()
st.markdown("Autonomous agent ecosystem for deep research, with built-in critical loop and intelligent market memory.")

# SIDEBAR
with st.sidebar:
    st.header("⚙️ Agent Settings")
    topic = st.text_input("Research topic:", placeholder="e.g. AI Trends in 2026")
    max_revisions = st.slider("Limit of corrections Criticism:", 1, 5, 2, help="How many corrections can the agent make at most?")
    depth = st.slider("Depth of research:", 1, 10, 3, help="How many websites should the agent search?") 
    strictness = st.select_slider("Rigor of Criticism", 
                                   options=["Easy-going", "Standard", "Demanding"],
                                   value="Standard")
    language = st.selectbox("Report language:", ["Polish", "English", "German"])


    col_btn_1, col_btn_2, col_btn_3 = st.columns([0.5, 3, 0.5])
    with col_btn_2:
        start_button = st.button("Run Research 🚀", use_container_width=True)
    
    if st.button("Clear local storage", use_container_width=True):
        from memory_module import clear_memory
        success, count = clear_memory()
        if success:
            st.toast(f"{count} fragments removed", icon='🗑️')
        else:
            st.info("The memory is already empty.")
    
    st.markdown("<hr style='margin: 0px;'>", unsafe_allow_html=True)

# HISTORY
with st.sidebar:
    st.header("🗃️ Research history")
    if not st.session_state.history:
        st.caption("No results.")
    else:
        for i, item in enumerate(reversed(st.session_state.history)):
            col_text, col_del = st.columns([4, 1], vertical_alignment="center")
            with col_text:
                if st.button(f"🔍 {item['topic']}", key=f"hist_{i}"):
                    st.session_state.final_state = {
                        "report": item['report'],
                        "critic_feedback": item['feedback'],
                        "revision_count": item.get('revisions', 0)
                    }
                    st.session_state.current_topic = item['topic']
                    st.rerun()
            with col_del:
                if st.button("❌", key=f"del_{i}", use_container_width=True):
                    idx = len(st.session_state.history) - 1 - i
                    st.session_state.history.pop(idx)
                    st.rerun()
                    
    st.markdown("<hr style='margin: 0px;'>", unsafe_allow_html=True)
    st.sidebar.caption("👨‍💻 Created by: [Julia Knopik](https://github.com/juliaknopik)")
 
# MAIN LOGIC
if start_button and topic:
    with st.status("Agent starts work...", expanded=True) as status:
        st.write("🗺️I'm planning my research path...")
        
        inputs = {
            "topic": topic, 
            "research_depth": depth,
            "revision_count": 0,
            "language": language,
            "report": "",
            "max_revisions": max_revisions,
            "critic_feedback": "",
            "config": {"strictness": strictness},
        }

        full_state = inputs.copy()

        for step in app.stream(inputs):
            for node_name, node_values in step.items():
                full_state.update(node_values)
                
                if node_name == "researcher":
                    st.write(f"🔍 Researcher prepared a report (Sample {full_state.get('revision_count', 0)})")
                
                if node_name == "critic":
                    st.write("⚖️ The critic assessed the report...")
                    fb = node_values.get('critic_feedback', '').upper()
                    
                    if any(word in fb for word in SUCCESS_WORDS):
                        st.write("✅ The critic approved the content!")
                    else:
                        st.write("🔄 The critic asked for corrections...")
        
        final_fb = full_state.get('critic_feedback', '').upper()
        if any(word in final_fb for word in SUCCESS_WORDS):
            status.update(label="✅ Research complete & Approved!", state="complete", expanded=False)
        else:
            status.update(label="⚠️ Research finished (Limit reached)", state="error", expanded=False)
        

    st.session_state.final_state = {
        "report": full_state.get("report", ""),
        "critic_feedback": full_state.get("critic_feedback", ""),
        "revision_count": full_state.get("revision_count", 0)
    }
    st.session_state.current_topic = topic

    if st.session_state.final_state["report"]:
        if not any(h['topic'] == topic for h in st.session_state.history):
            st.session_state.history.append({
                "topic": topic,
                "report": st.session_state.final_state["report"],
                "feedback": st.session_state.final_state["critic_feedback"],
                "revisions": st.session_state.final_state["revision_count"]
            })
    
    st.rerun()

elif start_button and not topic:
    st.warning("Enter a subject so the agent knows what to look for!")

if st.session_state.final_state is not None:
    display_state = st.session_state.final_state
    display_topic = st.session_state.current_topic
    
    check_fb = display_state.get("critic_feedback", "").upper()
    is_approved = any(word in check_fb for word in SUCCESS_WORDS)

    if is_approved:
        st.success(f"✅ Results approved for: {display_topic}")
    else:
        st.error(f"⚠️ Results (Unapproved) for: {display_topic}")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        report_text = display_state.get("report", "No report content.")
        st.markdown(report_text)
        
    with col2:
        st.header("⚖️ Critic's Verdict")
        feedback_text = display_state.get("critic_feedback", "No critic's opinion.")
        
        if is_approved:
            st.info(feedback_text)
        else:
            st.warning(feedback_text)
        
        rev_count = display_state.get("revision_count", display_state.get("revisions", 0))
        st.metric("Number of iterations", rev_count)

    st.divider()
    st.subheader("📥 Download a professional report")

    # safe text download
    pdf_data = create_pdf(
        display_topic, 
        report_text, 
        feedback_text
    )

    st.download_button(
        label="Download the report as PDF📄",
        data=pdf_data,
        file_name=f"raport_{display_topic.replace(' ', '_')}.pdf",
        mime="application/pdf",
    )
    
    
