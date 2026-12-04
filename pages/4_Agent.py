# Lab 4: Agent page
# TODO: Rename this file to fit your page. Keep the number at the front.
#
# Your chatbot again, but now the agent can call your own Python functions as tools
# (see "Giving Your Agent Tools" on Canvas).
# It should:
#   - include at least 2 data-processing functions for your API, written by you, with type
#     hints and docstrings (the agent reads these to decide when to use each tool)
#   - include at least 2 extra tools, which you may build with help from AI. Base these tools
#     on the "cool things to do" in your Dream Project Plan (see "Building Tools for Your Plan" on Canvas)
#   - leave a comment on each tool, and any other code, that AI helped you write
#   - give your tools to a Pydantic AI Agent with tools=[...]
#   - use Streamlit's chat elements, remember the conversation, and use try/except
#   - show what the agent did: which tools it called, and a display of their results
#     (see "Displaying What the Agent Does" on Canvas)

import requests
import streamlit as st
from pydantic_ai import Agent
from pydantic_ai.messages import ToolCallPart, ToolReturnPart

# Your tools go here (You must define your tools before your agent!):




# Your agent goes here:

# Lab 4: Agent page
# PAGE CONFIGURATION
st.set_page_config(
    page_title="HR Buddy Agent",
    page_icon="🔬",
    layout="wide"
)

# NIH API REQUEST FUNCTION
@st.cache_data(ttl=3600)
def getProjects(topic: str, university: str, year: int) -> list:
    """
    Retrieve up to 500 NIH research projects based on topic,
    university, and fiscal year.
    """
    criteria = {"fiscal_years": [year]}

    if topic.strip() != "":
        criteria["advanced_text_search"] = {
            "operator": "and",
            "search_field": "all",
            "search_text": topic.strip()
        }

    if university != "All institutions":
        criteria["org_names"] = [university]

    payload = {
        "criteria": criteria,
        "offset": 0,
        "limit": 500
    }

    response = requests.post(
        "https://api.reporter.nih.gov/v2/projects/search",
        json=payload,
        timeout=25
    )

    response.raise_for_status()
    return response.json().get("results", [])


# DATA-PROCESSING FUNCTION 1
def summarize_projects(
    topic: str,
    university: str = "All institutions",
    year: int = 2025
) -> dict:
    """
    Calculate the number of NIH research projects and total
    funding for a research topic, university, and fiscal year.
    """
    projects = getProjects(topic, university, year)
    totalFunding = 0

    for project in projects:
        funding = project.get("award_amount") or 0

        try:
            totalFunding += float(funding)
        except (ValueError, TypeError):
            continue

    return {
        "project_count": len(projects),
        "total_funding": totalFunding
    }


# DATA-PROCESSING FUNCTION 2
def count_projects_by_institution(
    topic: str,
    year: int = 2025
) -> dict:
    """
    Count the retrieved NIH research projects at each
    institution for a specific research topic and fiscal year.
    """
    projects = getProjects(topic, "All institutions", year)

    institutionCounts = {}

    for project in projects:
        organization = project.get("organization") or {}
        institution = organization.get("org_name") or "Not listed"

        if institution not in institutionCounts:
            institutionCounts[institution] = 0

        institutionCounts[institution] += 1

    return institutionCounts


# EXTRA TOOL 1
def compare_research_topics(
    topic_one: str,
    topic_two: str,
    year: int = 2025
) -> dict:
    """
    Compare NIH project counts and funding for two research
    topics within the same fiscal year.
    """
    results_one = summarize_projects(
        topic_one, "All institutions", year
    )

    results_two = summarize_projects(
        topic_two, "All institutions", year
    )

    return {
        "First topic": {
            "Topic": topic_one,
            **results_one
        },
        "Second topic": {
            "Topic": topic_two,
            **results_two
        }
    }

# EXTRA TOOL 2
def institution_research_spotlight(
    topic: str,
    year: int = 2025
) -> dict:
    """
    Identify the five institutions with the most retrieved
    NIH-funded projects in a particular research topic.
    """
    institution_results = count_projects_by_institution(
        topic, year
    )

    spotlight = {}

    while len(spotlight) < 5 and len(institution_results) > 0:
        highestInstitution = ""
        highestCount = -1

        for institution in institution_results:
            count = institution_results[institution]

            if count > highestCount:
                highestCount = count
                highestInstitution = institution

        spotlight[highestInstitution] = highestCount
        institution_results.pop(highestInstitution)

    return spotlight


research_agent = Agent(
    "google:gemini-3.5-flash-lite",

    tools=[
        summarize_projects,
        count_projects_by_institution,
        compare_research_topics,
        institution_research_spotlight
    ],

    instructions="""
    You are Health Research Buddy Agent, nicknamed HR Buddy,
    a friendly AI research assistant for undergraduate
    students interested in biomedical research who are on the pre-med track.

    You have access to tools that retrieve and analyze
    real research data from the NIH RePORTER API.

    Help users explore biomedical research topics such as
    neuroscience, genetics, cancer biology, immunology,
    and biomedical engineering.

    Use your tools when users ask about research project
    counts, funding, research institutions, or comparisons
    between research topics.

    Use All institutions when the user does not specify
    a particular university.

    Use fiscal year 2025 by default if the user does not
    specify a year, and tell the user which year was used every time.

    Each search retrieves up to 500 matching NIH project
    records. Never represent these results as complete
    NIH-wide statistics.

    Missing funding amounts are treated as zero in the
    calculations.

    Do not fabricate research statistics, funding amounts,
    institutions, or available research positions.

    Keep responses clear, approachable, and conversational.

    Stay focused on biomedical research, science,
    undergraduate research, and pre-med topics.
    """
)


