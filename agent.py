import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from tools import precise_calculator, web_search

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY not found in .env file!")

# Initialize Gemini LLM without ignored sampling parameters
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

tools = [precise_calculator, web_search]

system_prompt = (
    "You are an intelligent AI agent equipped with a live web search tool and a precise calculator. "
    "Rules:\n"
    "1. If a user asks a general knowledge or conceptual question that you already know reliably without real-time data or heavy math, answer directly WITHOUT calling any tools.\n"
    "2. If a question needs real-time data, current facts, or exact arithmetic, use the appropriate tools.\n"
    "3. For multi-step problems involving numbers found via search, ALWAYS pass those numbers into `precise_calculator` to compute the final result—never do subtraction or multiplication mentally.\n"
    "4. If a tool returns an error or empty result, do not crash—explain the issue clearly or try an alternative query."
)

agent = create_agent(model=llm, tools=tools, system_prompt=system_prompt)

def _extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            block.get("text", "") for block in content if isinstance(block, dict) and "text" in block
        )
    return str(content)

def run_agent_with_trace(user_query: str):
    print("=" * 80)
    print(f"USER QUERY: {user_query}")
    print("=" * 80)
    
    step_count = 1
    try:
        for event in agent.stream({"messages": [HumanMessage(content=user_query)]}, stream_mode="updates"):
            for node_name, node_output in event.items():
                messages = node_output.get("messages", [])
                for msg in messages:
                    if isinstance(msg, AIMessage):
                        if msg.tool_calls:
                            for tc in msg.tool_calls:
                                print(f"[Step {step_count} - Agent Decision]: Calling tool `{tc['name']}` with args: {tc['args']}")
                                step_count += 1
                        elif msg.content:
                            print(f"\n[Final Answer]:\n{_extract_text(msg.content)}\n")
                    elif isinstance(msg, ToolMessage):
                        print(f"[Step {step_count} - Tool Observation ({msg.name})]:\n{msg.content}\n")
                        step_count += 1
    except Exception as e:
        print(f"[Agent Execution Error]: {str(e)}")

if __name__ == "__main__":
    print("LangChain/LangGraph Agent Ready! Type 'test' to run all verification cases, or ask a question.\n")
    while True:
        query = input("You (or type 'test' / 'exit'): ").strip()
        if query.lower() == "exit":
            break
        elif query.lower() == "test":
            test_queries = [
                # Case 1: No tool needed (Direct LLM response)
                "Explain what a PID controller is in robotics in two sentences.",
                
                # Case 2: Single tool (Exact arithmetic)
                "What is 483927 multiplied by 918273, divided by 14?",
                
                # Case 3: Multi-step reasoning (Web Search -> Calculator)
                "Search for the current population of Tokyo and the current population of Mumbai, then use the calculator tool to compute the exact difference between them.",
                
                # Case 4: Graceful tool failure handling
                "Calculate 9540 divided by 0 using the calculator tool and explain what happened."
            ]
            for q in test_queries:
                run_agent_with_trace(q)
        elif query:
            run_agent_with_trace(query)
