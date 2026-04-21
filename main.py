import os
from asyncio import tasks

import yaml
from rich.console import Console
from rich.markdown import Markdown
from crewai import LLM, Agent, Crew, Process, Task
from crewai_tools import EXASearchTool, ScrapeWebsiteTool
from dotenv import load_dotenv

from guardrails import write_report_guardrail
from hooks import save_file_report
from CustomPlotTool import CustomPltTool

load_dotenv()
# retrieving the API KEI for exa
os.environ["EXA_API_KEY"] = os.getenv("EXA_API_KEY", "")
# creating the LLM (OpenAI Model)
researcher_llm = LLM(model="openai/gpt-4o-mini", api_key=os.getenv("OPENAI_API_KEY"))

# instancing the tools

exa_search_tool = EXASearchTool()
scrape_website_tool = ScrapeWebsiteTool()
custom_plot_tool = CustomPltTool()


# creating Agents
with open("config/agents.yaml", "r") as file:
    agent_config = yaml.safe_load(file)

research_planner = Agent(
    config=agent_config["research_planner"], verbose=True, max_rpm=30, max_iter=5
)
internet_researcher = Agent(
    config=agent_config["researcher"],
    verbose=True,
    tools=[exa_search_tool,scrape_website_tool],
    max_rpm=30,
    max_iter=5
)
fact_checker = Agent(
    config=agent_config["fact_checker"],
    verbose=True,
    tools=[exa_search_tool, scrape_website_tool],
    max_rpm=30,
    max_iter=5
)
report_writer = Agent(
    config=agent_config["report_writer"],
    verbose=True,
    tools=[custom_plot_tool],
    max_rpm=30,
    max_iter=5
)

#creating Tasks

with open("config/tasks.yaml", 'r') as file:
    task_config = yaml.safe_load(file)

create_research_plan_task = Task(
    config= task_config["create_research_plan_task"],
    agent=research_planner
)
gather_research_data_task = Task(
    config= task_config["gather_research_data_task"],
    agent=internet_researcher
)

verify_information_quality_task = Task(
    config= task_config["verify_information_quality_task"],
    agent=fact_checker
)

write_final_report_task = Task(
    config= task_config["write_final_report_task"],
    agent=report_writer,
    guardrails=[write_report_guardrail]
)

#Creating the Crew (Pandilla) :💪
deep_research_combo= Crew(
    #including Agents
    agents=[research_planner,internet_researcher,fact_checker,report_writer],
    #including all Tasks
    tasks=[create_research_plan_task,
           gather_research_data_task,
           verify_information_quality_task,
           write_final_report_task
           ],
    memory=True,
    after_kickoff_callbacks=[save_file_report]

)

# write your query in the "user_query" value
inputs = {
    "user_query": "Evaluate the feasibility and performance impact of running quantized local LLMs (Llama 3 or Mistral) on CachyOS for real-time Spanish-to-English translation in a mobile podcasting setup."
}

# Execute the crew's tasks
result = deep_research_combo.kickoff(inputs=inputs)

#formating the result
console=Console()
console.print(Markdown(result))