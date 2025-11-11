# LangSmith Integration Setup

This document explains how to set up LangSmith integration with the ensemble investment analysis system.

## 🔧 Configuration

### Environment Variables

Add the following environment variables to your `.env` file:

```bash
# LangSmith Configuration
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_API_KEY=your_langsmith_api_key_here
LANGCHAIN_PROJECT=ensemble-investment-analysis
```

### Getting Your LangSmith API Key

1. Sign up at [LangSmith](https://smith.langchain.com)
2. Go to Settings → API Keys
3. Create a new API key
4. Copy the key to your `.env` file

## 📊 What Gets Traced

### Agent-Level Tracing
- **Bullish Analyst**: Growth-focused analysis with web search
- **Value Analyst**: Risk and fundamental analysis
- **Quantitative Analyst**: Data-driven insights and technical indicators
- **CIO Synthesizer**: Final recommendation synthesis

### Run-Level Metadata
- Agent type and persona
- Query content and analysis results
- Error handling and debugging information
- Performance metrics and timing

### Ensemble-Level Tracking
- Complete workflow execution
- Multi-agent coordination
- Report generation process
- Final recommendations and confidence scores

## 🏷️ Tags and Organization

### Tag Structure
- `ensemble-main`: Main ensemble workflow
- `ensemble-bullish_analysis`: Bullish analyst runs
- `ensemble-value_analysis`: Value analyst runs
- `ensemble-quant_analysis`: Quantitative analyst runs
- `ensemble-cio`: CIO synthesis runs
- `investment-analysis`: Investment-related analysis
- `multi-agent`: Multi-agent coordination
- `error`: Error tracking and debugging

### Project Organization
- **Project Name**: `ensemble-investment-analysis`
- **Run Types**: `chain`, `llm`, `tool`
- **Metadata**: Agent types, query content, analysis results

## 📈 Monitoring and Analytics

### Key Metrics Tracked
1. **Agent Performance**: Response times and success rates
2. **Analysis Quality**: Confidence scores and recommendation accuracy
3. **Error Rates**: Failed runs and error patterns
4. **Resource Usage**: Token consumption and API calls

### Dashboard Views
- **Agent Performance**: Individual agent success rates
- **Workflow Efficiency**: End-to-end execution times
- **Error Analysis**: Common failure points and patterns
- **Cost Tracking**: API usage and token consumption

## 🔍 Debugging and Troubleshooting

### Common Issues
1. **Missing API Key**: Ensure `LANGCHAIN_API_KEY` is set
2. **Network Issues**: Check `LANGCHAIN_ENDPOINT` configuration
3. **Project Access**: Verify project permissions in LangSmith

### Debug Mode
Enable detailed logging by setting:
```bash
LANGCHAIN_VERBOSE=true
```

## 🚀 Usage Examples

### Basic Ensemble Run
```bash
# Set environment variables
export LANGCHAIN_API_KEY=your_key_here
export LANGCHAIN_PROJECT=ensemble-investment-analysis

# Run ensemble with tracing
python src/ensemble.py
```

### Custom Project
```bash
# Use custom project name
export LANGCHAIN_PROJECT=my-custom-ensemble
python src/ensemble.py
```

## 📊 LangSmith Dashboard

Once configured, you can view traces in the LangSmith dashboard:

1. **Runs**: Individual agent executions
2. **Sessions**: Complete ensemble workflows
3. **Datasets**: Test data and evaluation sets
4. **Evaluations**: Performance assessments

### Key Dashboard Sections
- **Runs**: See individual agent calls and responses
- **Sessions**: Track complete ensemble workflows
- **Analytics**: Performance metrics and trends
- **Debugging**: Error analysis and troubleshooting

## 🔧 Advanced Configuration

### Custom Tracers
```python
from langchain_core.tracers import LangChainTracer

# Custom tracer with specific configuration
custom_tracer = LangChainTracer(
    project_name="custom-ensemble",
    client=langsmith_client
)
```

### Metadata Enhancement
```python
# Add custom metadata to runs
config = RunnableConfig(
    metadata={
        "custom_field": "value",
        "user_id": "user123",
        "session_id": "session456"
    }
)
```

## 📋 Best Practices

### 1. Consistent Tagging
- Use consistent tag naming conventions
- Group related runs with common tags
- Include environment information in tags

### 2. Metadata Management
- Keep metadata concise and relevant
- Avoid storing sensitive information
- Use structured data formats

### 3. Error Handling
- Always log errors to LangSmith
- Include context in error messages
- Use appropriate error tags

### 4. Performance Monitoring
- Track execution times
- Monitor resource usage
- Set up alerts for failures

## 🎯 Benefits

### Development
- **Debugging**: Easy identification of issues
- **Performance**: Track bottlenecks and optimizations
- **Quality**: Monitor agent output quality

### Production
- **Monitoring**: Real-time system health
- **Analytics**: Usage patterns and trends
- **Optimization**: Data-driven improvements

### Research
- **Experimentation**: A/B testing different approaches
- **Evaluation**: Systematic performance assessment
- **Innovation**: New agent development insights
