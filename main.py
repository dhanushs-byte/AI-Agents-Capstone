
import ast
import operator
from typing import Any

MAX_ITERATIONS = 8

# --------------------------------------------------
# BUSINESS TOOLS
# --------------------------------------------------

SALES_DATA = {
    "January": 350000,
    "February": 410000,
    "March": 482000,
    "April": 390000,
    "May": 520000,
    "June": 460000,
    "July": 550000,
    "August": 490000,
    "September": 610000,
    "October": 580000,
    "November": 625000,
    "December": 700000,
}


def get_sales(month: str) -> dict:
    """Return sales for a valid month."""

    if not isinstance(month, str):
        raise ValueError("Month must be a string.")

    month = month.strip().title()

    if month not in SALES_DATA:
        raise ValueError(
            f"'{month}' is not a valid month. "
            "Valid: January..December"
        )

    return {
        "month": month,
        "sales": SALES_DATA[month]
    }


def search_kb(query: str) -> dict:
    """Search the mock knowledge base."""

    knowledge = {
        "leave": "Employees receive 12 casual leaves per year.",
        "manager": "The manager is Priya.",
        "working hours": "Working hours are 9 AM to 6 PM."
    }

    query = query.lower()

    for key, value in knowledge.items():
        if key in query:
            return {"result": value}

    return {"result": "No relevant information found."}


# --------------------------------------------------
# SAFE CALCULATOR
# --------------------------------------------------

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}


def evaluate_expression(node):
    if isinstance(node, ast.Constant):
        if type(node.value) not in (int, float):
            raise ValueError("Only numbers are allowed.")
        return node.value

    if isinstance(node, ast.BinOp):
        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported operation.")

        left = evaluate_expression(node.left)
        right = evaluate_expression(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("Exponent is too large.")

        return operation(left, right)

    if isinstance(node, ast.UnaryOp):
        if isinstance(node.op, ast.USub):
            return -evaluate_expression(node.operand)

        if isinstance(node.op, ast.UAdd):
            return evaluate_expression(node.operand)

    raise ValueError("Invalid mathematical expression.")


def calculate(expression: str) -> dict:
    if not isinstance(expression, str):
        raise ValueError("Expression must be a string.")

    tree = ast.parse(expression, mode="eval")
    result = evaluate_expression(tree.body)

    return {"result": result}


# --------------------------------------------------
# APPROVAL-GATED EMAIL TOOL
# --------------------------------------------------

def draft_email(to: str, subject: str, body: str) -> dict:
    return {
        "status": "draft_created",
        "to": to,
        "subject": subject,
        "body": body,
        "message": "Email drafted. Human approval required."
    }


# --------------------------------------------------
# TOOL REGISTRY
# --------------------------------------------------

TOOL_REGISTRY = {
    "get_sales": get_sales,
    "search_kb": search_kb,
    "calculate": calculate,
    "draft_email": draft_email
}


# --------------------------------------------------
# OPENAI TOOL SCHEMAS
# --------------------------------------------------

tool_descriptions = [
    {
        "type": "function",
        "function": {
            "name": "get_sales",
            "description": "Get monthly business sales.",
            "parameters": {
                "type": "object",
                "properties": {
                    "month": {"type": "string"}
                },
                "required": ["month"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_kb",
            "description": "Search company knowledge base.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                },
                "required": ["query"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Calculate a mathematical expression.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string"}
                },
                "required": ["expression"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "draft_email",
            "description": "Create an email draft. Does not send it.",
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {"type": "string"},
                    "subject": {"type": "string"},
                    "body": {"type": "string"}
                },
                "required": ["to", "subject", "body"],
                "additionalProperties": False
            }
        }
    }
]


def execute_tool(name: str, arguments: dict) -> Any:
    """Execute a registered tool."""

    if name not in TOOL_REGISTRY:
        raise ValueError(f"Unknown tool: {name}")

    if not isinstance(arguments, dict):
        raise ValueError("Arguments must be a JSON object.")

    return TOOL_REGISTRY[name](**arguments)
