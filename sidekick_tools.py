from playwright.async_api import async_playwright
from langchain_community.agent_toolkits.playwright.toolkit import PlayWrightBrowserToolkit
from dotenv import load_dotenv
import os
from langchain_core.tools import tool, Tool
from langchain_community.agent_toolkits import FileManagementToolkit
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_mcp_adapters.client import MultiServerMCPClient

import logging
import warnings

# Suppress schema conversion warnings
warnings.filterwarnings("ignore", message="Key.*is not supported in schema")
logging.getLogger("langchain_mcp").setLevel(logging.ERROR)

load_dotenv(override=True)

async def playwright_tools():
    playwright = await async_playwright().start()
    browser = await playwright.chromium.launch(headless=True)  # Changed to headless
    toolkit = PlayWrightBrowserToolkit.from_browser(async_browser=browser)
    return toolkit.get_tools(), browser, playwright


def get_file_tools():
    toolkit = FileManagementToolkit(root_dir="sandbox")
    return toolkit.get_tools()


@tool  
def python_repl(code: str) -> str:
    """Execute Python code and return the result. Use this to perform calculations, data processing, or run Python code requested by the user."""
    try:
        from io import StringIO
        import sys
        
        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()
        
        # Execute code
        exec(code, {"__builtins__": __builtins__})
        
        # Get output
        output = sys.stdout.getvalue()
        sys.stdout = old_stdout
        
        return output if output else "Code executed successfully with no output."
    except Exception as e:
        return f"Error: {str(e)}"


async def get_mcp_tools():
    """Load Playwright MCP tools using npx - no authentication required."""
    try:
        # Configure MCP client with Playwright server
        client = MultiServerMCPClient({
            "playwright": {
                "command": "npx",
                "args": ["@playwright/mcp@latest"],
                "transport": "stdio"
            }
        })
        
        # Load tools from Playwright MCP server
        tools = await client.get_tools()
        print(f"✓ Loaded {len(tools)} Playwright MCP tools")
        return tools
        
    except Exception as e:
        print(f"⚠️  Warning: Could not load Playwright MCP tools: {e}")
        print("    MCP features will not be available.")
        return []


async def other_tools():
    file_tools = get_file_tools()
    
    # DuckDuckGo Search with fresh results - No API key required!
    @tool
    async def search(query: str) -> str:
        """Search the web for current information, news, facts, or any online content. Returns the top 5 most recent and relevant results with titles, descriptions, and source URLs. Use specific keywords for best results (e.g., 'Call of Duty Black Ops 6 2025' instead of just 'Call of Duty')."""
        try:
            from langchain_community.tools import DuckDuckGoSearchResults
            from langchain_community.utilities import DuckDuckGoSearchAPIWrapper
            import asyncio
            
            # Run the synchronous search in an executor
            def do_search():
                # Use news backend for recent articles and better results
                wrapper = DuckDuckGoSearchAPIWrapper(region="wt-wt", max_results=5)
                search_tool = DuckDuckGoSearchResults(api_wrapper=wrapper, output_format="list", backend="news")
                
                results = search_tool.invoke(query)
                
                if not results or len(results) == 0:
                    return "No results found. Try different keywords or be more specific."
                
                # Format results nicely
                formatted = [f"🔍 Search results for: '{query}'\n"]
                for i, r in enumerate(results, 1):
                    title = r.get('title', 'No title')
                    snippet = r.get('snippet', r.get('body', 'No description'))
                    link = r.get('link', r.get('href', 'No URL'))
                    source = r.get('source', '')
                    date = r.get('date', '')
                    
                    formatted.append(f"\n{i}. {title}")
                    if source:
                        formatted.append(f"   📰 {source}" + (f" - {date}" if date else ""))
                    formatted.append(f"   {snippet}")
                    formatted.append(f"   🔗 {link}")
                
                return "\n".join(formatted)
            
            result = await asyncio.get_event_loop().run_in_executor(None, do_search)
            return result
        except Exception as e:
            return f"Search failed: {str(e)}. Make sure duckduckgo-search is installed."
    
    # Load Playwright MCP tools (no authentication required)
    mcp_tools = await get_mcp_tools()
    
    print("✓ Loaded DuckDuckGo search (no API key needed)")
    
    return file_tools + [search, python_repl] + mcp_tools

