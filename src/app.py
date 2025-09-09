import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import uuid
import json
import os
from pathlib import Path

# Data persistence
DATA_DIR = Path.home() / ".priority_todo_matrix"
PROFILES_FILE = DATA_DIR / "profiles.json"

def ensure_data_directory():
    """Ensure the data directory exists"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

def get_profile_file(profile_name):
    """Get the file path for a specific profile"""
    return DATA_DIR / f"{profile_name}.json"

def load_profiles():
    """Load available profiles"""
    ensure_data_directory()
    if PROFILES_FILE.exists():
        try:
            with open(PROFILES_FILE, 'r') as f:
                return json.load(f)
        except Exception as e:
            st.error(f"Failed to load profiles: {e}")
            return {"default": {"name": "Default", "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}}
    else:
        # Create default profile if none exist
        default_profiles = {"default": {"name": "Default", "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}}
        save_profiles(default_profiles)
        return default_profiles

def save_profiles(profiles):
    """Save profiles metadata"""
    ensure_data_directory()
    try:
        with open(PROFILES_FILE, 'w') as f:
            json.dump(profiles, f, indent=2)
    except Exception as e:
        st.error(f"Failed to save profiles: {e}")

def save_tasks(profile_name):
    """Save tasks to profile-specific JSON file"""
    ensure_data_directory()
    try:
        profile_file = get_profile_file(profile_name)
        with open(profile_file, 'w') as f:
            json.dump(st.session_state.todos, f, indent=2)
    except Exception as e:
        st.error(f"Failed to save tasks for profile {profile_name}: {e}")

def load_tasks(profile_name):
    """Load tasks from profile-specific JSON file"""
    profile_file = get_profile_file(profile_name)
    if profile_file.exists():
        try:
            with open(profile_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            st.error(f"Failed to load tasks for profile {profile_name}: {e}")
            return []
    return []

def create_profile(profile_id, profile_name):
    """Create a new profile"""
    profiles = load_profiles()
    profiles[profile_id] = {
        "name": profile_name,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    save_profiles(profiles)
    # Create empty task file for new profile
    profile_file = get_profile_file(profile_id)
    with open(profile_file, 'w') as f:
        json.dump([], f)

def delete_profile(profile_id):
    """Delete a profile and its tasks"""
    if profile_id == "default":
        st.error("Cannot delete the default profile")
        return False
    
    profiles = load_profiles()
    if profile_id in profiles:
        # Delete profile from metadata
        del profiles[profile_id]
        save_profiles(profiles)
        
        # Delete profile task file
        profile_file = get_profile_file(profile_id)
        if profile_file.exists():
            profile_file.unlink()
        
        return True
    return False

def migrate_old_data():
    """Migrate from old single tasks.json file to profile system"""
    old_tasks_file = DATA_DIR / "tasks.json"
    if old_tasks_file.exists():
        try:
            with open(old_tasks_file, 'r') as f:
                old_tasks = json.load(f)
            
            # Save old tasks to default profile
            default_profile_file = get_profile_file("default")
            with open(default_profile_file, 'w') as f:
                json.dump(old_tasks, f, indent=2)
            
            # Rename old file to avoid confusion
            backup_file = DATA_DIR / "tasks_backup.json"
            old_tasks_file.rename(backup_file)
            
            return True
        except Exception as e:
            st.error(f"Failed to migrate old data: {e}")
            return False
    return False

def initialize_session_state():
    """Initialize session state variables"""
    # Migrate old data if needed
    migrate_old_data()
    
    # Initialize profiles
    if 'profiles' not in st.session_state:
        st.session_state.profiles = load_profiles()
    
    # Initialize current profile
    if 'current_profile' not in st.session_state:
        st.session_state.current_profile = "default"
    
    # Load tasks for current profile
    if 'todos' not in st.session_state:
        st.session_state.todos = load_tasks(st.session_state.current_profile)
    
    if 'selected_todo' not in st.session_state:
        st.session_state.selected_todo = None

def switch_profile(new_profile):
    """Switch to a different profile"""
    if new_profile != st.session_state.current_profile:
        # Save current tasks before switching
        save_tasks(st.session_state.current_profile)
        
        # Switch profile and load new tasks
        st.session_state.current_profile = new_profile
        st.session_state.todos = load_tasks(new_profile)

def add_todo(task, importance, urgency):
    """Add a new todo item"""
    todo_item = {
        'id': str(uuid.uuid4()),
        'task': task,
        'importance': importance,
        'urgency': urgency,
        'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'completed': False
    }
    st.session_state.todos.append(todo_item)
    save_tasks(st.session_state.current_profile)  # Save after adding

def remove_todo(todo_id):
    """Remove a todo item by ID"""
    st.session_state.todos = [todo for todo in st.session_state.todos if todo['id'] != todo_id]
    save_tasks(st.session_state.current_profile)  # Save after removing

def toggle_complete(todo_id):
    """Toggle completion status of a todo item"""
    for todo in st.session_state.todos:
        if todo['id'] == todo_id:
            todo['completed'] = not todo['completed']
            save_tasks(st.session_state.current_profile)  # Save after toggling
            break

def get_quadrant_name(importance, urgency):
    """Get quadrant name based on importance and urgency"""
    if importance >= 2.5 and urgency >= 2.5:
        return "Do First"           # Top Right - Important & Urgent
    elif importance >= 2.5 and urgency < 2.5:
        return "Schedule"       # Bottom Right - Important, Not Urgent
    elif importance < 2.5 and urgency >= 2.5:
        return "Delegate"       # Top Left - Not Important, Urgent
    else:
        return "Don't Do"   # Bottom Left - Not Important, Not Urgent

def create_matrix_plot():
    """Create the priority matrix visualization"""
    if not st.session_state.todos:
        st.info("No tasks to display. Add some tasks first!")
        return
    
    # Filter out completed tasks for matrix display
    active_todos = [todo for todo in st.session_state.todos if not todo['completed']]
    
    if not active_todos:
        st.info("All tasks are completed! Add new tasks to see them on the matrix.")
        return
    
    # Prepare data for plotting
    df = pd.DataFrame(active_todos)
    
    # Create scatter plot
    fig = go.Figure()
    
    # Add quadrant backgrounds
    fig.add_shape(type="rect", x0=2.5, y0=2.5, x1=5, y1=5, fillcolor="lightcoral", opacity=0.3, line_width=0)  # Top Right: Important Urgent
    fig.add_shape(type="rect", x0=2.5, y0=0, x1=5, y1=2.5, fillcolor="gold", opacity=0.3, line_width=0)    # Bottom Right: Important Not Urgent
    fig.add_shape(type="rect", x0=0, y0=2.5, x1=2.5, y1=5, fillcolor="lightblue", opacity=0.3, line_width=0)  # Top Left: Not Important Urgent
    fig.add_shape(type="rect", x0=0, y0=0, x1=2.5, y1=2.5, fillcolor="lightgreen", opacity=0.3, line_width=0)   # Bottom Left: Not Important Not Urgent
    
    # Add quadrant lines
    fig.add_hline(y=2.5, line_dash="dash", line_color="gray")
    fig.add_vline(x=2.5, line_dash="dash", line_color="gray")
    
    # Color code for active tasks (all are incomplete, so use blue)
    colors = ['blue' for _ in active_todos]
    
    # Add scatter points
    fig.add_trace(go.Scatter(
        x=df['importance'],
        y=df['urgency'],
        mode='markers+text',
        marker=dict(size=12, color=colors, opacity=0.8),
        text=df['task'].str[:20] + '...',  # Truncate long task names
        textposition="top center",
        hovertemplate='<b>%{text}</b><br>Importance: %{x:.1f}<br>Urgency: %{y:.1f}<extra></extra>',
        showlegend=False
    ))
    
    # Add quadrant labels
    fig.add_annotation(x=3.75, y=3.75, text="Do First<br>(Important & Urgent)", 
                      showarrow=False, font=dict(size=12, color="darkred"))      # Top Right
    fig.add_annotation(x=3.75, y=1.25, text="Schedule<br>(Important, Not Urgent)", 
                      showarrow=False, font=dict(size=12, color="darkgreen"))   # Bottom Right
    fig.add_annotation(x=1.25, y=3.75, text="Delegate<br>(Not Important, Urgent)", 
                      showarrow=False, font=dict(size=12, color="darkorange"))  # Top Left
    fig.add_annotation(x=1.25, y=1.25, text="Don't Do<br>(Neither Important nor Urgent)", 
                      showarrow=False, font=dict(size=12, color="gray"))        # Bottom Left
    
    # Update layout
    fig.update_layout(
        title="Priority Matrix (Eisenhower Matrix)",
        xaxis_title="Importance",
        yaxis_title="Urgency",
        xaxis=dict(range=[0, 5], dtick=0.5),
        yaxis=dict(range=[0, 5], dtick=0.5),
        width=600,
        height=500,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)

def main():
    st.set_page_config(
        page_title="Priority To-Do Matrix",
        page_icon="📋",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    initialize_session_state()
    
    # Profile selector in sidebar
    with st.sidebar:
        st.header("🔄 Profile Selector")
        
        # Profile selection
        profile_options = {pid: pdata['name'] for pid, pdata in st.session_state.profiles.items()}
        selected_profile = st.selectbox(
            "Select Profile:",
            options=list(profile_options.keys()),
            format_func=lambda x: profile_options[x],
            index=list(profile_options.keys()).index(st.session_state.current_profile),
            key="profile_selector"
        )
        
        # Switch profile if different
        if selected_profile != st.session_state.current_profile:
            switch_profile(selected_profile)
            st.rerun()
        
        st.markdown(f"**Current Profile:** {profile_options[st.session_state.current_profile]}")
    
    st.title("📋 Priority To-Do Matrix")
    st.markdown("Organize your tasks using the Eisenhower Matrix (Importance vs Urgency)")
    
    # Create two columns
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.header("📝 To-Do List")
        
        # Data Management
        with st.expander("💾 Data & Profile Management"):
            current_profile_file = get_profile_file(st.session_state.current_profile)
            st.info(f"**Profile:** {st.session_state.profiles[st.session_state.current_profile]['name']}")
            st.info(f"Tasks saved to: `{current_profile_file}`")
            
            # Profile Management
            st.subheader("👥 Profile Management")
            
            col_add, col_delete = st.columns(2)
            
            with col_add:
                with st.form("add_profile"):
                    new_profile_name = st.text_input("New Profile Name", placeholder="e.g., Work, Personal")
                    if st.form_submit_button("➕ Add Profile"):
                        if new_profile_name:
                            profile_id = new_profile_name.lower().replace(" ", "_")
                            if profile_id not in st.session_state.profiles:
                                create_profile(profile_id, new_profile_name)
                                st.session_state.profiles = load_profiles()
                                st.success(f"Profile '{new_profile_name}' created!")
                                st.rerun()
                            else:
                                st.error("Profile already exists!")
                        else:
                            st.error("Please enter a profile name")
            
            with col_delete:
                deletable_profiles = {pid: pdata['name'] for pid, pdata in st.session_state.profiles.items() if pid != "default"}
                if deletable_profiles:
                    profile_to_delete = st.selectbox("Delete Profile:", 
                                                   options=[""] + list(deletable_profiles.keys()),
                                                   format_func=lambda x: deletable_profiles.get(x, "Select..."))
                    if st.button("🗑️ Delete Profile", type="secondary") and profile_to_delete:
                        if delete_profile(profile_to_delete):
                            st.session_state.profiles = load_profiles()
                            if st.session_state.current_profile == profile_to_delete:
                                switch_profile("default")
                            st.success(f"Profile deleted!")
                            st.rerun()
                else:
                    st.info("No profiles to delete (Default profile cannot be deleted)")
            
            # Task Management
            st.subheader("📋 Task Management")
            col_clear, col_export = st.columns(2)
            
            with col_clear:
                if st.button("🗑️ Clear Current Profile Tasks", type="secondary"):
                    if st.session_state.todos:
                        st.session_state.todos = []
                        save_tasks(st.session_state.current_profile)
                        st.success("All tasks cleared from current profile!")
                        st.rerun()
                    else:
                        st.info("No tasks to clear")
            
            with col_export:
                if st.session_state.todos:
                    tasks_json = json.dumps(st.session_state.todos, indent=2)
                    profile_name = st.session_state.profiles[st.session_state.current_profile]['name']
                    st.download_button(
                        "📁 Export Tasks",
                        tasks_json,
                        f"priority_tasks_{st.session_state.current_profile}.json",
                        "application/json",
                        help=f"Download tasks from {profile_name} profile"
                    )
        
        # Add new task form
        with st.form("add_task"):
            st.subheader("Add New Task")
            task = st.text_input("Task Description", placeholder="Enter your task...")
            
            col_imp, col_urg = st.columns(2)
            with col_imp:
                importance = st.slider("Importance", 0.0, 5.0, 2.5, step=0.1, format="%.1f")
            with col_urg:
                urgency = st.slider("Urgency", 0.0, 5.0, 2.5, step=0.1, format="%.1f")
            
            submitted = st.form_submit_button("Add Task", use_container_width=True)
            
            if submitted and task:
                add_todo(task, importance, urgency)
                st.success("Task added successfully!")
                st.rerun()
        
        # Display existing tasks
        st.subheader("Current Tasks")
        
        if st.session_state.todos:
            # Sort todos: incomplete tasks first, then completed tasks
            sorted_todos = sorted(st.session_state.todos, key=lambda x: x['completed'])
            for todo in sorted_todos:
                with st.container():
                    col_check, col_task, col_remove = st.columns([1, 6, 1])
                    
                    with col_check:
                        if st.button("✓" if todo['completed'] else "○", 
                                   key=f"toggle_{todo['id']}", 
                                   help="Mark as complete/incomplete"):
                            toggle_complete(todo['id'])
                            st.rerun()
                    
                    with col_task:
                        task_style = "text-decoration: line-through; opacity: 0.6;" if todo['completed'] else ""
                        quadrant = get_quadrant_name(todo['importance'], todo['urgency'])
                        st.markdown(f"<div style='{task_style}'><b>{todo['task']}</b><br>"
                                  f"<small>Importance: {todo['importance']:.1f}, Urgency: {todo['urgency']:.1f}<br>"
                                  f"📍 {quadrant}</small></div>", 
                                  unsafe_allow_html=True)
                    
                    with col_remove:
                        if st.button("🗑️", key=f"remove_{todo['id']}", help="Remove task"):
                            remove_todo(todo['id'])
                            st.rerun()
                
                st.divider()
            
            # Summary stats
            total_tasks = len(st.session_state.todos)
            completed_tasks = len([todo for todo in st.session_state.todos if todo['completed']])
            st.metric("Progress", f"{completed_tasks}/{total_tasks}", f"{completed_tasks/total_tasks*100:.1f}%" if total_tasks > 0 else "0%")
            
        else:
            st.info("No tasks yet. Add your first task above!")
    
    with col2:
        st.header("📊 Priority Matrix")
        create_matrix_plot()
        
        # Instructions
        with st.expander("ℹ️ How to use the Priority Matrix"):
            st.markdown("""
            **The Eisenhower Matrix helps you prioritize tasks:**
            
            🔴 **Do First** (High Importance, High Urgency)
            - Crisis situations, emergency deadlines
            
            🟡 **Schedule** (High Importance, Low Urgency)  
            - Important goals, planning, prevention
            
            🔵 **Delegate** (Low Importance, High Urgency)
            - Interruptions, some emails/calls
            
            🟢 **Don't Do** (Low Importance, Low Urgency)
            - Time wasters, excessive social media
            
            **Scale:** 0.0 = Very Low, 5.0 = Very High
            **Precision:** Use decimal values (e.g., 3.2, 4.7) for fine-tuning
            
            **Legend:**
            - 🔵 Blue dots = Active tasks (only active tasks are shown on matrix)
            - ✓ Completed tasks are moved to the bottom of the task list and hidden from matrix
            """)
        
        # Task statistics
        if st.session_state.todos:
            st.subheader("📊 Task Statistics")
            
            # Quadrant counts
            quadrant_counts = {"Do First": 0, "Schedule": 0, "Delegate": 0, "Don't Do": 0}
            completed_by_quadrant = {"Do First": 0, "Schedule": 0, "Delegate": 0, "Don't Do": 0}
            
            for todo in st.session_state.todos:
                quadrant = get_quadrant_name(todo['importance'], todo['urgency'])
                quadrant_counts[quadrant] += 1
                if todo['completed']:
                    completed_by_quadrant[quadrant] += 1
            
            col_stat1, col_stat2 = st.columns(2)
            with col_stat1:
                for quadrant, count in quadrant_counts.items():
                    if count > 0:
                        completed = completed_by_quadrant[quadrant]
                        completion_rate = (completed / count * 100) if count > 0 else 0
                        st.metric(f"{quadrant}", f"{completed}/{count}", f"{completion_rate:.1f}%")
            
            with col_stat2:
                avg_importance = sum(todo['importance'] for todo in st.session_state.todos) / len(st.session_state.todos)
                avg_urgency = sum(todo['urgency'] for todo in st.session_state.todos) / len(st.session_state.todos)
                st.metric("Avg Importance", f"{avg_importance:.1f}")
                st.metric("Avg Urgency", f"{avg_urgency:.1f}")

if __name__ == "__main__":
    main()
