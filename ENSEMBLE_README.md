# Investment Committee Ensemble System

A sophisticated multi-agent system that generates structured investment analysis reports using specialized AI agents.

## 🏗️ Architecture

The system uses three specialized agents that work in parallel:

- **🚀 Bullish Growth Analyst**: Focuses on growth potential and innovation opportunities
- **⚠️ Value & Risk Analyst**: Emphasizes fundamental analysis and downside protection  
- **📊 Quantitative Analyst**: Provides data-driven insights and technical indicators

A **Chief Investment Officer** synthesizes these perspectives into a balanced, actionable recommendation.

## 🚀 Quick Start

### Run the Ensemble Analysis
```bash
python src/ensemble.py
```

### View Generated Reports
```bash
# View the latest report in browser
python view_report.py

# List all available reports
python view_report.py list
```

## 📄 Generated Reports

The system automatically generates structured reports in multiple formats:

### HTML Report
- Professional, styled report with visual elements
- Responsive design for different screen sizes
- Color-coded sections for easy navigation
- Saved to: `outputs/html/ensemble_report_YYYYMMDD_HHMMSS.html`

### Markdown Report  
- Clean, readable format for documentation
- Compatible with GitHub, GitLab, and other platforms
- Saved to: `outputs/markdown/ensemble_report_YYYYMMDD_HHMMSS.md`

### Executive Summary
- Concise terminal output with key findings
- Confidence scores and risk/opportunity lists
- Real-time display during analysis

## 🎯 Features

- **Multi-Agent Analysis**: Combines diverse perspectives for comprehensive insights
- **Structured Output**: Professional reports with consistent formatting
- **Confidence Scoring**: Quantified confidence levels for recommendations
- **Risk Assessment**: Detailed identification of opportunities and risks
- **Template System**: Customizable Jinja2 templates for report generation
- **Multiple Formats**: HTML, Markdown, and terminal output options

## 📊 Report Structure

Each generated report includes:

1. **Executive Summary**: High-level recommendation and confidence score
2. **Individual Analyst Reports**: Detailed analysis from each specialist
3. **Opportunities**: Identified investment opportunities
4. **Risks**: Potential risks and challenges
5. **Methodology**: Explanation of the multi-agent approach
6. **Metadata**: Report generation details and timestamps

## 🛠️ Customization

### Templates
- HTML template: `templates/ensemble_report.html`
- Markdown template: `templates/ensemble_report.md`

### Agent Personas
Modify agent personas in `src/ensemble.py`:
```python
bullish_persona = "Your custom bullish analyst description..."
value_persona = "Your custom value analyst description..."
quant_persona = "Your custom quantitative analyst description..."
```

### Report Generator
Extend `src/report_generator.py` to add new output formats or modify existing ones.

## 📁 File Structure

```
├── src/
│   ├── ensemble.py              # Main ensemble system
│   └── report_generator.py      # Report generation logic
├── templates/
│   ├── ensemble_report.html     # HTML template
│   └── ensemble_report.md       # Markdown template
├── outputs/
│   ├── html/                    # Generated HTML reports
│   └── markdown/                # Generated Markdown reports
├── view_report.py               # Report viewing utility
└── ENSEMBLE_README.md           # This file
```

## 🔧 Dependencies

- `langchain`: LLM integration and agent framework
- `langgraph`: Multi-agent workflow orchestration
- `jinja2`: Template engine for report generation
- `rich`: Enhanced terminal output and formatting
- `pydantic`: Data validation and structured output

## 📈 Example Output

The system generates comprehensive investment analysis reports with:

- **Confidence Scores**: Quantified confidence levels (e.g., 78.0%)
- **Structured Recommendations**: Clear, actionable investment advice
- **Risk/Opportunity Analysis**: Detailed lists of identified factors
- **Multi-Perspective Synthesis**: Balanced view from different analytical approaches

## 🎨 Report Features

- **Professional Styling**: Clean, business-appropriate formatting
- **Visual Hierarchy**: Clear section organization and typography
- **Responsive Design**: Works on desktop and mobile devices
- **Color Coding**: Different colors for opportunities (green) and risks (red)
- **Interactive Elements**: Hover effects and visual feedback

## 🔍 Quality Assurance

- **Structured Validation**: Pydantic models ensure data consistency
- **Error Handling**: Graceful handling of missing or invalid data
- **Template Safety**: Jinja2 auto-escaping prevents XSS vulnerabilities
- **File Management**: Organized output directory structure

---

*This system provides sophisticated investment analysis through multi-agent collaboration, generating professional reports suitable for investment committees and decision-makers.*