# PAGE HEADER AND LAYOUT
with st.container(border=True):
    header_col, info_col = st.columns([2, 1])

    with header_col:
        st.title("🔬 HR Buddy Research Agent")

        st.write(
            "Explore real NIH research data, compare research topics, "
            "analyze funding, and discover leading research institutions "
            "with your AI-powered research assistant."
        )

        st.badge("NIH Database", color="violet")
        st.badge("AI Research Agent", color="blue")
        st.badge("Biomedical Research", color="green")

    with info_col:
        st.metric("Available Tools", "4")
        st.metric("Maximum Records per Search", "500")

st.divider()


# FEATURE OVERVIEW

feature_col, example_col = st.columns([1, 1])

with feature_col:
    with st.container(border=True):
        st.subheader("What can HR Buddy do?")

        st.markdown("""
        - Compare funding between research topics
        - Calculate NIH funding at universities
        - Identify institutions active in research fields
        - Rank the five leading institutions
        """)

with example_col:
    with st.container(border=True):
        st.subheader("Example Questions")

        st.markdown("""
        - Compare neuroscience and genetics research in 2025.
        - How much cancer research funding did Emory receive in 2025?
        - Which institutions conduct the most immunology research?
        """)

st.caption(
    "Research results are based on up to 500 records per search."
)

st.divider()


# SIDEBAR

with st.sidebar:
    st.title("🔬 HR Buddy")
    st.write("Your biomedical research assistant.")

    st.divider()

    st.subheader("How to use")

    st.write(
        "Ask questions about NIH-funded research, "
        "project funding, institutions, and biomedical topics."
    )

    st.divider()

    st.subheader("Research Topics")

    st.markdown("""
    - Neuroscience
    - Genetics
    - Cancer Biology
    - Immunology
    - Biomedical Engineering
    """)

    st.divider()

    st.caption("Powered by NIH RePORTER and Gemini AI.")


# CONVERSATION MEMORY

if "research_message_history" not in st.session_state:
    st.session_state.research_message_history = []

if "research_agent_history" not in st.session_state:
    st.session_state.research_agent_history = []


# TOOL CALL AND RESULT DISPLAY

def display_tools(toolCalls, toolResults, container):
    if len(toolCalls) > 0 or len(toolResults) > 0:

        activity = container.expander("View Agent Activity")

        stepsTab, resultsTab = activity.tabs(
            ["Tool Calls", "Tool Results"]
        )

        with stepsTab:
            for i in range(len(toolCalls)):
                tool = toolCalls[i]

                st.write(f"**Step {i + 1}: {tool['name']}**")
                st.write(tool["arguments"])

        with resultsTab:
            for tool in toolResults:
                st.write(f"**{tool['name']}**")
                st.json(tool["result"])


# CHAT SECTION

st.subheader("Chat with HR Buddy")

chat_area = st.container(
    border=True,
    height=500
)


# DISPLAY PREVIOUS CONVERSATION

with chat_area:
    for message in st.session_state.research_message_history:

        chat = st.chat_message(message["role"])
        chat.write(message["content"])

        if message["role"] == "assistant":
            display_tools(
                message.get("tool_calls", []),
                message.get("tool_results", []),
                chat
            )

# USER INPUT
user_input = st.chat_input(
    "Ask me about NIH research and funding..."
)

# RUN AGENT
if user_input:

    with chat_area:
        st.chat_message("user").write(user_input)

    st.session_state.research_message_history.append({
        "role": "user",
        "content": user_input
    })

    loading = st.empty()

    try:
        loading.info("Analyzing research data...")

        result = research_agent.run_sync(
            user_input,
            message_history=st.session_state.research_agent_history
        )

        loading.empty()

        response = result.output

        toolCalls = []
        toolResults = []

        # Identify tool calls and their results
        for message in result.new_messages():
            for part in message.parts:

                if isinstance(part, ToolCallPart):
                    toolCalls.append({
                        "name": part.tool_name,
                        "arguments": part.args_as_dict()
                    })

                elif isinstance(part, ToolReturnPart):
                    toolResults.append({
                        "name": part.tool_name,
                        "result": part.content
                    })

        # Display assistant response and tool activity
        with chat_area:
            assistantChat = st.chat_message("assistant")
            assistantChat.write(response)

            display_tools(
                toolCalls,
                toolResults,
                assistantChat
            )

        # Save assistant response and tool activity
        st.session_state.research_message_history.append({
            "role": "assistant",
            "content": response,
            "tool_calls": toolCalls,
            "tool_results": toolResults
        })

        # Update agent conversation history
        st.session_state.research_agent_history = result.all_messages()

    except Exception as error:
        loading.empty()

        st.error("Sorry, something went wrong! Please try again!")
        st.caption(str(error))


# CLEAR CHAT BUTTON

if st.button("Clear Chat"):
    st.session_state.research_message_history = []
    st.session_state.research_agent_history = []
    st.rerun()
