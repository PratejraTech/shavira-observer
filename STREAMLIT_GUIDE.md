# Streamlit Dashboard Guide

## 🚀 Quick Start

### **Installation**

Make sure you have the required dependencies:

```bash
pip install streamlit pandas plotly
```

### **Running the Dashboard**

```bash
streamlit run ensemble_streamlit.py
```

The dashboard will open in your browser at `http://localhost:8501`

## 📄 Pages Overview

### **1. Overview Page**
- System status and key metrics
- Agent activity status
- Data availability indicators
- Quick access to all components

### **2. Investment Analysis Page**
- Final investment recommendation from CIO
- Individual agent perspectives (Bullish, Value, Quant)
- Identified opportunities and risks
- Confidence scores and metrics

### **3. OSINT Intelligence Page**
- Intelligence summary and key metrics
- Knowledge graph visualization
- Networking opportunities with detailed information
- Key insights from OSINT analysis

### **4. Network Analysis Page**
- Network metrics (people, companies, density)
- Searchable people profiles
- Company profiles with strategic importance
- Networking opportunities and insights

### **5. Agent Interactions Page**
- Real-time agent activity timeline
- Performance metrics
- LangSmith integration status
- Tracing and monitoring information

### **6. Settings Page**
- Environment variable configuration
- Output directory status
- Data refresh functionality
- System configuration details

## 🔧 Features

### **Real-Time Data Loading**
- Automatically loads the latest analysis results
- Supports ensemble, OSINT, and network data
- Refresh functionality for updated results

### **Interactive Visualizations**
- Agent activity timelines
- Network metrics and statistics
- Performance dashboards
- Data tables with filtering

### **Multi-Agent Integration**
- Bullish Growth Analyst insights
- Cautious Value Analyst perspectives
- Quantitative Analyst data
- CIO synthesis and recommendations

### **OSINT Intelligence**
- Knowledge graph visualization
- Networking opportunities
- People and company profiling
- Strategic insights

### **Network Analysis**
- People profiles with relevance scores
- Company strategic importance
- Networking priority identification
- Search and filter capabilities

## 📊 Data Sources

The dashboard loads data from:
- `outputs/html/ensemble_report_*.json` - Ensemble analysis results
- `outputs/osint/osint_intelligence_report_*.json` - OSINT intelligence
- `outputs/networks/network_analysis_*.json` - Network analysis

## 🎨 Customization

### **Styling**
Custom CSS classes for:
- `.main-header` - Page titles
- `.metric-card` - Metric displays
- `.agent-name` - Agent names
- `.section-header` - Section headers
- `.info-box` - Information boxes
- `.success-box` - Success messages
- `.warning-box` - Warning messages

### **Adding New Pages**
To add a new page:

1. Create a new function `page_new_feature()`
2. Add it to the `pages` dictionary in `main()`
3. Update the sidebar navigation

### **Extending Functionality**
The dashboard is modular and easy to extend:
- Add new data sources
- Create custom visualizations
- Integrate additional agent outputs
- Add real-time updates

## 🔗 Integration Points

### **LangSmith**
- Trace monitoring and debugging
- Performance metrics
- Error tracking
- Activity visualization

### **Output Directories**
- Ensemble reports: `outputs/html/`
- OSINT reports: `outputs/osint/`
- Network analysis: `outputs/networks/`
- Research reports: `outputs/research/`

## 📈 Usage Tips

1. **Start with Overview**: Get a high-level view of system status
2. **Check Investment Analysis**: Review multi-agent recommendations
3. **Explore OSINT Intelligence**: Discover networking opportunities
4. **Analyze Networks**: Deep dive into people and company profiles
5. **Monitor Interactions**: Track agent activity and performance
6. **Configure Settings**: Manage environment and refresh data

## 🎯 Best Practices

- Refresh data regularly for latest results
- Use search filters to find specific information
- Expand sections for detailed views
- Monitor LangSmith traces for debugging
- Check settings for configuration issues

## 🚨 Troubleshooting

### **No Data Available**
- Ensure ensemble analysis has been run
- Check output directories exist
- Verify files are properly formatted JSON

### **Missing Visualizations**
- Install required dependencies
- Check for plotly compatibility
- Verify data structure matches expected format

### **LangSmith Not Working**
- Set `LANGCHAIN_API_KEY` environment variable
- Check API key validity
- Verify network connectivity

## 🎉 Enjoy Your Dashboard!

The Streamlit dashboard provides a comprehensive interface for exploring your ensemble agent network, OSINT intelligence, and network analysis results.
