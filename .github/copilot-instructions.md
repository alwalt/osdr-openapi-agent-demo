# NASA OSDR OpenAPI Demo - AI Agent Instructions

## Project Overview
Streamlit app demonstrating OpenAPI-driven LLM integration with NASA's Open Science Data Repository (OSDR). The app translates natural language queries into structured API calls using Ollama, with the OpenAPI spec serving as the source of truth for parameter validation.

## Architecture: Three-Layer Design

1. **UI Layer** ([app.py](../app.py))
   - Streamlit interface with toggle between LLM and manual modes
   - Handles user input, displays results as DataFrame with CSV export
   
2. **LLM Translation** ([llm_agent.py](../llm_agent.py))
   - Converts natural language → structured query parameters
   - System prompt dynamically constructed from OpenAPI spec via `get_allowed_query_params()`
   - Validates LLM output against expected keys before passing to client
   
3. **API Client** ([osdr_client.py](../osdr_client.py))
   - Thin wrapper around OSDR `/v2/query/metadata/` endpoint
   - Returns pandas DataFrames parsed from CSV responses

## Critical Data Flow
```
User prompt → nl_to_query() → {organism_regex, exclude_strain, include_spaceflight}
           ↓
OpenAPI spec (openapi.yaml) validates allowed parameters
           ↓
query_metadata() → OSDR API → DataFrame
```

## Key Patterns

### Regex Wrapping Convention
OSDR API expects organism filters wrapped in forward slashes. Both [osdr_client.py](../osdr_client.py) and [llm_agent.py](../llm_agent.py) enforce this:
```python
# Input: "Saccharomyces" → Output: "/Saccharomyces/"
```

### OpenAPI as Source of Truth
[openapi_utils.py](../openapi_utils.py) extracts allowed parameters directly from [openapi.yaml](../openapi.yaml):
```python
ALLOWED_PARAMS = get_allowed_query_params("/v2/query/metadata/")
```
This prevents LLM hallucination of invalid API parameters.

### LLM Response Parsing
[llm_agent.py](../llm_agent.py) uses regex extraction to handle LLM formatting variations:
```python
text = re.sub(r"```json|```", "", text, flags=re.IGNORECASE).strip()
match = re.search(r"\{.*\}", text, flags=re.DOTALL)
```

## Running the App

**Start Streamlit:**
```bash
streamlit run app.py
```

**Requires Ollama running locally** (for LLM mode):
```bash
ollama serve  # Expects llama3.2 model at localhost:11434
```

## Dependencies
- `streamlit` - UI framework
- `pandas` - DataFrame handling for API results
- `requests` - HTTP client for OSDR API and Ollama
- `pyyaml` - OpenAPI spec parsing

## Error Handling Philosophy
All components raise exceptions upward; [app.py](../app.py) catches at the top level and displays via `st.error()` + `st.exception()`. No silent failures.

## When Modifying Query Parameters
1. Update [openapi.yaml](../openapi.yaml) first (parameters section)
2. [openapi_utils.py](../openapi_utils.py) automatically reflects changes
3. Update LLM system prompt in [llm_agent.py](../llm_agent.py) if needed
4. Add parameter handling in [osdr_client.py](../osdr_client.py) `query_metadata()`
