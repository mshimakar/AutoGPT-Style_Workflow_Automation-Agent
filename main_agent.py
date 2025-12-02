# main_agent.py
import os
from langchain.agents import AgentExecutor, create_react_agent
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from agent_tools import get_all_tools
from memory import retrieve_context, add_to_memory

# --- Agent Configuration ---
# Ensure OPENAI_API_KEY is set in your environment
if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY environment variable not set.")

LLM_MODEL = "gpt-4-turbo" # Use a powerful model for complex reasoning

# --- Custom Agent Prompt ---
CUSTOM_PROMPT_TEMPLATE = """
You are an advanced **AutoGPT-Style Workflow Automation Agent**. Your goal is to achieve the user's objective by autonomously breaking it down into smaller, executable steps.

Follow the **ReAct** pattern:

1.  **Thought:** Analyze the user's objective, the context, and the previous observation. Determine the single, next logical step.
2.  **Action:** State the specific tool and its arguments. Use the format: `tool_name(arg1="value1", arg2="value2")`.
3.  **Observation:** The result returned by the tool (this will be provided to you automatically).

**IMPORTANT RULES:**
1.  Always strive to complete the goal efficiently.
2.  If an 'async_web_scraper' action is taken, the next action MUST be 'check_task_status' using the returned Task ID.
3.  When checking task status, if the status is PENDING or STARTED, you must wait a few seconds and check again.
4.  Once the final result is obtained, use the 'file_writer' tool to save the key findings to a file named 'final_report.txt'.

**Available Tools:**
{tools}

**Past Context/Learned Information:**
{context}

**User Objective:**
{input}
"""

def initialize_agent():
    """Sets up the LangChain ReAct agent executor."""
    tools = get_all_tools()
    llm = ChatOpenAI(model=LLM_MODEL, temperature=0)
    
    # 1. Create the base prompt
    base_prompt = PromptTemplate.from_template(CUSTOM_PROMPT_TEMPLATE)
    
    # 2. Create the ReAct agent
    agent = create_react_agent(llm, tools, base_prompt)
    
    # 3. Create the Agent Executor (The runnable chain)
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True, # Logs every Thought/Action/Observation
        handle_parsing_errors=True,
        max_iterations=15 # Safety guardrail
    )
    return agent_executor, base_prompt

def run_workflow(objective: str):
    """
    Executes the agent workflow, injecting memory context before running,
    and logging the final result afterward.
    """
    agent_executor, base_prompt = initialize_agent()
    
    # 1. Retrieve relevant memory for context
    memory_context = retrieve_context(objective)
    
    # 2. Final prompt construction (injecting tools and context)
    final_prompt = base_prompt.format(
        tools=agent_executor.agent.tool_names,
        context=memory_context,
        input=objective
    )
    
    print("\n" + "="*80)
    print(f"🚀 Running Agent with Objective: {objective}")
    print("="*80 + "\n")

    # 3. Run the agent and capture the result
    try:
        # LangChain Agents typically use 'input' key for the objective
        result = agent_executor.invoke({"input": final_prompt})
        final_output = result.get('output', 'Agent completed without specific output.')
        print("\n" + "#"*80)
        print(f"✅ AGENT WORKFLOW COMPLETED. Final Result: {final_output}")
        print("#"*80)
        
        # 4. Self-Improving/Logging: Add the successful task to memory
        add_to_memory(objective, final_output)
        
    except Exception as e:
        print("\n" + "!"*80)
        print(f"🛑 AGENT WORKFLOW FAILED: {e}")
        print("!"*80)

if __name__ == "__main__":
    # Example Workflow Objective
    USER_OBJECTIVE = (
        "First, use the async web scraper to analyze 'http://test-website.com/data' "
        "and find the number of data points. Then, summarize the findings and use "
        "the file_writer tool to save the summary to 'data/task_summary.md'."
    )
    
    # You will need to manually run the three terminal commands (Redis, Celery, FastAPI)
    # before running this script.
    run_workflow(USER_OBJECTIVE)