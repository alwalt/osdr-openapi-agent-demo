# NASA OSDR OpenAPI Demo

Streamlit app demonstrating OpenAPI-driven LLM integration with NASA's Open Science Data Repository.

## Quick Start

```bash
streamlit run app.py
```

For LLM mode, ensure Ollama is running:
```bash
ollama serve  # Requires llama3.2 model
```

## Features

- **Manual mode**: Direct API queries with structured parameters
- **LLM mode**: Natural language queries translated to API calls
- OpenAPI spec validates all parameters

## Dependencies

```bash
pip install streamlit pandas requests pyyaml
```
