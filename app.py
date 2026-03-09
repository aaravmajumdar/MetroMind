"""
MetroMind - AI-Powered Civic Access & Community Communication Platform
Main Application - Flask Backend
"""

import os
import pandas as pd
import numpy as np
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from groq import Groq
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Initialize Flask
app = Flask(__name__)
CORS(app)

# Add custom Jinja2 filter for number formatting
@app.template_filter('format_number')
def format_number(value):
    """Format numbers with commas"""
    if value is None:
        return '0'
    try:
        return f"{int(value):,}"
    except:
        return str(value)

# Configuration - Use environment variable for API key
GROQ_API_KEY = os.environ.get('GROQ_API_KEY')

# Validate API key is set
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY environment variable is not set. Please set it before running the application.")

DATA_DIR = os.path.dirname(os.path.abspath(__file__))

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

# ==================== DATA LOADING ====================

def load_data():
    """Load all datasets into memory"""
    print("Loading datasets...")
    
    # Load 311 Service Requests
    df_311 = pd.read_csv(os.path.join(DATA_DIR, 'SDE.Received_311_Service_Request.csv'), 
                         low_memory=False)
    
    # Load Business Licenses
    df_business = pd.read_csv(os.path.join(DATA_DIR, 'Business_License.csv'),
                               low_memory=False)
    
    # Load Construction Permits
    df_permits = pd.read_csv(os.path.join(DATA_DIR, 'SDE.Constructions_Permit.csv'),
                              low_memory=False)
    
    # Load Code Violations
    df_violations = pd.read_csv(os.path.join(DATA_DIR, 'SDE.Code_Violations.csv'),
                                 low_memory=False)
    
    return df_311, df_business, df_permits, df_violations

# Load data at startup
df_311, df_business, df_permits, df_violations = load_data()
print("All datasets loaded successfully!")

# ==================== DATA PROCESSING ====================

def get_districts():
    """Get list of all districts"""
    if 'District' in df_311.columns:
        districts = df_311['District'].dropna().unique().tolist()
        return [str(d) for d in districts if str(d) != 'nan']
    return [str(i) for i in range(1, 10)]

def get_request_types():
    """Get all unique request types from 311 data"""
    if 'Request_Type' in df_311.columns:
        return df_311['Request_Type'].dropna().unique().tolist()
    return []

def get_departments():
    """Get all departments from 311 data"""
    if 'Department' in df_311.columns:
        return df_311['Department'].dropna().unique().tolist()
    return []

# ==================== API ENDPOINTS ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'MetroMind API is running',
        'datasets_loaded': {
            '311_requests': len(df_311),
            'business_licenses': len(df_business),
            'construction_permits': len(df_permits),
            'code_violations': len(df_violations)
        }
    })

@app.route('/', methods=['GET'])
def index():
    """Serve the main dashboard"""
    return render_template('index.html')

def get_pulse_data():
    """Get neighborhood pulse data"""
    df_311_filtered = df_311
    
    complaints_by_type = df_311_filtered['Request_Type'].value_counts().head(10).to_dict()
    complaints_by_status = df_311_filtered['Status'].value_counts().to_dict()
    top_districts = df_311['District'].value_counts().head(5).to_dict()
    
    total_businesses = len(df_business)
    active_businesses = len(df_business[df_business['pvscDESC'] == 'BUSINESS TO BE CONDUCTED IN A'])
    
    total_permits = len(df_permits)
    active_permits = len(df_permits[df_permits['PermitStatus'] == 'ISSUED'])
    
    violations_by_type = df_violations['CaseType'].value_counts().head(5).to_dict()
    
    return {
        'complaints': {
            'by_type': complaints_by_type,
            'by_status': complaints_by_status,
            'top_districts': top_districts,
            'total': len(df_311_filtered)
        },
        'business': {
            'total': total_businesses,
            'active': active_businesses
        },
        'construction': {
            'total_permits': total_permits,
            'active_permits': active_permits
        },
        'violations': violations_by_type
    }

