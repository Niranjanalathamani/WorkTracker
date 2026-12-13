"""Streamlit Web UI for Daily Work Tracker - Enhanced with Dark Mode & Advanced Features."""
import streamlit as st
from datetime import date, datetime, timedelta
from pathlib import Path
import json
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from config import get_config, Config
from storage import WorkTrackerStorage
from ai_enhancer import WorkEntryEnhancer, test_ollama_connection


# Page config - MUST be first Streamlit command
st.set_page_config(
    page_title="Work Tracker",
    page_icon=":material/edit_note:",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': "Work Tracker — Daily logging with AI enhancement. Mon-Fri work week."
    }
)

# Custom CSS for clean, professional look with theme-aware colors
st.markdown("""
<style>
    /* Main header styling */
    .main-header {font-size: 1.8rem; font-weight: 600; margin-bottom: 0.25rem;}
    .sub-header {font-size: 1rem; color: var(--text-color-secondary, #6b7280); margin-bottom: 1rem;}
    .day-badge {display: inline-flex; align-items: center; gap: 0.5rem; padding: 0.5rem 1rem; border-radius: 9999px; font-weight: 500; font-size: 0.95rem;}
    
    /* Section cards */
    .section-card {background: var(--secondary-background-color, #f3f4f6); border-radius: 12px; padding: 1.25rem; margin-bottom: 1rem; border: 1px solid var(--border-color, #d1d5db);}
    .entry-preview {background: var(--background-color, #fafbfc); border: 1px solid var(--border-color, #d1d5db); border-radius: 10px; padding: 1rem; margin-top: 0.5rem;}
    
    /* Badges */
    .tech-badge {display: inline-flex; align-items: center; padding: 0.2rem 0.6rem; border-radius: 9999px; font-size: 0.75rem; font-weight: 500; margin: 0.15rem; background: var(--primary-color-light, #dbeafe); color: var(--primary-color-dark, #1e40af);}
    .category-badge {display: inline-flex; align-items: center; padding: 0.25rem 0.7rem; border-radius: 9999px; font-size: 0.8rem; font-weight: 600; margin: 0.15rem;}
    .priority-badge {display: inline-flex; align-items: center; padding: 0.2rem 0.5rem; border-radius: 6px; font-size: 0.7rem; font-weight: 600; text-transform: uppercase;}
    
    /* Summary box */
    .summary-box {background: var(--secondary-background-color, #f3f4f6); border-left: 4px solid var(--primary-color, #2F5496); padding: 1rem 1.25rem; margin: 1rem 0; border-radius: 0 8px 8px 0; line-height: 1.6;}
    
    /* Button styling */
    .stButton > button {border-radius: 8px; font-weight: 500; transition: all 0.2s;}
    .stButton > button[kind="primary"] {background: var(--primary-color, #2F5496); border-color: var(--primary-color, #2F5496);}
    .stButton > button[kind="primary"]:hover {filter: brightness(1.1);}
    .stButton > button[kind="secondary"] {background: var(--secondary-background-color, #f3f4f6); border-color: var(--border-color, #d1d5db); color: var(--text-color, #1f2937);}
    
    /* Form styling */
    .stTextArea textarea {font-family: 'Inter', sans-serif; border-radius: 8px; border: 1px solid var(--border-color, #d1d5db);}
    .stSelectbox > div > div {border-radius: 8px;}
    
    /* Metric cards */
    .metric-card {background: var(--background-color, #fafbfc); border-radius: 10px; padding: 1rem; border: 1px solid var(--border-color, #d1d5db); text-align: center;}
    
    /* Hide streamlit footer only; keep header & sidebar toggle working */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Toast styling */
    .stToast {border-radius: 10px;}
    
    /* Expander styling */
    .stExpander {border: 1px solid var(--border-color, #d1d5db); border-radius: 10px;}
    .stExpander > summary {font-weight: 500;}
    
    /* Date input styling */
    .stDateInput > div > div > input {border-radius: 8px;}
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if 'storage' not in st.session_state:
        st.session_state.storage = WorkTrackerStorage()
    if 'enhancer' not in st.session_state:
        st.session_state.enhancer = WorkEntryEnhancer()
    if 'enhanced_preview' not in st.session_state:
        st.session_state.enhanced_preview = None
    if 'ollama_available' not in st.session_state:
        st.session_state.ollama_available = test_ollama_connection()
    if 'active_tab' not in st.session_state:
        st.session_state.active_tab = "Today"
    if 'selected_date' not in st.session_state:
        st.session_state.selected_date = date.today()
    if 'show_past_date_picker' not in st.session_state:
        st.session_state.show_past_date_picker = False
    if 'summary_length' not in st.session_state:
        st.session_state.summary_length = "Concise"  # Concise or Detailed
    if 'sidebar_open' not in st.session_state:
        st.session_state.sidebar_open = True
    if 'theme_mode' not in st.session_state:
        st.session_state.theme_mode = "Light"
    if 'clear_work_input' not in st.session_state:
        st.session_state.clear_work_input = False


def apply_theme_css(mode: str) -> None:
    """Apply Light or full Black/Dark theme CSS overrides immediately."""
    if mode == "Dark":
        st.markdown("""
        <style>
            :root {
                --background-color: #090D16;
                --secondary-background-color: #111827;
                --text-color: #F8FAFC;
                --text-color-secondary: #94A3B8;
                --border-color: #273244;
                --primary-color: #60A5FA;
            }
            [data-testid="stAppViewContainer"], .stApp, .main, [data-testid="stMain"] {
                background-color: #090D16 !important;
                color: #F8FAFC !important;
            }
            [data-testid="stSidebar"], [data-testid="stSidebarContent"] {
                background-color: #05080F !important;
                color: #F8FAFC !important;
                border-right: 1px solid #1F2937 !important;
            }
            [data-testid="stHeader"], [data-testid="stToolbar"] {
                background-color: #090D16 !important;
                color: #F8FAFC !important;
            }
            .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp label, .stApp span, .stApp li {
                color: #F8FAFC !important;
            }
            .stCaption, [data-testid="stCaptionContainer"] * {
                color: #94A3B8 !important;
            }
            .section-card, .entry-preview, .summary-box, .metric-card,
            [data-testid="stForm"], [data-testid="stExpander"],
            [data-testid="stMetric"], [data-testid="stAlert"],
            [data-testid="stPopoverBody"] {
                background-color: #111827 !important;
                color: #F8FAFC !important;
                border-color: #273244 !important;
            }
            .stTextArea textarea, .stTextInput input, .stDateInput input,
            .stSelectbox div[data-baseweb="select"] > div,
            [data-baseweb="base-input"] {
                background-color: #0F172A !important;
                color: #F8FAFC !important;
                border-color: #334155 !important;
            }
            .stButton > button[kind="secondary"], .stFormSubmitButton > button[kind="secondary"],
            [data-testid="stPopover"] button {
                background-color: #1E293B !important;
                color: #F8FAFC !important;
                border-color: #334155 !important;
            }
            .stButton > button[kind="secondary"]:hover, [data-testid="stPopover"] button:hover {
                background-color: #334155 !important;
            }
            [data-baseweb="tab-list"] {
                background-color: #090D16 !important;
                border-bottom: 1px solid #273244 !important;
            }
            [data-baseweb="tab"] {
                color: #94A3B8 !important;
                background-color: transparent !important;
            }
            [data-baseweb="tab"][aria-selected="true"] {
                color: #60A5FA !important;
            }
            [data-testid="stDataFrame"] {
                background-color: #111827 !important;
            }
        </style>
        """, unsafe_allow_html=True)


def get_work_day_info(target_date: date) -> dict:
    """Get work day information (Mon-Fri only)."""
    day_name = target_date.strftime("%A")
    is_weekend = target_date.weekday() >= 5  # Sat=5, Sun=6
    is_today = target_date == date.today()
    
    # Next work day logic (Mon-Fri)
    if target_date.weekday() == 4:  # Friday
        next_work_day = target_date + timedelta(days=3)  # Monday
    elif target_date.weekday() == 5:  # Saturday
        next_work_day = target_date + timedelta(days=2)  # Monday
    elif target_date.weekday() == 6:  # Sunday
        next_work_day = target_date + timedelta(days=1)  # Monday
    else:
        next_work_day = target_date + timedelta(days=1)
    
    return {
        'date': target_date,
        'date_str': target_date.strftime("%Y-%m-%d"),
        'day_name': day_name,
        'is_weekend': is_weekend,
        'is_today': is_today,
        'next_work_day': next_work_day,
        'next_work_day_str': next_work_day.strftime("%Y-%m-%d"),
        'next_work_day_name': next_work_day.strftime("%A"),
    }


def render_sidebar():
    """Render sidebar with stats and settings."""
    with st.sidebar:
        # Sidebar header with toggle hint
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown('<div class="main-header">Work Tracker</div>', unsafe_allow_html=True)
        with col2:
            st.write("")
        
        # Current day display (Mon-Fri only)
        today_info = get_work_day_info(date.today())
        day_color = "#16A34A" if today_info['is_today'] else "#2F5496"
        st.markdown(f"""
        <div style="padding: 0.75rem; border-radius: 8px; background: var(--secondary-background-color, #f3f4f6); border: 1px solid var(--border-color, #d1d5db); margin-bottom: 1rem;">
            <div style="font-size: 0.8rem; color: var(--text-color-secondary, #6b7280); text-transform: uppercase; letter-spacing: 0.05em;">Today</div>
            <div style="font-size: 1.1rem; font-weight: 600; color: {day_color};">{today_info['day_name']}, {today_info['date_str']}</div>
            <div style="font-size: 0.75rem; color: var(--text-color-secondary, #6b7280); margin-top: 0.25rem;">
                Next work day: {today_info['next_work_day_name']} ({today_info['next_work_day_str']})
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Ollama status
        if st.session_state.ollama_available:
            st.success(":material/smart_toy: AI Enhancement Active")
        else:
            st.warning(":material/warning: AI Offline (fallback mode)")
            if st.button(":material/refresh: Retry Connection", use_container_width=True):
                st.session_state.ollama_available = test_ollama_connection()
                st.rerun()
        
        st.divider()
        
        # Theme & Appearance Settings
        with st.expander(":material/palette: Appearance", expanded=False):
            theme_choice = st.segmented_control(
                "Theme",
                options=["Light", "Dark"],
                default=st.session_state.theme_mode,
                key="theme_selector",
                help="Switch between Light and Dark mode.",
            )
            if theme_choice and theme_choice != st.session_state.theme_mode:
                st.session_state.theme_mode = theme_choice
                st.rerun()
        
        # Quick stats (single instance)
        stats = st.session_state.storage.get_stats()
        st.markdown("### :material/analytics: Quick Stats")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Entries", stats['total_entries'])
            st.metric("Days Tracked", stats['unique_days'])
        with col2:
            if stats['date_range'][0]:
                st.caption(f"From: {stats['date_range'][0]}")
                st.caption(f"To: {stats['date_range'][1]}")
        
        if stats['categories']:
            st.markdown("**Top Categories**")
            for cat, count in list(stats['categories'].items())[:5]:
                st.caption(f":material/label: {cat}: {count}")
        
        if stats['technologies']:
            st.markdown("**Top Technologies**")
            for tech, count in list(stats['technologies'].items())[:8]:
                st.caption(f":material/code: {tech}: {count}")
        
        st.divider()
        
        # Settings
        st.markdown("### :material/settings: Settings")
        config = get_config()
        
        new_model = st.text_input("Ollama Model", value=config.llm_model, help="e.g., llama3.1:8b, mistral:7b, phi3:mini")
        if new_model != config.llm_model:
            config.llm_model = new_model
            st.session_state.enhancer = WorkEntryEnhancer(new_model)
            st.rerun()
        
        # Summary length preference
        st.session_state.summary_length = st.segmented_control(
            "Summary Style",
            options=["Concise", "Detailed"],
            default=st.session_state.summary_length,
            help="Concise = 2-3 paragraphs, Detailed = 4-5 paragraphs"
        )
        
        # Email reminder settings
        with st.expander(":material/email: Email Reminders"):
            email_enabled = st.checkbox("Enable 4:30 PM Reminder", value=False)
            if email_enabled:
                reminder_email = st.text_input("Recipient Email", value="niranjana.k@incture.com")
                sender_email = st.text_input(
                    "Sender Gmail / SMTP Email",
                    value=os.environ.get("SENDER_EMAIL", ""),
                    placeholder="you@gmail.com",
                )
                sender_password = st.text_input(
                    "SMTP App Password",
                    value=os.environ.get("SENDER_PASSWORD", ""),
                    type="password",
                    placeholder="16-char Gmail App Password",
                )
                if st.button("Test Email Now", use_container_width=True):
                    ok, msg = send_reminder_email(
                        reminder_email,
                        sender_email=sender_email.strip(),
                        sender_password=sender_password.strip(),
                    )
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)
        
        st.divider()
        
        # Export
        if st.button(":material/download: Download Excel", use_container_width=True):
            with open(config.excel_file, "rb") as f:
                st.download_button(
                    "Download Work Tracker",
                    f.read(),
                    file_name=f"work_tracker_{date.today().strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
        
        # Clear history (checkbox outside button so it works cleanly in Streamlit)
        if st.session_state.storage.get_stats()['total_entries'] > 0:
            confirm_clear = st.checkbox("Confirm delete all data", key="confirm_clear_all")
            if st.button(
                ":material/delete_sweep: Clear All Data",
                type="secondary",
                use_container_width=True,
                disabled=not confirm_clear,
            ):
                st.session_state.storage.clear_all()
                st.session_state.enhanced_preview = None
                st.session_state.clear_work_input = True
                st.toast("All data cleared!", icon=":material/check_circle:")
                st.rerun()


def render_citation_badge(citation, index):
    """Render a citation badge."""
    cat_colors = {
        'Development': '#2F5496', 'Testing': '#16A34A', 'Documentation': '#CA8A04',
        'Meetings': '#EA580C', 'Code Review': '#7C3AED', 'Debugging': '#DC2626',
        'Deployment': '#0891B2', 'Research': '#6366F1', 'Learning': '#EC4899',
        'Planning': '#14B8A6', 'Support': '#F97316', 'Other': '#6B7280'
    }
    color = cat_colors.get(citation['category'], '#6B7280')
    st.markdown(f"""
    <span class="category-badge" style="background: {color}20; color: {color}; border: 1px solid {color}40;">
        {citation['category']}
    </span>
    """, unsafe_allow_html=True)
    if citation['technologies']:
        tech_html = " ".join([f'<span class="tech-badge">{t}</span>' for t in citation['technologies']])
        st.markdown(tech_html, unsafe_allow_html=True)


def get_recent_work_days(count: int = 5) -> list:
    """Get recent work days (Mon-Fri only) going back from today."""
    work_days = []
    current = date.today()
    while len(work_days) < count:
        if current.weekday() < 5:  # Mon-Fri
            work_days.append(current)
        current -= timedelta(days=1)
    return work_days


def render_today_tab():
    """Today's work entry tab with past date support (Mon-Fri only)."""
    selected = st.session_state.selected_date
    selected_info = get_work_day_info(selected)
    
    st.markdown('<div class="main-header">Log Work</div>', unsafe_allow_html=True)
    
    # Date selector with quick buttons (Mon-Fri only)
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        if st.session_state.show_past_date_picker:
            picked_date = st.date_input(
                "Select Date",
                value=selected,
                max_value=date.today(),
                min_value=date.today() - timedelta(days=14),
                key="date_picker",
                label_visibility="collapsed"
            )
            # Validate: only allow work days
            if picked_date != selected:
                if picked_date.weekday() >= 5:
                    st.warning("Weekends not available. Please select a weekday (Mon-Fri).")
                else:
                    st.session_state.selected_date = picked_date
                    st.session_state.enhanced_preview = None
                    st.rerun()
        else:
            # Quick date buttons (recent work days only)
            recent_work_days = get_recent_work_days(5)
            btn_cols = st.columns(5)
            for i, d in enumerate(recent_work_days):
                di = get_work_day_info(d)
                label = "Today" if i == 0 else ("Yesterday" if i == 1 else di['day_name'][:3])
                if btn_cols[i].button(label, use_container_width=True, type="primary" if d == selected else "secondary"):
                    st.session_state.selected_date = d
                    st.session_state.enhanced_preview = None
                    st.rerun()
            with st.expander(":material/calendar_month: More dates (past 2 weeks)"):
                picked = st.date_input(
                    "Pick date",
                    value=selected,
                    max_value=date.today(),
                    min_value=date.today() - timedelta(days=14),
                    label_visibility="collapsed"
                )
                if picked != selected:
                    if picked.weekday() >= 5:
                        st.warning("Weekends not available. Please select a weekday (Mon-Fri).")
                    else:
                        st.session_state.selected_date = picked
                        st.session_state.enhanced_preview = None
                        st.rerun()
    
    with col2:
        if st.button(":material/chevron_left: Past 2 Weeks", use_container_width=True):
            st.session_state.show_past_date_picker = not st.session_state.show_past_date_picker
            st.rerun()
    
    with col3:
        is_selected_today = selected == date.today()
        st.markdown(f"""
        <div style="text-align: center; padding: 0.5rem; border-radius: 8px; background: var(--secondary-background-color); border: 1px solid var(--border-color);">
            <div style="font-size: 0.7rem; color: var(--text-color-secondary);">Selected</div>
            <div style="font-weight: 600; color: {'#16A34A' if is_selected_today else '#2F5496'};">
                {selected_info['day_name']}
            </div>
            <div style="font-size: 0.75rem; color: var(--text-color-secondary);">{selected_info['date_str']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Check existing entries for selected date
    selected_str = selected_info['date_str']
    existing = st.session_state.storage.get_entries_for_period(selected_str, selected_str)
    has_entry = len(existing) > 0
    
    if has_entry:
        st.info(f":material/info: You have {len(existing)} entry(ies) for {selected_info['day_name']} ({selected_str})")
        with st.expander(":material/visibility: View existing entries"):
            for i, e in enumerate(existing, 1):
                ec1, ec2 = st.columns([5, 1])
                with ec1:
                    st.markdown(f"**{i}. {e['category']}** — {e['enhanced_text']}")
                    if e['technologies']:
                        st.caption(":material/code: " + ", ".join(e['technologies']))
                with ec2:
                    if st.button("Delete", key=f"del_entry_{selected_str}_{i}", type="secondary", use_container_width=True):
                        st.session_state.storage.delete_daily_entry(selected_str, e['enhanced_text'])
                        st.toast("Entry deleted.", icon=":material/delete:")
                        st.rerun()
    
    st.divider()
    
    # Clear input box if a save just completed
    if st.session_state.pop("clear_work_input", False):
        st.session_state["work_input"] = ""

    # Input form
    with st.form("today_entry_form", clear_on_submit=False):
        # Work input
        raw_input = st.text_area(
            "What did you work on?",
            placeholder="Example: Fixed the login bug in auth module, wrote unit tests for new API endpoints, reviewed PR #234",
            height=120,
            help="Write naturally. AI will enhance grammar, categorize, and detect technologies. You can regenerate if not satisfied.",
            key="work_input"
        )
        
        # Enhancement options
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            enhance_clicked = st.form_submit_button(":material/auto_awesome: Enhance with AI", use_container_width=True)
        with col2:
            regen_clicked = st.form_submit_button(":material/refresh: Regenerate", use_container_width=True, disabled=st.session_state.enhanced_preview is None)
        with col3:
            save_clicked = st.form_submit_button(":material/save: Save Entry", type="primary", use_container_width=True)
    
    # Handle enhancement
    if (enhance_clicked or regen_clicked) and raw_input.strip():
        with st.spinner("Enhancing with AI..."):
            enhanced = st.session_state.enhancer.enhance_entry(raw_input.strip(), selected_str)
            st.session_state.enhanced_preview = enhanced
        st.toast("Enhanced!" if enhance_clicked else "Regenerated!", icon=":material/auto_awesome:")
    
    # Show preview
    if st.session_state.enhanced_preview:
        enhanced = st.session_state.enhanced_preview
        st.markdown("### :material/preview: Preview")
        
        with st.container():
            st.markdown('<div class="entry-preview">', unsafe_allow_html=True)
            
            col1, col2 = st.columns([2, 1])
            with col1:
                st.markdown(f"**Enhanced:** {enhanced['enhanced_text']}")
                
                if enhanced['key_accomplishments']:
                    st.markdown("**Key Accomplishments:**")
                    for acc in enhanced['key_accomplishments']:
                        st.markdown(f":material/check: {acc}")
                
                if enhanced['next_steps']:
                    st.markdown("**Suggested Next Steps:**")
                    for ns in enhanced['next_steps']:
                        st.markdown(f":material/arrow_forward: {ns}")
            
            with col2:
                render_citation_badge(enhanced, 0)
                
                if enhanced['duration_hours']:
                    st.caption(f":material/timer: Est. Duration: {enhanced['duration_hours']} hrs")
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Delete option
        if st.button(":material/delete: Discard & Start Over", type="secondary"):
            st.session_state.enhanced_preview = None
            st.rerun()
    
    # Save entry
    if save_clicked and raw_input.strip():
        with st.spinner("Saving..."):
            if st.session_state.enhanced_preview:
                enhanced = st.session_state.enhanced_preview
            else:
                enhanced = st.session_state.enhancer.enhance_entry(raw_input.strip(), selected_str)
            
            enhanced['date'] = selected_str
            st.session_state.storage.add_daily_entry(enhanced)
            
            st.session_state.enhanced_preview = None
            st.session_state.clear_work_input = True
            st.toast(f"Saved to {selected_info['day_name']}!", icon=":material/check_circle:")
            
            if selected == date.today():
                st.session_state.active_tab = "Tomorrow"
            st.rerun()


def render_tomorrow_tab():
    """Next work day planning tab."""
    today_info = get_work_day_info(date.today())
    next_day = today_info['next_work_day']
    next_day_str = today_info['next_work_day_str']
    next_day_name = today_info['next_work_day_name']
    
    st.markdown('<div class="main-header">Next Work Day Plan</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-header">Plan for {next_day_name} ({next_day_str}) — tasks carry forward automatically</div>', unsafe_allow_html=True)
    
    # Show pending tasks for next work day
    pending = st.session_state.storage.get_pending_next_day_tasks(next_day_str)
    
    if pending:
        st.markdown(f"### :material/checklist: Planned for {next_day_name}")
        for i, task in enumerate(pending, 1):
            priority_colors = {'High': '#DC2626', 'Medium': '#CA8A04', 'Low': '#16A34A'}
            p_color = priority_colors.get(task['priority'], '#6B7280')
            
            with st.container(border=True):
                col1, col2, col3 = st.columns([5, 1, 1])
                with col1:
                    st.markdown(f"**{i}. {task['task']}**")
                    if task['notes']:
                        st.caption(f":material/sticky_note: {task['notes']}")
                with col2:
                    cat_colors = {
                        'Development': '#2F5496', 'Testing': '#16A34A', 'Documentation': '#CA8A04',
                        'Meetings': '#EA580C', 'Code Review': '#7C3AED', 'Debugging': '#DC2626',
                        'Deployment': '#0891B2', 'Research': '#6366F1', 'Learning': '#EC4899',
                        'Planning': '#14B8A6', 'Support': '#F97316', 'Other': '#6B7280'
                    }
                    color = cat_colors.get(task['category'], '#6B7280')
                    st.markdown(f"""
                    <span class="category-badge" style="background: {color}20; color: {color}; border: 1px solid {color}40;">
                        {task['category']}
                    </span>
                    """, unsafe_allow_html=True)
                with col3:
                    st.markdown(f"""
                    <span class="priority-badge" style="background: {p_color}20; color: {p_color}; border: 1px solid {p_color}40;">
                        {task['priority']}
                    </span>
                    """, unsafe_allow_html=True)
    
    st.divider()
    
    # Add new next-day task
    with st.form("next_day_form", clear_on_submit=True):
        st.markdown("### :material/add: Add Task")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            task_text = st.text_area(
                "Task description",
                placeholder="Example: Deploy fix to staging, run integration tests, monitor webhook success rate",
                height=100
            )
        
        with col2:
            category = st.selectbox("Category", get_config().categories, index=0)
            priority = st.selectbox("Priority", ["High", "Medium", "Low"], index=1)
            notes = st.text_input("Notes (optional)", placeholder="Ticket #, dependencies, etc.")
        
        if st.form_submit_button(":material/event_available: Add to Plan", type="primary", use_container_width=True):
            if task_text.strip():
                task = {
                    'date': next_day_str,
                    'task': task_text.strip(),
                    'category': category,
                    'priority': priority,
                    'notes': notes.strip()
                }
                st.session_state.storage.add_next_day_task(task)
                st.toast("Added to plan!", icon=":material/check_circle:")
                st.rerun()


def render_weekly_tab():
    """Weekly summary tab (Mon-Fri focus)."""
    st.markdown('<div class="main-header">Weekly Recap</div>', unsafe_allow_html=True)
    
    today = date.today()
    # Get current week (Monday start)
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=4)  # Friday only for work week
    
    # Week selector
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        selected_start = st.date_input("Week Starting (Mon)", value=week_start, key="week_start")
    with col2:
        selected_end = selected_start + timedelta(days=4)
        st.date_input("Week Ending (Fri)", value=selected_end, disabled=True, key="week_end")
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button(":material/refresh: Regenerate", use_container_width=True, key="weekly_regenerate"):
            st.session_state.force_weekly = True
    
    start_str = selected_start.strftime("%Y-%m-%d")
    end_str = selected_end.strftime("%Y-%m-%d")
    
    # Get entries for Mon-Fri
    entries = st.session_state.storage.get_entries_for_period(start_str, end_str)
    
    # Filter to work days only
    work_entries = []
    for e in entries:
        e_date = datetime.strptime(e['date'], "%Y-%m-%d").date()
        if e_date.weekday() < 5:  # Mon-Fri
            work_entries.append(e)
    
    # Check existing summary
    existing_summary = st.session_state.storage.get_latest_weekly_summary(start_str)
    
    if work_entries:
        st.markdown(f"### :material/calendar_today: {start_str} to {end_str} — {len(work_entries)} entries")
        
        # Compact stats row
        from collections import Counter
        cat_counts = Counter(e['category'] for e in work_entries)
        tech_counts = Counter()
        for e in work_entries:
            tech_counts.update(e.get('technologies', []))
        
        # Metrics row
        cols = st.columns(4)
        cols[0].metric("Work Days", len(set(e['date'] for e in work_entries)))
        cols[1].metric("Total Entries", len(work_entries))
        cols[2].metric("Categories", len(cat_counts))
        cols[3].metric("Technologies", len(tech_counts))
        
        # Category breakdown
        with st.expander(":material/pie_chart: Category Breakdown"):
            for cat, count in cat_counts.most_common():
                pct = count / len(work_entries) * 100
                st.caption(f"• {cat}: {count} ({pct:.0f}%)")
        
        # Technology breakdown
        with st.expander(":material/code: Top Technologies"):
            for tech, count in tech_counts.most_common(10):
                st.caption(f"• {tech}: {count}")
        
        st.divider()
        
        # Summary section
        if existing_summary and not st.session_state.get('force_weekly'):
            st.markdown("### :material/summarize: Weekly Summary")
            st.markdown(f'<div class="summary-box">{existing_summary}</div>', unsafe_allow_html=True)
            
            col1, col2 = st.columns([1, 3])
            with col1:
                if st.button(":material/refresh: Regenerate Summary", use_container_width=True, key="weekly_regenerate_summary"):
                    st.session_state.force_weekly = True
                    st.rerun()
        else:
            with st.spinner("Generating weekly summary..."):
                summary = st.session_state.enhancer.generate_weekly_summary(work_entries, start_str, end_str)
                
                # Make concise if preferred
                if st.session_state.summary_length == "Concise":
                    # Truncate to ~2 paragraphs
                    paragraphs = summary.split('\n\n')
                    summary = '\n\n'.join(paragraphs[:2])
                
                st.session_state.storage.add_weekly_summary(start_str, end_str, summary, work_entries)
                st.session_state.force_weekly = False
                st.rerun()
    else:
        st.info(f":material/event_busy: No work entries for this week ({start_str} to {end_str}).")
        st.caption("Log work in the 'Log Work' tab for past days using the date picker.")


def render_monthly_tab():
    """Monthly summary tab."""
    st.markdown('<div class="main-header">Monthly Recap</div>', unsafe_allow_html=True)
    
    today = date.today()
    
    # Month selector
    months = [(today.replace(day=1) - timedelta(days=i*30)).replace(day=1) for i in range(6)]
    col1, col2 = st.columns([3, 1])
    with col1:
        selected_month = st.selectbox(
            "Select Month",
            options=months,
            format_func=lambda d: d.strftime("%B %Y"),
            key="month_select",
            label_visibility="collapsed"
        )
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button(":material/refresh: Regenerate", use_container_width=True, key="monthly_regenerate"):
            st.session_state.force_monthly = True
    
    month_str = selected_month.strftime("%Y-%m")
    year, month = selected_month.year, selected_month.month
    
    # Get entries
    entries = st.session_state.storage.get_monthly_entries(year, month)
    
    # Filter to work days only
    work_entries = []
    for e in entries:
        e_date = datetime.strptime(e['date'], "%Y-%m-%d").date()
        if e_date.weekday() < 5:
            work_entries.append(e)
    
    existing_summary = st.session_state.storage.get_latest_monthly_summary(month_str)
    
    if work_entries:
        work_days = len(set(e['date'] for e in work_entries))
        st.markdown(f"### :material/calendar_today: {selected_month.strftime('%B %Y')} — {len(work_entries)} entries over {work_days} work days")
        
        # Compact stats
        from collections import Counter
        cat_counts = Counter(e['category'] for e in work_entries)
        tech_counts = Counter()
        for e in work_entries:
            tech_counts.update(e.get('technologies', []))
        
        cols = st.columns(4)
        cols[0].metric("Work Days", work_days)
        cols[1].metric("Total Entries", len(work_entries))
        cols[2].metric("Categories", len(cat_counts))
        cols[3].metric("Technologies", len(tech_counts))
        
        # Top categories & tech
        col1, col2 = st.columns(2)
        with col1:
            with st.expander(":material/pie_chart: Categories"):
                for cat, count in cat_counts.most_common():
                    pct = count / len(work_entries) * 100
                    st.caption(f"• {cat}: {count} ({pct:.0f}%)")
        
        with col2:
            with st.expander(":material/code: Top Technologies"):
                for tech, count in tech_counts.most_common(10):
                    st.caption(f"• {tech}: {count}")
        
        st.divider()
        
        # Summary
        if existing_summary and not st.session_state.get('force_monthly'):
            st.markdown("### :material/summarize: Monthly Summary")
            st.markdown(f'<div class="summary-box">{existing_summary}</div>', unsafe_allow_html=True)
            
            if st.button(":material/refresh: Regenerate Summary", use_container_width=True, key="monthly_regenerate_summary"):
                st.session_state.force_monthly = True
                st.rerun()
        else:
            with st.spinner("Generating monthly summary..."):
                summary = st.session_state.enhancer.generate_monthly_summary(work_entries, selected_month.strftime("%B %Y"))
                
                if st.session_state.summary_length == "Concise":
                    paragraphs = summary.split('\n\n')
                    summary = '\n\n'.join(paragraphs[:3])
                
                st.session_state.storage.add_monthly_summary(month_str, summary, work_entries)
                st.session_state.force_monthly = False
                st.rerun()
    else:
        st.info(f":material/event_busy: No work entries for {selected_month.strftime('%B %Y')}.")


def render_history_tab():
    """History/browse tab with filters (Mon-Fri only)."""
    st.markdown('<div class="main-header">Entry History</div>', unsafe_allow_html=True)
    
    # Filters
    col1, col2, col3 = st.columns([2, 2, 2])
    with col1:
        start_date = st.date_input("From", value=date.today() - timedelta(days=30), key="hist_start")
    with col2:
        end_date = st.date_input("To", value=date.today(), key="hist_end")
    with col3:
        category_filter = st.selectbox("Category", ["All"] + get_config().categories, key="hist_cat")
    
    # Always filter to work days only (Mon-Fri)
    entries = st.session_state.storage.get_entries_for_period(
        start_date.strftime("%Y-%m-%d"),
        end_date.strftime("%Y-%m-%d")
    )
    
    if category_filter != "All":
        entries = [e for e in entries if e['category'] == category_filter]
    
    # Filter to work days only
    entries = [e for e in entries if datetime.strptime(e['date'], "%Y-%m-%d").date().weekday() < 5]
    
    if entries:
        st.markdown(f"### :material/list: {len(entries)} entries found (Mon-Fri only)")
        
        # Sort by date desc
        entries.sort(key=lambda x: x['date'], reverse=True)
        
        for e in entries:
            day_obj = datetime.strptime(e['date'], "%Y-%m-%d")
            day_name = day_obj.strftime("%a")
            
            with st.container(border=True):
                col1, col2 = st.columns([5, 1])
                with col1:
                    st.markdown(f"**{e['date']} ({day_name})**")
                    st.markdown(e['enhanced_text'])
                
                with col2:
                    render_citation_badge(e, 0)
                
                if e['key_accomplishments']:
                    with st.expander(":material/expand_more: Details"):
                        for acc in e['key_accomplishments']:
                            st.markdown(f":material/check: {acc}")
                        if e['next_steps']:
                            st.markdown("**Next Steps:**")
                            for ns in e['next_steps']:
                                st.markdown(f":material/arrow_forward: {ns}")
    else:
        st.info(":material/search_off: No entries found for the selected filters.")


def send_reminder_email(
    to_email: str,
    sender_email: str = "",
    sender_password: str = "",
    smtp_server: str = "smtp.gmail.com",
    smtp_port: int = 587,
) -> tuple[bool, str]:
    """Send a test/reminder email via SMTP and return (success, message)."""
    sender = sender_email or os.environ.get("SENDER_EMAIL", "")
    password = sender_password or os.environ.get("SENDER_PASSWORD", "")
    if not sender or not password:
        return (
            False,
            "Email not sent: enter Sender Email & App Password (or set SENDER_EMAIL and SENDER_PASSWORD env vars).",
        )

    try:
        msg = MIMEMultipart()
        msg["From"] = sender
        msg["To"] = to_email
        msg["Subject"] = "Work Tracker Reminder - Test Email"
        msg.attach(
            MIMEText(
                "<p>This is a test reminder from <b>Work Tracker</b>. "
                "Your SMTP reminder configuration is working.</p>",
                "html",
            )
        )
        with smtplib.SMTP(smtp_server, smtp_port, timeout=15) as server:
            server.starttls()
            server.login(sender, password)
            server.send_message(msg)
        return True, f"Test email sent to {to_email}!"
    except Exception as e:
        return False, f"Failed to send email: {e}"


def render_excel_tab():
    """Display the live Excel workbook sheets directly inside the app."""
    import pandas as pd

    st.markdown('<div class="main-header">Excel View</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Live view of your saved Excel workbook without needing to download it</div>', unsafe_allow_html=True)

    excel_path = st.session_state.storage.file_path
    if not excel_path.exists():
        st.info("No Excel data file found yet. Log an entry to create it.")
        return

    sheet_names = st.session_state.storage.wb.sheetnames
    col1, col2 = st.columns([3, 1])
    with col1:
        selected_sheet = st.selectbox("Select Worksheet", sheet_names, key="excel_view_sheet")
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        with open(excel_path, "rb") as f:
            st.download_button(
                ":material/download: Download Excel",
                f.read(),
                file_name=f"work_tracker_{date.today().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key="excel_tab_download",
            )

    df = pd.read_excel(excel_path, sheet_name=selected_sheet)
    if df.empty:
        st.info(f"Worksheet **{selected_sheet}** has no rows yet.")
    else:
        st.caption(f"Showing {len(df)} row(s) from `{excel_path.name}` → `{selected_sheet}`")
        st.dataframe(df, use_container_width=True, hide_index=True)


def main():
    """Main app entry point."""
    init_session_state()
    apply_theme_css(st.session_state.theme_mode)
    
    # Header with working quick menu
    col1, col2 = st.columns([6, 1])
    with col1:
        st.markdown('<div class="main-header">Work Tracker</div>', unsafe_allow_html=True)
        st.caption("Mon-Fri work week · Daily logging with AI enhancement")
    with col2:
        with st.popover(":material/menu: Menu", use_container_width=True):
            st.markdown("**Quick Actions**")
            if st.button(":material/refresh: Retry AI Connection", use_container_width=True, key="menu_retry_ai"):
                st.session_state.ollama_available = test_ollama_connection()
                st.rerun()
            if st.button(":material/delete_sweep: Clear All Entries", use_container_width=True, key="menu_clear_entries"):
                st.session_state.storage.clear_all()
                st.session_state.enhanced_preview = None
                st.session_state.clear_work_input = True
                st.toast("All entries cleared!", icon=":material/check_circle:")
                st.rerun()
            st.caption("Use the top-left arrow `>` to open or collapse the sidebar.")
    
    render_sidebar()
    
    # Main tabs with icons
    tabs = st.tabs([
        ":material/edit_note: Log Work",
        ":material/event: Next Day",
        ":material/date_range: Weekly",
        ":material/calendar_month: Monthly",
        ":material/history: History",
        ":material/table_view: Excel View",
    ])
    
    with tabs[0]:
        render_today_tab()
    
    with tabs[1]:
        render_tomorrow_tab()
    
    with tabs[2]:
        render_weekly_tab()
    
    with tabs[3]:
        render_monthly_tab()
    
    with tabs[4]:
        render_history_tab()
    
    with tabs[5]:
        render_excel_tab()
    
    # Footer
    st.divider()
    st.caption("Work Tracker — Daily logging with AI enhancement. Mon-Fri work week. Data stored locally in Excel.")


if __name__ == "__main__":
    main()