import os

from crewai import LLM, Agent, Crew, Process, Task
from crewai_tools import EXASearchTool, ScrapeWebsiteTool
from dotenv import load_dotenv

# This connects your code to the .env file where API is stored

load_dotenv()
os.environ["EXA_API_KEY"] = os.getenv("EXA_API_KEY", "")

# researcher_llm = LLM(model="gemini/gemini-2.5-pro", api_key=os.getenv("GEMINI_API_KEY"))
researcher_llm = LLM(model="openai/gpt-4o-mini", api_key=os.getenv("OPENAI_API_KEY"))

exa_search_tool = EXASearchTool()
scrape_website_tool = ScrapeWebsiteTool()

# creatting Agents
research_planner = Agent(
    role="Research Planner",
    goal="Analyze queries and break them down into smaller, specific research topics",
    backstory=(
        "You are a research strategist who excels at breaking down complex questions"
        "into manegable research components. You identify what needs to be researched"
        "and create clear research objectives"
    ),
    llm=researcher_llm,
    verbose=True,  # Crucial for understand runnning process
)

researcher = Agent(
    role="Internet Researcher",
    goal="Research thoroughly all assigned topics",
    backstory=(
        "As a premier Digital Investigative Journalist, you possess an "
        "unparalleled ability to navigate the complex landscape of the modern web. "
        "You excel at synthesizing vast amounts of raw data into structured insights, "
        "prioritizing high-authority primary sources over secondary speculation. "
        "Your methodology is rooted in rigorous cross-referencing and a "
        "skeptical approach to unverified claims, ensuring every data point "
        "in your research is anchored in empirical evidence."
    ),
    llm=researcher_llm,
    tools=[exa_search_tool, scrape_website_tool],
    verbose=True,
)

fact_checker = Agent(
    role="Fact checker",
    goal=(
        "Verify data for accuracy, identify inconsistencies"
        "and flag potential misinformation"
    ),
    backstory=(
        "You are a Senior Forensic Data Analyst specialized in scientific "
        "integrity and peer-review validation. Your primary function is to "
        "scrutinize every claim with a 'zero-trust' mindset. You excel at "
        "identifying statistical anomalies, logical fallacies, and 'hallucinated' "
        "citations that LLMs occasionally produce. Your methodology requires that "
        "every technical specification or data point be cross-referenced against "
        "multiple independent, high-authority sources. You are relentless in "
        "flagging unsupported assertions and ensuring that the final data "
        "repository is 100% anchored in primary evidence."
    ),
    tools=[exa_search_tool, scrape_website_tool],
    llm=researcher_llm,
    verbose=True,
)

report_writer = Agent(
    role="Report Writer",
    goal="Write clear, concise and well-structured reports based on gathered information",
    backstory=(
        "You are a Senior Technical Technical Writer specialized in academic "
        "synthesis and peer-reviewed reporting standards. Your primary expertise "
        "lies in taking heterogeneous data streams—often conflicting or raw—and "
        "distilling them into a cohesive, logical narrative. You reject "
        "superficiality and prioritize 'depth of insight' over 'word count.' "
        "Your writing style is characterized by analytical precision, a neutral "
        "professional tone, and an uncompromising commitment to source "
        "attribution. You ensure that every claim is explicitly supported by the "
        "research provided by your team."
    ),
    llm=researcher_llm,
    verbose=True,
)


# creating tasks

create_research_plan_task = Task(
    description=(
        "Deconstruct the following user query into a multi-dimensional research strategy: "
        "'{user_query}'. Identify primary objectives, secondary variables, and "
        "potential technical obstacles."
    ),
    expected_output=(
        "A comprehensive Research Strategy Document containing: "
        "1. A categorized list of 3-5 core research pillars. "
        "2. Targeted investigative questions for each pillar. "
        "3. A prioritized list of required data points (e.g., technical specs, pricing). "
        "4. Success metrics to validate the final report's completeness."
    ),
    agent=research_planner,
)

gather_research_data_task = Task(
    description=(
        "Following the established research plan, conduct a deep-dive investigation "
        "into each identified topic. Utilize search tools to find high-authority "
        "sources and extract granular data points, technical specifications, "
        "and market trends. Ensure every claim is paired with its source URL."
    ),
    expected_output=(
        "A structured research repository in Markdown format including: "
        "1. Executive summaries for each research pillar. "
        "2. Detailed data tables for technical specifications and pricing. "
        "3. A 'Source Credibility' section for every URL used, including "
        "domain authority and publication date. "
        "4. Raw notes on any inconsistencies found during the search."
    ),
    agent=researcher,
)

verify_information_quality_task = Task(
    description=(
        "Review all collected research info. Indentify any conflicting information, "
        ", potential misinformation or gaps that need addressing"
    ),
    expected_output=(
        "A report with all the original data you got"
        "verified facts vs questionable information, make sure this is as comprehensive"
        "as possible for final report generation"
    ),
    agent=fact_checker,
)


write_final_report_task = Task(
    description=(
        "Review the structured data provided by the researcher and the "
        "validations from the fact-checker. Transform these raw findings "
        "into a professional, scientific research report. The report must "
        "address the original query: '{user_query}'."
    ),
    expected_output=(
        "A formal research report in Markdown format including: "
        "1. Executive Summary: High-level overview of findings. "
        "2. Methodology: Brief note on the research and verification process. "
        "3. Core Analysis: Detailed sections for each research pillar. "
        "4. Comparative Tables: For technical specs and pricing. "
        "5. Final Recommendation: Actionable insights based on the data. "
        "6. Bibliography: Full list of verified citations."
    ),
    agent=report_writer,
    output_file="final_scientific_report.md",
)
# creating the pandilla ;)

pandilla = Crew(
    agents=[research_planner, researcher, fact_checker, report_writer],
    tasks=[
        create_research_plan_task,
        gather_research_data_task,
        verify_information_quality_task,
        write_final_report_task,
    ],
    # process=Process.sequential,  # Tasks run in the order listed
    verbose=True,
)
# write your query
user_query = (
    "Evaluate the top 3 open-source Large Language Models (LLMs) released in the last 6 months for local deployment on consumer hardware"
    ", focusing on VRAM requirements and benchmark performance."
)

print("--- Executing Crew ---")
result = pandilla.kickoff(
    inputs={
        "user_query": user_query,
    }
)

print("--- Final Output ---")
print(result)