def get_insights_data():
    """Generate civic insights"""
    insights = []
    
    top_districts = df_311['District'].value_counts().head(3)
    if len(top_districts) > 0:
        insights.append({
            'type': 'hotspot',
            'title': 'High Complaint Areas',
            'description': f"Districts {', '.join([str(d) for d in top_districts.index])} have the highest volume of 311 complaints.",
            'severity': 'high'
        })
    
    top_complaint = df_311['Request_Type'].value_counts().head(1)
    if len(top_complaint) > 0:
        complaint_name = top_complaint.index[0]
        complaint_count = top_complaint.values[0]
        insights.append({
            'type': 'trend',
            'title': 'Most Common Issue',
            'description': f"'{complaint_name}' is the most frequently reported issue with {complaint_count:,} total complaints.",
            'severity': 'medium'
        })
    
    df_business['pvEFFDATE'] = pd.to_datetime(df_business['pvEFFDATE'], errors='coerce')
    recent_biz = df_business[df_business['pvEFFDATE'] >= '2024-01-01']
    if len(recent_biz) > 0:
        insights.append({
            'type': 'growth',
            'title': 'Business Activity',
            'description': f"{len(recent_biz):,} new or renewed business licenses since 2024.",
            'severity': 'low'
        })
    
    active_permits = len(df_permits[df_permits['PermitStatus'] == 'ISSUED'])
    total_value = df_permits['EstimatedCost'].sum()
    if pd.notna(total_value):
        insights.append({
            'type': 'development',
            'title': 'Construction Development',
            'description': f"{active_permits:,} active construction permits with estimated value of ${total_value/1e6:.1f}M.",
            'severity': 'low'
        })
    
    return {'insights': insights}

def get_311_stats():
    """Get 311 statistics"""
    return {
        'top_request_types': df_311['Request_Type'].value_counts().head(20).to_dict(),
        'by_department': df_311['Department'].value_counts().to_dict(),
        'by_district': df_311['District'].value_counts().to_dict(),
        'by_status': df_311['Status'].value_counts().to_dict()
    }

def get_business_stats():
    """Get business statistics"""
    return {
        'license_status': df_business['pvrtDESC'].value_counts().to_dict(),
        'business_types': df_business['pvscDESC'].value_counts().head(15).to_dict(),
        'total': len(df_business)
    }

def get_permits_stats():
    """Get permit statistics"""
    total_value = df_permits['EstimatedCost'].sum()
    return {
        'permit_types': df_permits['PermitDescription'].value_counts().head(20).to_dict(),
        'permit_status': df_permits['PermitStatus'].value_counts().to_dict(),
        'by_district': df_permits['DistrictCouncil'].value_counts().to_dict(),
        'total_value': float(total_value) if pd.notna(total_value) else 0,
        'total_permits': len(df_permits)
    }

# ==================== NEIGHBORHOOD PULSE ====================

@app.route('/api/pulse', methods=['GET'])
def get_neighborhood_pulse():
    """Get neighborhood pulse - summary of all data"""
    district = request.args.get('district', 'all')
    
    # Filter by district if specified
    if district != 'all' and 'District' in df_311.columns:
        df_311_filtered = df_311[df_311['District'].astype(str) == district]
    else:
        df_311_filtered = df_311
    
    # 311 Complaints by type
    complaints_by_type = df_311_filtered['Request_Type'].value_counts().head(10).to_dict()
    
    # Complaints by status
    complaints_by_status = df_311_filtered['Status'].value_counts().to_dict()
    
    # Top districts by complaints
    top_districts = df_311['District'].value_counts().head(5).to_dict()
    
    # Recent complaints (last 30 days)
    try:
        df_311['Create_Date'] = pd.to_datetime(df_311['Create_Date'], errors='coerce')
        recent_date = datetime.now() - timedelta(days=30)
        recent_complaints = len(df_311[df_311['Create_Date'] >= recent_date])
    except:
        recent_complaints = 0
    
    # Business stats
    total_businesses = len(df_business)
    active_businesses = len(df_business[df_business['pvscDESC'] == 'BUSINESS TO BE CONDUCTED IN A'])
    
    # Construction stats
    total_permits = len(df_permits)
    active_permits = len(df_permits[df_permits['PermitStatus'] == 'ISSUED'])
    
    # Code violations
    violations_by_type = df_violations['CaseType'].value_counts().head(5).to_dict()
    
    return jsonify({
        'complaints': {
            'by_type': complaints_by_type,
            'by_status': complaints_by_status,
            'top_districts': top_districts,
            'recent_30_days': recent_complaints,
            'total': len(df_311_filtered)
        },
        'business': {
            'total': total_businesses,
            'active': active_businesses
        },
        'construction': {
            'total_permits': total_permits,
            'active_permits': active_permits
        },
        'violations': violations_by_type
    })

