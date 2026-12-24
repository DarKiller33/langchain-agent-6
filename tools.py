import ast
import operator as op
import wikipedia
from ddgs import DDGS
from langchain_core.tools import tool

# Safe math operators for precise calculation
OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.USub: op.neg,
}

def _eval_expr(node):
    if isinstance(node, ast.Num):  # Python <3.8
        return node.n
    elif isinstance(node, ast.Constant):  # Python 3.8+
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numbers are allowed.")
    elif isinstance(node, ast.BinOp):
        return OPERATORS[type(node.op)](_eval_expr(node.left), _eval_expr(node.right))
    elif isinstance(node, ast.UnaryOp):
        return OPERATORS[type(node.op)](_eval_expr(node.operand))
    else:
        raise ValueError("Unsupported mathematical operation.")

@tool
def precise_calculator(expression: str) -> str:
    """
    Evaluates a mathematical arithmetic expression accurately.
    Use this tool whenever you need to compute exact numbers, percentages, multiplications,
    divisions, or powers that an LLM might miscalculate.
    Input must be a valid math string like '48291 * 7392' or '(1500 / 3.5) + 42'.
    """
    try:
        cleaned_expr = expression.replace(",", "").strip()
        node = ast.parse(cleaned_expr, mode="eval").body
        result = _eval_expr(node)
        return f"Calculation Result: {result}"
    except ZeroDivisionError:
        return "Tool Error: Division by zero is undefined. Inform the user gracefully."
    except Exception as e:
        return f"Tool Error: Could not evaluate '{expression}'. Reason: {str(e)}"

@tool
def web_search(query: str) -> str:
    """
    Searches external sources (Web & Wikipedia) for factual information, statistics,
    populations, biographies, and current knowledge.
    Use this tool whenever the answer requires external factual data.
    """
    if not query or not query.strip():
        return "Tool Error: Search query cannot be empty."

    # 1. Try live web search via DDGS
    try:
        results = DDGS().text(query, max_results=3)
        if results:
            formatted = [
                f"{idx}. {r.get('title')}: {r.get('body')} (Source: {r.get('href')})"
                for idx, r in enumerate(results, 1)
            ]
            return "\n".join(formatted)
    except Exception:
        pass  # Fall back to Wikipedia if DDGS is rate-limited

    # 2. Reliable fallback via Wikipedia API
    try:
        search_titles = wikipedia.search(query, results=2)
        if not search_titles:
            return f"Search Notice: No information found for '{query}'."
        
        summaries = []
        for title in search_titles:
            try:
                summary = wikipedia.summary(title, sentences=3, auto_suggest=False)
                summaries.append(f"- {title}: {summary}")
            except wikipedia.DisambiguationError as e:
                summary = wikipedia.summary(e.options[0], sentences=3, auto_suggest=False)
                summaries.append(f"- {e.options[0]}: {summary}")
            except Exception:
                continue
                
        if summaries:
            return "\n".join(summaries)
        return f"Search Notice: No readable articles found for '{query}'."
    except Exception as e:
        return f"Tool Error: Search failed due to a network issue ({str(e)}). Handle this gracefully."

# Quick standalone test (Requirement Step 1)
if __name__ == "__main__":
    print("--- Testing Calculator ---")
    print(precise_calculator.invoke({"expression": "987654 * 123456"}))
    print(precise_calculator.invoke({"expression": "100 / 0"}))
    
    print("\n--- Testing Web Search ---")
    print(web_search.invoke({"query": "Tokyo population"}))
