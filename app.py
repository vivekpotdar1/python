from flask import Flask, render_template, abort
import pandas as pd
import os

app = Flask(__name__)

# Configuration
DATA_FILE = r'd:\sailpoint\New Project_Audit\sailpoint_python_input_data_sheets\user_info.xlsx'
AUDIT_FILE = r'd:\sailpoint\New Project_Audit\sailpoint_python_input_data_sheets\audit_action_user.xlsx'
REQ_DETAILS_FILE = r'd:\sailpoint\New Project_Audit\sailpoint_python_input_data_sheets\iiq_req_details.xlsx'

def load_data():
    """Loads user data from the Excel file."""
    try:
        df = pd.read_excel(DATA_FILE)
        # Ensure list_of_accounts is treated as a string to avoid issues later
        df['list_of_accounts'] = df['list_of_accounts'].fillna('').astype(str)
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return None

def load_audit_data():
    """Loads audit action data from the Excel file."""
    try:
        df = pd.read_excel(AUDIT_FILE)
        return df
    except Exception as e:
        print(f"Error loading audit data: {e}")
        return None

def load_req_details_data():
    """Loads request details data from the Excel file."""
    try:
        df = pd.read_excel(REQ_DETAILS_FILE)
        return df
    except Exception as e:
        print(f"Error loading request details data: {e}")
        return None

@app.route('/')
def index():
    df = load_data()
    if df is None:
        return "Error loading data", 500
    
    users = df.to_dict(orient='records')
    return render_template('index.html', users=users)

@app.route('/user/<display_name>')
def user_detail(display_name):
    df = load_data()
    if df is None:
        return "Error loading data", 500
    
    user = df[df['displayName'] == display_name].to_dict(orient='records')
    
    if not user:
        abort(404)
        
    return render_template('user_detail.html', user=user[0])

@app.route('/user/<display_name>/actions')
def user_actions(display_name):
    # Load user data to get the ID
    user_df = load_data()
    if user_df is None:
        return "Error loading user data", 500
        
    # Find the user
    user_row = user_df[user_df['displayName'] == display_name]
    if user_row.empty:
        return "User not found", 404
        
    # Get the ID (assuming 'name' column holds the ID)
    user_id = user_row.iloc[0]['name']
    
    # Load audit data
    audit_df = load_audit_data()
    if audit_df is None:
        return "Error loading audit data", 500
    
    # Filter for the specific user (name matches user_id)
    # Ensure both are strings for comparison to avoid type mismatches
    audit_df['name'] = audit_df['name'].astype(str)
    user_id_str = str(user_id)
    
    actions = audit_df[audit_df['name'] == user_id_str].to_dict(orient='records')
    
    return render_template('user_actions.html', actions=actions, display_name=display_name)

@app.route('/request_details/<instance_id>')
def request_details(instance_id):
    from flask import request
    display_name = request.args.get('display_name')
    
    df = load_req_details_data()
    if df is None:
        return "Error loading request details data", 500
        
    # Ensure string comparison
    df['iiq_req_id'] = df['iiq_req_id'].astype(str)
    instance_id_str = str(instance_id)
    
    details = df[df['iiq_req_id'] == instance_id_str].to_dict(orient='records')
    
    return render_template('request_details.html', details=details, display_name=display_name)

@app.route('/stats')
def stats():
    df = load_data()
    if df is None:
        return "Error loading data", 500
    
    # Process account statistics
    all_accounts = []
    for accounts_str in df['list_of_accounts']:
        if accounts_str:
            # Assuming accounts are comma-separated, adjust if different
            # Based on previous inspection, it might be just a string or list-like string
            # Let's split by comma for now, but we might need to refine this based on actual data format
            parts = [a.strip() for a in accounts_str.split(',')]
            all_accounts.extend(parts)
            
    account_counts = pd.Series(all_accounts).value_counts()
    total_users = len(df)
    
    # Calculate percentages
    account_stats = []
    for account, count in account_counts.items():
        if account: # Ignore empty strings if any
            percentage = (count / total_users) * 100
            account_stats.append({
                'name': account,
                'count': count,
                'percentage': round(percentage, 2)
            })
            
    return render_template('stats.html', stats=account_stats)

if __name__ == '__main__':
    app.run(debug=True)
