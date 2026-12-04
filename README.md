# Product Analysis Dashboard

A Streamlit proof of concept that turns a business idea into a UK-focused launch
analysis. It uses the OpenAI Responses API with built-in web search to research the
idea and present practical recommendations and source links.

## Features

- Simple business-idea input, with no account or additional questionnaire.
- Market, customer, competitor, pricing, marketing, manufacturing/operations,
  compliance, risks, and a phased 90-day launch plan.
- Current web research with citations when sources are returned by web search.
- Reports are generated on demand and are not persisted.

## Run locally

1. Use Python 3.10 or newer and create/activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and set `OPENAI_API_KEY` to your API key. Optionally
   change `OPENAI_MODEL`.
4. Start Streamlit:

   ```bash
   streamlit run app.py
   ```

Keep `.env` private; it is excluded from Git. For a Streamlit deployment, add
`OPENAI_API_KEY` (and optionally `OPENAI_MODEL`) in the app's secrets configuration.

## Notes

Web research and model output can be incomplete or inaccurate. Verify important market,
regulatory, legal, and financial details with appropriate authoritative sources and
professional advice before acting.