# ==================== 311 SERVICE REQUESTS ====================

@app.route('/api/311/requests', methods=['GET'])
def get_311_requests():
    """Get 311 service requests with filters"""
    request_type = request.args.get('type', None)
    district = request.args.get('district', None)
    status = request.args.get('status', None)
    limit = int(request.args.get('limit', 100))
    
    df_filtered = df_311.copy()
    
    if request_type:
        df_filtered = df_filtered[df_filtered['Request_Type'].str.contains(request_type, case=False, na=False)]
    
    if district:
        df_filtered = df_filtered[df_filtered['District'].astype(str) == district]
    
    if status:
        df_filtered = df_filtered[df_filtered['Status'].str.contains(status, case=False, na=False)]
    
    # Convert to records
    records = df_filtered.head(limit)[['Request_ID', 'Create_Date', 'Request_Type', 'Address', 'District', 'Status']].to_dict('records')
    
    return jsonify({
        'total': len(df_filtered),
        'requests': records
    })

@app.route('/api/311/stats', methods=['GET'])
def get_311_stats():
    """Get statistics about 311 requests"""
    # Most common request types
    top_requests = df_311['Request_Type'].value_counts().head(20).to_dict()
    
    # Requests by department
    by_department = df_311['Department'].value_counts().to_dict()
    
    # Requests by district
    by_district = df_311['District'].value_counts().to_dict()
    
    # Requests by status
    by_status = df_311['Status'].value_counts().to_dict()
    
    # Year trends
    if 'Year' in df_311.columns:
        by_year = df_311['Year'].value_counts().sort_index().to_dict()
    else:
        by_year = {}
    
    return jsonify({
        'top_request_types': top_requests,
        'by_department': by_department,
        'by_district': by_district,
        'by_status': by_status,
        'by_year': by_year
    })

# ==================== BUSINESS LICENSES ====================

@app.route('/api/business', methods=['GET'])
def get_business_data():
    """Get business license data"""
    limit = int(request.args.get('limit', 100))
    
    # Get recent businesses
    df_business['pvEFFDATE'] = pd.to_datetime(df_business['pvEFFDATE'], errors='coerce')
    recent = df_business.sort_values('pvEFFDATE', ascending=False).head(limit)
    
    businesses = recent[['custCOMPANY_NAME', 'custDBA', 'Full_Address', 'pvscDESC', 'pvEFFDATE', 'pvEXPIRE']].to_dict('records')
    
    # Business types
    business_types = df_business['pvscDESC'].value_counts().head(20).to_dict()
    
    return jsonify({
        'total': len(df_business),
        'recent_businesses': businesses,
        'business_types': business_types
    })

@app.route('/api/business/stats', methods=['GET'])
def get_business_stats():
    """Get business statistics"""
    # License status
    license_status = df_business['pvrtDESC'].value_counts().to_dict()
    
    # Business types
    business_types = df_business['pvscDESC'].value_counts().head(15).to_dict()
    
    return jsonify({
        'license_status': license_status,
        'business_types': business_types,
        'total': len(df_business)
    })

# ==================== CONSTRUCTION PERMITS ====================

@app.route('/api/permits', methods=['GET'])
def get_permits():
    """Get construction permits"""
    permit_type = request.args.get('type', None)
    district = request.args.get('district', None)
    limit = int(request.args.get('limit', 100))
    
    df_filtered = df_permits.copy()
    
    if permit_type:
        df_filtered = df_filtered[df_filtered['PermitDescription'].str.contains(permit_type, case=False, na=False)]
    
    if district:
        df_filtered = df_filtered[df_filtered['DistrictCouncil'].astype(str) == district]
    
    # Get records
    records = df_filtered.head(limit)[['PermitNo', 'PermitDescription', 'IssuedDate', 'PermitStatus', 'EstimatedCost', 'Address']].to_dict('records')
    
    return jsonify({
        'total': len(df_filtered),
        'permits': records
    })

