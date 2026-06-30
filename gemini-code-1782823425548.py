import streamlit as st
import pandas as pd
import datetime

# 1. Match the sleek, dark aesthetic of alexvaughan.uk
st.set_page_config(
    page_title="M&A Timetable Engine",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS injector to capture the minimalist typography and color palette
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&display=swap');
    
    html, body, [data-testid="stAppViewContainer"] {
        background-color: #111111;
        color: #f5f5f5;
        font-family: 'Inter', sans-serif;
    }
    
    h1, h2, h3 {
        font-weight: 300 !important;
        letter-spacing: -0.05em;
        color: #ffffff !important;
    }
    
    /* Sleek minimalist data table */
    .stDataFrame div table {
        background-color: #1a1a1a !important;
        border: 1px solid #2d2d2d !important;
    }
    
    /* Clean custom input fields matching an editorial layout */
    div[data-testid="stMarkdownContainer"] p {
        font-weight: 300;
        color: #b3b3b3;
    }
    
    .stButton>button {
        background-color: #ffffff;
        color: #000000;
        border-radius: 0px;
        border: none;
        font-weight: 600;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background-color: #cccccc;
        color: #000000;
    }
    </style>
""", unsafe_allow_html=True)

# 2. Iterative Calculation Loop (Resolving the Circular Reference)
def resolve_circular_schedule(df_tasks, max_iterations=20):
    """
    Simulates Excel's 'Iterative Calculation' for tasks that reference 
    each other's start/end timelines circularly by design.
    """
    # Initialize calculated columns if not present
    if 'Calculated_Start' not in df_tasks.columns:
        df_tasks['Calculated_Start'] = pd.to_datetime(df_tasks['Start/end date'])
        df_tasks['Calculated_End'] = df_tasks['Calculated_Start'] + pd.to_timedelta(df_tasks['Dur'].fillna(0), unit='D')

    for iteration in range(max_iterations):
        has_changed = False
        
        for idx, row in df_tasks.iterrows():
            ref_id = row['Reference item']
            
            # If this item scales or offsets off another item dynamically
            if pd.notna(ref_id) and ref_id in df_tasks['ID'].values:
                ref_row = df_tasks[df_tasks['ID'] == ref_id].iloc[0]
                
                # Determine if we anchor to the start (1) or end (0) of the target reference
                anchor_date = ref_row['Calculated_Start'] if row['Start/end of reference'] == 1 else ref_row['Calculated_End']
                
                # Apply offset days
                offset = pd.to_timedelta(int(row['Offset from reference']), unit='D') if pd.notna(row['Offset from reference']) else pd.Timedelta(0)
                new_start = anchor_date + offset
                new_end = new_start + pd.to_timedelta(int(row['Dur']), unit='D') if pd.notna(row['Dur']) else new_start
                
                # Check for convergence
                if new_start != row['Calculated_Start'] or new_end != row['Calculated_End']:
                    df_tasks.at[idx, 'Calculated_Start'] = new_start
                    df_tasks.at[idx, 'Calculated_End'] = new_end
                    has_changed = True
                    
        # If no dates shifted during this run, the loop has successfully stabilized
        if not has_changed:
            break
            
    return df_tasks

# 3. Web Interface Layout
st.title("M&A Timetable Interface")
st.caption("Engineered to parse complex transaction dependencies and iterative timelines.")
st.write("---")

try:
    # Verbatim lookup of your spreadsheet asset
    excel_file = "Short MandA timetable.xlsx"
    
    # Pre-processing the sheet structure
    raw_df = pd.read_excel(excel_file, sheet_name='timetable', skiprows=3)
    
    # Isolate core schedule columns (ignoring the calendar grid mapping on the right side)
    # Mapping exact columns parsed from Short MandA timetable.xlsx
    df_clean = raw_df.iloc[:, [0, 1, 2, 4, 5, 6, 7, 8, 10, 11, 12]].copy()
    df_clean.columns = [
        'ID', 'Category', 'Task Name', 'Constraint Type', 'Reference item', 
        'Start/end of reference', 'Start/end date', 'Offset from reference', 
        'Start', 'End', 'Dur'
    ]
    
    # Drop completely blank rows separating phases
    df_tasks = df_clean.dropna(subset=['Task Name']).copy()
    
    st.subheader("Live Timeline Optimization")
    st.write("Below is the calculated timeline showing resolved iterative formulas.")
    
    # Execute the solver loop
    resolved_df = resolve_circular_schedule(df_tasks)
    
    # Format dates beautifully for web viewing
    display_df = resolved_df[['Category', 'Task Name', 'Calculated_Start', 'Calculated_End', 'Dur']].copy()
    display_df['Calculated_Start'] = display_df['Calculated_Start'].dt.strftime('%d %b %Y')
    display_df['Calculated_End'] = display_df['Calculated_End'].dt.strftime('%d %b %Y')
    display_df.columns = ['Category', 'Phase / Task Description', 'Optimized Start', 'Optimized End', 'Duration (Days)']
    
    # Render interactive data matrix
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    
    # Editorial-style footer elements reminiscent of minimalist architecture portfolios
    st.write("---")
    st.caption("© 2026 Engine output mapped gracefully to alexvaughan.uk design schemas.")

except FileNotFoundError:
    st.error(f"Could not find the file verbatim as '{excel_file}'. Please make sure it sits in the same directory as this script.")
except Exception as e:
    st.error(f"Error compiling spreadsheet matrices: {e}")