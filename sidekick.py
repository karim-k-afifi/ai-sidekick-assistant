from dotenv import load_dotenv
import os
from typing import Optional, List, TypedDict, Annotated
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, BaseMessage, ToolMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
from sidekick_tools import playwright_tools, other_tools

load_dotenv(override=True)

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    task: str

class Sidekick:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=os.getenv("GOOGLE_API_KEY"),
            temperature=0.5,
            max_output_tokens=2048
        )
        
        self.tools = []
        self.browser = None
        self.playwright = None
        self.graph = None
        
    async def setup(self):
        playwright_tool_set, self.browser, self.playwright = await playwright_tools()
        other_tool_set = await other_tools()
        self.tools = playwright_tool_set + other_tool_set
        
        # Bind tools to LLM
        llm_with_tools = self.llm.bind_tools(self.tools)
        
        # Define the agent logic
        def call_model(state: AgentState):
            messages = state["messages"]
            system_msg = SystemMessage(content=f"""You are Sidekick, a powerful AI assistant. Complete tasks efficiently and directly.

Current Task: {state.get('task', '')}

Available Tools & When to Use:
- search: DuckDuckGo web search - Returns top 5 recent results with titles, descriptions, and URLs
- navigate_browser/extract_text: Playwright browser - Navigate to specific websites and extract content
- python_repl: Execute Python code for calculations and data processing
- File tools: read/write files in sandbox/
- Playwright MCP tools: Advanced browser automation

Search Strategy:
- For NEWS: Use specific terms like "Call of Duty Black Ops 6 2025" or "gaming news COD"
- For GENERAL INFO: Use clear, specific queries
- Search returns 5 results - use them directly, don't search multiple times
- If results aren't relevant, try ONE more search with better keywords, then STOP

Decision Tree:
- User wants to SEARCH/FIND information → Use 'search' tool ONCE with good keywords
- User wants to NAVIGATE/BROWSE specific website → Use Playwright tools (navigate_browser → extract_text)
- User wants to RUN code → Use python_repl
- User wants to SAVE results → Use file tools after getting content

Rules:
- Use search tool ONCE with the best possible query
- Present the search results directly to the user
- Don't retry searches unless explicitly asked
- Complete tasks in 2-3 tool calls maximum
- Browser runs headless (no visible window)""")
            
            response = llm_with_tools.invoke([system_msg] + messages)
            return {"messages": [response]}
        
        def should_continue(state: AgentState):
            messages = state["messages"]
            last_message = messages[-1]
            if not last_message.tool_calls:
                return "end"
            return "continue"
        
        # Build the graph
        workflow = StateGraph(AgentState)
        workflow.add_node("agent", call_model)
        workflow.add_node("tools", ToolNode(self.tools))
        
        workflow.set_entry_point("agent")
        workflow.add_conditional_edges(
            "agent",
            should_continue,
            {
                "continue": "tools",
                "end": END
            }
        )
        workflow.add_edge("tools", "agent")
        
        # Compile with recursion limit to prevent infinite loops
        self.graph = workflow.compile(
            checkpointer=None,
            interrupt_before=None,
            interrupt_after=None,
            debug=False
        )

    async def run_superstep(self, message: str, history: List) -> List:
        if not message:
            return history
        
        if history is None:
            history = []
        
        # Add user message to history first
        history.append({"role": "user", "content": message})
            
        try:
            # Convert history to messages format (excluding the message we just added)
            messages = []
            for msg in history[:-1]:  # Exclude the last message we just added
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    messages.append(AIMessage(content=msg["content"]))
            
            # Add current user message
            messages.append(HumanMessage(content=message))
            
            # Run the graph with recursion limit
            result = await self.graph.ainvoke(
                {
                    "messages": messages,
                    "task": message
                },
                config={"recursion_limit": 50}
            )
            
            # Extract the final response
            final_messages = result["messages"]
            assistant_message = None
            for msg in reversed(final_messages):
                if isinstance(msg, AIMessage) and msg.content:
                    assistant_message = msg.content
                    break
            
            if not assistant_message:
                assistant_message = "Task completed but no response generated."
            
            # User message already added at the start, just add assistant response
            history.append({"role": "assistant", "content": assistant_message})
            return history
            
        except Exception as e:
            error_message = f"Error occurred: {str(e)}\nPlease try again or rephrase your request."
            # User message already added at the start, just add error response
            history.append({"role": "assistant", "content": error_message})
            return history

    def cleanup(self):
        """Clean up resources"""
        if self.browser:
            try:
                import asyncio
                asyncio.get_event_loop().run_until_complete(self.browser.close())
            except:
                pass
        if self.playwright:
            try:
                import asyncio
                asyncio.get_event_loop().run_until_complete(self.playwright.stop())
            except:
                pass