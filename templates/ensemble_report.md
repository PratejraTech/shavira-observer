# Investment Committee Report
**Multi-Agent Analysis & Recommendation**

---

## 📊 Executive Summary

**Generated:** {{ report_date }}  
**Query:** {{ query }}  
**Confidence Score:** {{ confidence_score }}%

### 🎯 Final Recommendation
{{ final_recommendation }}

### 📋 Synthesis Summary
{{ synthesis_summary }}

---

## 📈 Individual Analyst Reports

### 🚀 Bullish Growth Analysis
{% if bullish_analysis %}
{{ bullish_analysis }}
{% else %}
*No bullish analysis available*
{% endif %}

### ⚠️ Value & Risk Analysis
{% if value_analysis %}
{{ value_analysis }}
{% else %}
*No value analysis available*
{% endif %}

### 📊 Quantitative Analysis
{% if quant_analysis %}
{{ quant_analysis }}
{% else %}
*No quantitative analysis available*
{% endif %}

---

## 💡 Identified Opportunities
{% if identified_opportunities %}
{% for opportunity in identified_opportunities %}
- {{ opportunity }}
{% endfor %}
{% else %}
*No specific opportunities identified*
{% endif %}

## ⚠️ Identified Risks
{% if identified_risks %}
{% for risk in identified_risks %}
- {{ risk }}
{% endfor %}
{% else %}
*No specific risks identified*
{% endif %}

---

## 📋 Methodology

This report was generated using a multi-agent ensemble approach, combining insights from:

- **Bullish Growth Analyst:** Focuses on growth potential and innovation opportunities
- **Value & Risk Analyst:** Emphasizes fundamental analysis and downside protection  
- **Quantitative Analyst:** Provides data-driven insights and technical indicators

The Chief Investment Officer synthesizes these diverse perspectives into a balanced, actionable recommendation.

---

## 📄 Report Metadata

- **Report Type:** Multi-Agent Investment Analysis
- **Generation Method:** Ensemble of Specialized AI Agents
- **Confidence Level:** {{ confidence_score }}%
- **Analysis Date:** {{ report_date }}

---

*This report is for informational purposes only and should not be considered as investment advice.*