@app.route('/api/permits/stats', methods=['GET'])
def get_permits_stats():
    """Get construction permit statistics"""
    # Permit types
    permit_types = df_permits['PermitDescription'].value_counts().head(20).to_dict()
    
    # Permit status
    permit_status = df_permits['PermitStatus'].value_counts().to_dict()
    
    # By district
    by_district = df_permits['DistrictCouncil'].value_counts().to_dict()
    
    # Total value
    total_value = df_permits['EstimatedCost'].sum()
    
    return jsonify({
        'permit_types': permit_types,
        'permit_status': permit_status,
        'by_district': by_district,
        'total_value': float(total_value) if pd.notna(total_value) else 0,
        'total_permits': len(df_permits)
    })

# ==================== CODE VIOLATIONS ====================

@app.route('/api/violations', methods=['GET'])
def get_violations():
    """Get code violations"""
    case_type = request.args.get('type', None)
    district = request.args.get('district', None)
    limit = int(request.args.get('limit', 100))
    
    df_filtered = df_violations.copy()
    
    if case_type:
        df_filtered = df_filtered[df_filtered['CaseType'].str.contains(case_type, case=False, na=False)]
    
    if district:
        df_filtered = df_filtered[df_filtered['CouncilDistrict'].str.contains(district, case=False, na=False)]
    
    records = df_filtered.head(limit)[['OffenceNum', 'CaseDate', 'CaseType', 'CaseStatus', 'Address1']].to_dict('records')
    
    return jsonify({
        'total': len(df_filtered),
        'violations': records
    })

@app.route('/api/violations/stats', methods=['GET'])
def get_violations_stats():
    """Get code violations statistics"""
    case_types = df_violations['CaseType'].value_counts().to_dict()
    case_status = df_violations['CaseStatus'].value_counts().to_dict()
    by_district = df_violations['CouncilDistrict'].value_counts().to_dict()
    
    return jsonify({
        'case_types': case_types,
        'case_status': case_status,
        'by_district': by_district,
        'total': len(df_violations)
    })

# ==================== CIVIC INSIGHTS ====================

@app.route('/api/insights', methods=['GET'])
def get_civic_insights():
    """Generate automated civic insights using data analysis"""
    
    insights = []
    
    # Insight 1: Most problematic areas
    top_districts = df_311['District'].value_counts().head(3)
    if len(top_districts) > 0:
        insights.append({
            'type': 'hotspot',
            'title': 'High Complaint Areas',
            'description': f"Districts {', '.join([str(d) for d in top_districts.index])} have the highest volume of 311 complaints.",
            'severity': 'high'
        })
    
    # Insight 2: Most common complaint
    top_complaint = df_311['Request_Type'].value_counts().head(1)
    if len(top_complaint) > 0:
        complaint_name = top_complaint.index[0]
        complaint_count = top_complaint.values[0]
        insights.append({
            'type': 'trend',
            'title': 'Most Common Issue',
            'description': f"'{complaint_name}' is the most frequently reported issue with {complaint_count:,} total complaints.",
            'severity': 'medium'
        })
    
    # Insight 3: Business growth
    df_business['pvEFFDATE'] = pd.to_datetime(df_business['pvEFFDATE'], errors='coerce')
    recent_biz = df_business[df_business['pvEFFDATE'] >= '2024-01-01']
    if len(recent_biz) > 0:
        insights.append({
            'type': 'growth',
            'title': 'Business Activity',
            'description': f"{len(recent_biz):,} new or renewed business licenses since 2024.",
            'severity': 'low'
        })
    
    # Insight 4: Construction activity
    active_permits = len(df_permits[df_permits['PermitStatus'] == 'ISSUED'])
    total_value = df_permits['EstimatedCost'].sum()
    if pd.notna(total_value):
        insights.append({
            'type': 'development',
            'title': 'Construction Development',
            'description': f"{active_permits:,} active construction permits with estimated value of ${total_value/1e6:.1f}M.",
            'severity': 'low'
        })
    
    # Insight 5: Code violations trend
    violations_by_year = df_violations['Year'].value_counts().sort_index()
    if len(violations_by_year) > 1:
        last_year = violations_by_year.index[-1]
        prev_year = violations_by_year.index[-2]
        change = ((violations_by_year[last_year] - violations_by_year[prev_year]) / violations_by_year[prev_year]) * 100
        trend = "increased" if change > 0 else "decreased"
        insights.append({
            'type': 'trend',
            'title': 'Code Violation Trend',
            'description': f"Code violations {trend} by {abs(change):.1f}% from {prev_year} to {last_year}.",
            'severity': 'medium' if abs(change) > 10 else 'low'
        })
    
    return jsonify({
        'insights': insights,
        'generated_at': datetime.now().isoformat()
    })

