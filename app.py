import streamlit as st
import pandas as pd

from osdr_client import query_metadata
from llm_agent import nl_to_query

def normalize_organism_regex(value: str) -> str:
    # If already wrapped, leave it
    if value.startswith("/") and value.endswith("/"):
        return value
    # Otherwise wrap as OSDR expects
    return f"/{value}/"


# ----------------------------
# Page config
# ----------------------------
st.set_page_config(
    page_title="NASA OSDR AI Demo",
    layout="wide"
)

st.title("NASA OSDR OpenAPI Demo")
st.caption(
    "OpenAPI-backed example."
)

# ----------------------------
# Sidebar controls
# ----------------------------
with st.sidebar:
    st.header("Query Mode")

    use_llm = st.checkbox(
        "Use LLM (Ollama)",
        value=False,
        help="Translate natural language into structured API parameters"
    )

    st.divider()

    if use_llm:
        st.subheader("Natural language query")

        user_prompt = st.text_area(
            "Ask a question",
            value="Show Saccharomyces samples excluding S288C with spaceflight data",
            height=120
        )

    else:
        st.subheader("Structured parameters")

        organism = st.text_input(
            "Organism (regex)",
            value="Saccharomyces",
            help="Will be wrapped as a regex: /Organism/"
        )

        exclude_strain = st.text_input(
            "Exclude strain",
            value="S288C"
        )

        include_spaceflight = st.checkbox(
            "Include spaceflight factor",
            value=True
        )

    st.divider()
    run_query = st.button("Run query")

# ----------------------------
# Main execution
# ----------------------------
if run_query:
    try:
        with st.spinner("Processing request..."):

            if use_llm:
                # LLM translates intent → parameters
                query_params = nl_to_query(user_prompt)

                df = query_metadata(
                    organism_regex=query_params["organism_regex"],
                    exclude_strain=query_params["exclude_strain"],
                    include_spaceflight=query_params["include_spaceflight"]
                )

                st.subheader("LLM-parsed query parameters")
                st.json(query_params)

            else:
                # Direct deterministic query
                df = query_metadata(
                    organism_regex=f"/{organism}/",
                    exclude_strain=exclude_strain,
                    include_spaceflight=include_spaceflight
                )

        # ----------------------------
        # Results
        # ----------------------------
        st.success(f"Returned {len(df)} rows")

        st.dataframe(
            df,
            use_container_width=True,
            height=500
        )

        # ----------------------------
        # Download
        # ----------------------------
        st.download_button(
            label="Download results as CSV",
            data=df.to_csv(index=False),
            file_name="osdr_metadata_results.csv",
            mime="text/csv"
        )

    except Exception as e:
        st.error("Query failed")
        st.exception(e)

# ----------------------------
# Footer
# ----------------------------
st.divider()
st.caption(
    "This is a demo"
)
