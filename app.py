import streamlit as st
import pandas as pd
from redminelib import Redmine
import time

st.set_page_config(
    page_title="Redmine CSV Importer",
    page_icon="🐛",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CSS Styling for Premium Feel ---
st.markdown("""
<style>
    /* Main container background */
    .stApp {
        background-color: #f4f6f9;
    }
    
    /* Elegant headers */
    h1, h2, h3 {
        color: #2c3e50;
        font-family: 'Inter', sans-serif;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #2b3a4a;
        color: white;
    }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3, [data-testid="stSidebar"] p, [data-testid="stSidebar"] label {
        color: #ecf0f1 !important;
    }
    hr {
        margin-top: 1rem;
        margin-bottom: 2rem;
        border: 0;
        border-top: 1px solid rgba(0,0,0,.1);
    }
</style>
""", unsafe_allow_html=True)

# --- Sidebar Configuration ---
with st.sidebar:
    st.title("⚙️ Configuration")
    st.markdown("Enter your Redmine credentials to connect.")
    redmine_url = st.text_input("Redmine Server URL", placeholder="https://redmine.example.com", help="The root URL of your Redmine installation.")
    api_key = st.text_input("API Access Key", type="password", help="Your personal API access key. Find this in your Redmine 'My Account' page.")
    
    st.divider()
    
    st.markdown("### Expected CSV Format")
    st.markdown("""
    The CSV file should contain these columns:
    - `project_id` (Required)
    - `tracker_id` (Required)
    - `subject` (Required)
    - `description` (Optional)
    - `status_id` (Optional)
    - `priority_id` (Optional)
    - `assigned_to_id` (Optional)
    """)
    
    st.caption("Developed with ❤️ using Streamlit")

# --- Main App ---
st.title("🚀 Redmine Issue Importer")
st.markdown("Upload a CSV file to automatically create issues in your Redmine instance.")

def verify_connection(url, key):
    try:
        redmine = Redmine(url, key=key)
        # Attempt to get the current user to verify credentials
        user = redmine.user.get('current')
        return redmine, user.firstname + " " + user.lastname
    except Exception as e:
        return None, str(e)

def create_issue(redmine_client, row_data):
    try:
        # Filter out nan values and prepare kwargs
        kwargs = {k: v for k, v in row_data.items() if pd.notna(v) and v != ""}
        
        # Ensure required integer fields are actually ints, not floats from pandas
        int_fields = ['project_id', 'tracker_id', 'status_id', 'priority_id', 'assigned_to_id', 'category_id']
        for field in int_fields:
            if field in kwargs:
                try:
                    kwargs[field] = int(float(kwargs[field]))
                except ValueError:
                    pass # Leave as is if not convertable, let Redmine API handle or throw error

        issue = redmine_client.issue.create(**kwargs)
        return True, f"Created issue #{issue.id}: {issue.subject}"
    except Exception as e:
        return False, f"Failed to create issue: {str(e)}"

# Input Validation
if not redmine_url or not api_key:
    st.info("👋 Welcome! Please configure your Redmine URL and API Key in the sidebar to get started.")
else:
    with st.spinner("Connecting to Redmine..."):
        rm_client, result = verify_connection(redmine_url, api_key)
        
    if rm_client:
        st.success(f"✅ Successfully connected to Redmine as **{result}**")
        
        uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
        
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                st.markdown("### 📋 Data Preview")
                st.dataframe(df.head(10), use_container_width=True)
                
                # Check required columns
                required_cols = ['project_id', 'tracker_id', 'subject']
                missing_cols = [col for col in required_cols if col not in df.columns]
                
                if missing_cols:
                    st.error(f"❌ Missing required columns in CSV: {', '.join(missing_cols)}")
                else:
                    st.info(f"Loaded {len(df)} rows ready for import.")
                    
                    if st.button("🚀 Start Import", type="primary"):
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        success_count = 0
                        error_count = 0
                        log_container = st.container()
                        
                        # We use dictionary translation to prepare for API
                        records = df.to_dict('records')
                        total = len(records)
                        
                        import_logs = []
                        
                        for i, record in enumerate(records):
                            # Update status
                            status_text.text(f"Importing row {i+1} of {total}...")
                            
                            success, msg = create_issue(rm_client, record)
                            
                            if success:
                                success_count += 1
                                import_logs.append({"Row": i+1, "Status": "✅ Success", "Message": msg})
                            else:
                                error_count += 1
                                import_logs.append({"Row": i+1, "Status": "❌ Error", "Message": msg})
                            
                            # Small delay to prevent hitting API rate limits too hard
                            time.sleep(0.1)
                            progress_bar.progress((i + 1) / total)
                        
                        status_text.text("Import completed!")
                        
                        # Summary metrics
                        col1, col2, col3 = st.columns(3)
                        col1.metric("Total Processed", total)
                        col2.metric("Successful", success_count, delta_color="normal" if error_count == 0 else "off")
                        col3.metric("Failed", error_count, delta_color="inverse" if error_count > 0 else "off")
                        
                        st.markdown("### 📝 Import Log")
                        log_df = pd.DataFrame(import_logs)
                        st.dataframe(
                            log_df.style.applymap(
                                lambda x: 'color: green;' if 'Success' in x else ('color: red;' if 'Error' in x else ''),
                                subset=['Status']
                            ),
                            use_container_width=True
                        )
                        
                        if error_count == 0:
                            st.balloons()
                            
            except Exception as e:
                st.error(f"Failed to read CSV file: {str(e)}")
    else:
        st.error(f"❌ Connection failed: {result}")
        st.info("Please verify your URL and API Key.")
