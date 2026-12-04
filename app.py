import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from streamlit.errors import StreamlitSecretNotFoundError


load_dotenv()

DEFAULT_MODEL = "gpt-4o-mini"


def get_api_key():
    """Read the API key from Streamlit secrets or the local environment."""
    environment_key = os.getenv("OPENAI_API_KEY")
    if environment_key:
        return environment_key

    try:
        secret_key = st.secrets.get("OPENAI_API_KEY")
    except (AttributeError, StreamlitSecretNotFoundError):
        secret_key = None

    return secret_key


def build_report_prompt(business_idea):
    current_date = datetime.now().strftime("%B %Y")
    return f"""Create a practical, evidence-informed launch analysis for this business idea:
{business_idea}

Market: United Kingdom. Current date: {current_date}.
The reader may be a first-time founder or an existing small-business owner.

Use web research to verify current, relevant facts. Prioritize authoritative UK sources
for regulation and official statistics, and credible sources for market and competitor
information. Cite researched claims inline using the source citations supplied by web
search. Clearly distinguish sourced facts from estimates, assumptions, and your own
recommendations. Never invent market statistics, supplier quotes, or legal requirements;
state when evidence is unavailable and identify what the founder should verify.

Structure the report with clear Markdown headings and cover:
1. Executive summary and initial viability assessment.
2. UK market demand, trends, customer segments, and ideal first customer.
3. Competitor landscape and differentiated positioning.
4. Pricing, revenue model, and key cost categories; label financial figures as estimates.
5. Marketing and customer acquisition: at least five prioritized, actionable tactics,
   including suitable channels, an initial test, and success measures.
6. Manufacturing, sourcing, or service-delivery plan: requirements, supplier strategy,
   quality control, inventory/capacity, and practical alternatives for a small launch.
7. UK operations and compliance areas to investigate, with authoritative sources where
   possible. Make clear this is general information, not legal or tax advice.
8. Main risks, assumptions, and low-cost ways to validate them.
9. A phased 90-day launch plan with concrete milestones.
10. The three most important next actions for the founder.

Be specific to the submitted idea rather than giving generic startup advice. Keep the
report useful and concise enough to act on, while providing enough detail in each area."""


def collect_citations(response):
    """Extract unique web-search citations from the Responses API output."""
    citations = []
    seen_urls = set()

    for item in getattr(response, "output", []):
        if getattr(item, "type", None) != "message":
            continue
        for content in getattr(item, "content", []):
            for annotation in getattr(content, "annotations", []):
                if getattr(annotation, "type", None) != "url_citation":
                    continue
                url = getattr(annotation, "url", None)
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    citations.append(
                        {
                            "title": getattr(annotation, "title", None) or url,
                            "url": url,
                        }
                    )
    return citations


def analyze_business(business_idea):
    api_key = get_api_key()
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Add it to your local .env file or "
            "Streamlit deployment secrets."
        )

    client = OpenAI(api_key=api_key)
    model = os.getenv("OPENAI_MODEL", DEFAULT_MODEL)
    response = client.responses.create(
        model=model,
        tools=[{"type": "web_search"}],
        input=[
            {
                "role": "system",
                "content": (
                    "You are a rigorous UK business launch analyst. Give practical, "
                    "balanced recommendations and use current web research when useful."
                ),
            },
            {"role": "user", "content": build_report_prompt(business_idea)},
        ],
    )

    report = response.output_text
    if not report:
        raise RuntimeError("The research service returned an empty report. Please retry.")
    return report, collect_citations(response)


def main():
    st.set_page_config(page_title="Product Analysis Dashboard", page_icon="📊", layout="wide")
    st.title("Product Analysis Dashboard")
    st.write(
        "Explore a business idea and get a UK-focused launch report with current web "
        "research, citations, and practical next steps."
    )

    with st.form("business_idea_form"):
        business_idea = st.text_input(
            "What business or product are you considering?",
            placeholder="For example: a sustainable candle brand in the UK",
            max_chars=300,
        )
        submitted = st.form_submit_button("Create launch report", type="primary")

    if submitted:
        idea = business_idea.strip()
        if not idea:
            st.warning("Enter a business idea to get started.")
            return

        try:
            with st.spinner("Researching the UK market and building your report…"):
                report, citations = analyze_business(idea)
            st.success(f"Launch analysis for: {idea}")
            st.markdown(report)

            if citations:
                with st.expander(f"Research sources ({len(citations)})"):
                    for citation in citations:
                        st.markdown(f"- [{citation['title']}]({citation['url']})")
            else:
                st.info(
                    "No source links were returned for this report. Treat specific market "
                    "claims as unverified and check them before making decisions."
                )
        except Exception as error:
            st.error(f"Could not create the report: {error}")

    st.caption(
        "Reports are generated on demand and are not saved. Research and recommendations "
        "are for planning purposes; verify important business, legal, and financial details."
    )


if __name__ == "__main__":
    main()
