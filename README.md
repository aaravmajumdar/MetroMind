# MetroMind - AI-Powered Civic Access & Community Communication Platform

## Project Overview

MetroMind is an AI-powered civic intelligence platform designed to improve communication between residents and city services in Montgomery, Alabama. By combining open government datasets with AI-powered insights, MetroMind transforms raw civic data into accessible, understandable, and actionable information for citizens.

## Key Features

### 1. AI Civic Service Finder
- Natural language queries using Groq AI
- Ask questions like "How do I report a pothole?"
- Get instant answers about city services

### 2. Neighborhood Pulse Dashboard
- Real-time statistics from city datasets
- Total 311 Complaints: 207,127
- Total Businesses: 102,372
- Construction Permits: 43,242
- Code Violations: 78,716

### 3. Civic Insight Engine
- Automated trend analysis
- Identifies high complaint areas
- Tracks business growth and construction development
- Generates meaningful insights from raw data

### Analytics 4. Interactive
- Top complaint types by category
- Complaints by district
- Department-wise breakdown
- Business license statistics
- Construction permit analysis

## Technology Stack

- **Backend**: Python, Flask
- **Data Processing**: Pandas, NumPy
- **AI Integration**: Groq AI (LLama 3.3)
- **Frontend**: HTML, CSS, Bootstrap 5, JavaScript
- **Data Sources**: Montgomery Open Data Portal

## Datasets Used

1. **311 Service Requests** - 207,127 records
2. **Business Licenses** - 102,372 records
3. **Construction Permits** - 43,242 records
4. **Code Violations** - 78,716 records

## Prerequisites

- Python 3.8 or higher
- Groq API Key (see below)

## Installation

1. Clone or download the project
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Configuration

### Groq AI API Key Setup

To use the AI Assistant feature, you need to obtain a Groq API key:

1. Visit [Groq Cloud](https://console.groq.com/)
2. Sign up for a free account
3. Generate a new API key
4. Set the API key as an environment variable:

```bash
# Windows (Command Prompt)
set GROQ_API_KEY=your_api_key_here

# Windows (PowerShell)
$env:GROQ_API_KEY="your_api_key_here"

# Linux/Mac
export GROQ_API_KEY=your_api_key_here
```

**Note**: The application requires a valid Groq API key to function. For unlimited access, please use your own Groq API key.

## Running the Application

```bash
python app.py
```

The server will start at `http://localhost:5000`

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main dashboard |
| `/api/health` | GET | Health check |
| `/api/pulse` | GET | Neighborhood pulse data |
| `/api/311/stats` | GET | 311 request statistics |
| `/api/311/requests` | GET | 311 service requests |
| `/api/business/stats` | GET | Business license statistics |
| `/api/permits/stats` | GET | Construction permit statistics |
| `/api/insights` | GET | Automated civic insights |
| `/api/ai/query` | POST | AI-powered query response |

## Example AI Queries

- "How do I report a pothole?"
- "What complaints are most common in my neighborhood?"
- "What new businesses opened recently?"
- "How do I contact the sanitation department?"

## Project Structure

```
MetroMind/
├── app.py                    # Flask backend with all API endpoints
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── templates/
│   └── index.html           # Frontend dashboard
├── Business_License.csv     # Business license dataset
├── SDE.Code_Violations.csv  # Code violations dataset
├── SDE.Constructions_Permit.csv  # Construction permits dataset
└── SDE.Received_311_Service_Request.csv  # 311 requests dataset
```

## Commercial Potential

MetroMind can evolve into a scalable Civic Intelligence Platform for municipalities worldwide:
- Improve citizen engagement
- Monitor public sentiment
- Analyze urban development trends
- Enhance data-driven governance

## License

This project is provided for demonstration purposes.

## Credits

- Data Source: City of Montgomery Open Data Portal
- AI: Groq AI (LLama 3.3)
- UI Framework: Bootstrap 5