# ==================== AI CIVIC SERVICE FINDER ====================

@app.route('/api/ai/query', methods=['POST'])
def ai_civic_query():
    """Process natural language queries about city services"""
    data = request.get_json()
    query = data.get('query', '')
    
    if not query:
        return jsonify({'error': 'Query is required'}), 400
    
    # Get relevant data context
    context_parts = []
    
    # Add 311 stats
    top_requests = df_311['Request_Type'].value_counts().head(10)
    context_parts.append(f"Top 311 Request Types: {top_requests.to_dict()}")
    
    # Add departments
    departments = df_311['Department'].unique().tolist()
    context_parts.append(f"City Departments: {departments}")
    
    # Add districts
    districts = df_311['District'].unique().tolist()
    context_parts.append(f"City Districts: {districts}")
    
    context = "\n".join(context_parts)
    
    # Build prompt for Groq
    prompt = f"""You are MetroMind, an AI assistant for the City of Montgomery, Alabama. 
You help residents understand city services and find information about civic issues.

Available data context:
{context}

User Question: {query}

Instructions:
1. Provide a helpful, clear response based on the available data
2. If the user asks about how to report an issue, explain the 311 system
3. If asking about common complaints, reference the data provided
4. If asking about city services, suggest relevant departments
5. Keep responses concise but informative

Response:"""

    try:
        # Call Groq API
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are MetroMind, a helpful AI assistant for Montgomery civic services."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        ai_response = response.choices[0].message.content
        
        return jsonify({
            'query': query,
            'response': ai_response,
            'sources': {
                '311_requests': len(df_311),
                'business_licenses': len(df_business),
                'construction_permits': len(df_permits)
            }
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'query': query,
            'response': "I apologize, but I encountered an error processing your request. Please try again."
        }), 500

@app.route('/api/ai/summarize', methods=['POST'])
def ai_summarize():
    """Summarize data using AI"""
    data = request.get_json()
    data_type = data.get('type', '311')  # 311, business, permits, violations
    district = data.get('district', None)
    
    try:
        if data_type == '311':
            df_filtered = df_311.copy()
            if district:
                df_filtered = df_filtered[df_filtered['District'].astype(str) == district]
            
            summary = f"Total 311 Requests: {len(df_filtered):,}"
            summary += f"\nTop Issues: {df_filtered['Request_Type'].value_counts().head(5).to_dict()}"
            summary += f"\nBy Status: {df_filtered['Status'].value_counts().to_dict()}"
            
            prompt = f"Summarize this 311 service request data for a Montgomery resident. Make it easy to understand:\n{summary}"
        
        elif data_type == 'business':
            summary = f"Total Business Licenses: {len(df_business):,}"
            summary += f"\nBusiness Types: {df_business['pvscDESC'].value_counts().head(5).to_dict()}"
            prompt = f"Summarize this business license data for a Montgomery resident:\n{summary}"
        
        elif data_type == 'permits':
            summary = f"Total Construction Permits: {len(df_permits):,}"
            summary += f"\nPermit Types: {df_permits['PermitDescription'].value_counts().head(5).to_dict()}"
            total_value = df_permits['EstimatedCost'].sum()
            summary += f"\nTotal Estimated Value: ${total_value/1e6:.1f}M"
            prompt = f"Summarize this construction permit data for a Montgomery resident:\n{summary}"
        
        else:
            summary = f"Total Code Violations: {len(df_violations):,}"
            summary += f"\nViolation Types: {df_violations['CaseType'].value_counts().to_dict()}"
            prompt = f"Summarize this code violation data for a Montgomery resident:\n{summary}"
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are MetroMind, a helpful AI assistant for Montgomery civic services. Provide clear, concise summaries."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            max_tokens=300
        )
        
        return jsonify({
            'summary': response.choices[0].message.content,
            'data_type': data_type,
            'district': district
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== MAIN ====================

if __name__ == '__main__':
    print("=" * 50)
    print("MetroMind - AI-Powered Civic Access Platform")
    print("=" * 50)
    print(f"API Key configured: {'Yes' if GROQ_API_KEY else 'No'}")
    print(f"Starting server on http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
