
import os
import json
import argparse
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


# ==========================================
# 1. ENVIRONMENT CONFIGURATION
# ==========================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"
MAX_TOOL_ROUNDS = 5

print("Gemini client connected successfully!")


# ==========================================
# 2. SAMPLE ORDER DATABASE
# ==========================================

orders = {
    "A123": {
        "status": "Shipped",
        "delivery_date": "December 16"
    },
    "B456": {
        "status": "Processing",
        "delivery_date": "December 19"
    },
    "C789": {
        "status": "Delivered",
        "delivery_date": "December 12"
    },
    "D101": {
        "status": "Out for Delivery",
        "delivery_date": "December 14"
    },
    "E202": {
        "status": "Cancelled",
        "delivery_date": "Not applicable"
    },
    "F303": {
        "status": "Packed",
        "delivery_date": "December 20"
    }
}


# ==========================================
# 3. TOOL 1: ORDER STATUS LOOKUP
# ==========================================

def lookup_order_status(order_id: str) -> dict:
    """Look up the current shipping status of an order."""

    order = orders.get(order_id)

    if order:
        return {
            "found": True,
            "order_id": order_id,
            "status": order["status"],
            "delivery_date": order["delivery_date"]
        }

    return {
        "found": False,
        "order_id": order_id,
        "message": "Order not found"
    }


# ==========================================
# 4. TOOL 2: TICKET CLASSIFICATION
# ==========================================

def classify_ticket_category(text: str) -> dict:
    """Classify a support ticket using keyword rules."""

    text = text.lower()

    billing_keywords = [
        "payment",
        "charged",
        "billing",
        "price",
        "deducted",
        "transaction",
        "invoice",
        "refund"
    ]

    shipping_keywords = [
        "delivery",
        "delivered",
        "shipping",
        "shipped",
        "tracking",
        "arrived",
        "processing",
        "parcel"
    ]

    bug_keywords = [
        "crash",
        "error",
        "bug",
        "not working",
        "login",
        "log in",
        "unable to access",
        "application",
        "technical issue"
    ]

    return_keywords = [
        "damaged",
        "defective",
        "broken",
        "return request",
        "received a damaged",
        "product arrived damaged"
    ]

    # Damaged or defective product return requests
    # are classified as "other" in this four-category system.
    if any(word in text for word in return_keywords):
        category = "other"

    elif any(word in text for word in billing_keywords):
        category = "billing"

    elif any(word in text for word in shipping_keywords):
        category = "shipping"

    elif any(word in text for word in bug_keywords):
        category = "bug"

    else:
        category = "other"

    return {
        "category": category,
        "method": "keyword-based classification"
    }


# ==========================================
# 5. TOOL 3: REFUND ELIGIBILITY
# ==========================================

def check_refund_eligibility(order_id: str) -> dict:
    """Check refund eligibility using demonstration rules."""

    order = orders.get(order_id)

    if not order:
        return {
            "eligible": False,
            "order_id": order_id,
            "reason": "Order not found. Eligibility cannot be verified."
        }

    if order["status"] == "Cancelled":
        return {
            "eligible": True,
            "order_id": order_id,
            "reason": (
                "Order is cancelled. "
                "Refund processing can be reviewed."
            )
        }

    if order["status"] == "Delivered":
        return {
            "eligible": True,
            "order_id": order_id,
            "reason": (
                "Delivered order can be reviewed "
                "for a return or refund."
            )
        }

    return {
        "eligible": False,
        "order_id": order_id,
        "reason": (
            f"Order is currently {order['status']}. "
            "It is not eligible under the demo refund rules."
        )
    }


# ==========================================
# 6. DEFINE TOOL SCHEMAS
# ==========================================

lookup_declaration = types.FunctionDeclaration(
    name="lookup_order_status",
    description=(
        "Look up the current shipping status and delivery date "
        "of an order using its order ID."
    ),
    parameters_json_schema={
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The customer's order ID."
            }
        },
        "required": ["order_id"]
    }
)


classify_declaration = types.FunctionDeclaration(
    name="classify_ticket_category",
    description=(
        "Classify the complete support ticket text into billing, "
        "shipping, bug, or other. Use this for every ticket. "
        "Damaged or defective product return requests belong to other."
    ),
    parameters_json_schema={
        "type": "object",
        "properties": {
            "text": {
                "type": "string",
                "description": "The subject and body of the support ticket."
            }
        },
        "required": ["text"]
    }
)


refund_declaration = types.FunctionDeclaration(
    name="check_refund_eligibility",
    description=(
        "Check whether an order is eligible for a refund. "
        "Always use this tool when a customer requests a refund "
        "or return and provides an order ID."
    ),
    parameters_json_schema={
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The customer's order ID."
            }
        },
        "required": ["order_id"]
    }
)


# ==========================================
# 7. REGISTER ALL TOOLS
# ==========================================

agent_tools = types.Tool(
    function_declarations=[
        lookup_declaration,
        classify_declaration,
        refund_declaration
    ]
)

available_functions = {
    "lookup_order_status": lookup_order_status,
    "classify_ticket_category": classify_ticket_category,
    "check_refund_eligibility": check_refund_eligibility
}

print("Three agent tools registered successfully!")


# ==========================================
# 8. AGENT SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = """
You are TicketPilot, an AI customer support triage agent.

Your job is to read customer support tickets, gather relevant
information using tools, classify the ticket, and draft a short
customer reply.

FOLLOW THESE RULES:

1. Always call classify_ticket_category for every ticket.

2. For shipping, delivery, tracking or order-status problems,
   call lookup_order_status if an order ID is available.

3. For refund or return requests, ALWAYS call
   check_refund_eligibility if an order ID is available.

4. For refund requests involving an order, call both
   lookup_order_status and check_refund_eligibility before replying.

5. Use only the information returned by the tools.

6. Never invent order details or claim that a refund was processed.

7. If an order is not found, mention that its details could not
   be verified.

8. Do not call irrelevant tools.

9. Give a short, polite and helpful customer reply.

10. Classify damaged or defective product return requests as "other"
    because the available categories are billing, shipping, bug and other.

11. Refund eligibility means the request can be reviewed.
    It does not mean the refund is approved or processed.

12. Never promise that a refund will be processed.

13. Never invent company policies, warranty periods, return windows,
    prices, or other information not provided in the ticket or tool results.
    If the information is unavailable, say that the support team can confirm it.

Your final response must use this format:

Suggested Category: [billing, shipping, bug, or other]

Tools Used: [list the tools used]

Draft Reply:
[short customer-facing reply]
"""


# ==========================================
# 9. EXECUTE REQUESTED TOOL
# ==========================================

def execute_tool(function_name, arguments):
    """Execute the Python function requested by Gemini."""

    function = available_functions.get(function_name)

    if not function:
        return {"error": "Unknown tool requested"}

    try:
        return function(**arguments)

    except Exception as error:
        return {"error": str(error)}


# ==========================================
# 10. MULTI-ROUND TOOL-CALLING LOOP
# ==========================================

def run_agent(ticket, max_rounds=MAX_TOOL_ROUNDS):
    """Continue tool calling until Gemini gives a final response."""

    ticket_text = f"""
Ticket ID: {ticket['ticket_id']}
Subject: {ticket['subject']}
Body: {ticket['body']}
Customer Email: {ticket['customer_email']}
Order ID: {ticket.get('order_id') or 'Not provided'}
"""

    history = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=ticket_text)]
        )
    ]

    tools_called = []

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=[agent_tools],
        temperature=0
    )

    for round_number in range(1, max_rounds + 1):

        print(f"\n--- AGENT ROUND {round_number} ---")

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=history,
            config=config
        )

        if not response.candidates:
            return {
                "reply": "No response received from Gemini.",
                "tools_called": tools_called,
                "safety_cap_reached": False
            }

        model_content = response.candidates[0].content

        # Add Gemini's response to conversation history.
        history.append(model_content)

        function_calls = [
            part.function_call
            for part in model_content.parts
            if part.function_call is not None
        ]

        # No function calls means Gemini has finished.
        if not function_calls:

            return {
                "reply": response.text or "No final reply generated.",
                "tools_called": tools_called,
                "safety_cap_reached": False
            }

        function_response_parts = []

        for function_call in function_calls:

            function_name = function_call.name
            arguments = dict(function_call.args or {})

            print("\nTool called:", function_name)
            print("Arguments:", arguments)

            result = execute_tool(function_name, arguments)

            print("Tool result:", result)

            tools_called.append(function_name)

            function_response_parts.append(
                types.Part.from_function_response(
                    name=function_name,
                    response={"result": result}
                )
            )

        # Send the tool results back to Gemini.
        history.append(
            types.Content(
                role="user",
                parts=function_response_parts
            )
        )

    # Safety cap reached.
    print(
        f"\nWARNING: Safety cap reached. "
        f"Agent stopped after {max_rounds} tool-call rounds."
    )

    return {
        "reply": (
            "The agent reached its maximum tool-call limit. "
            "Manual review is required."
        ),
        "tools_called": tools_called,
        "safety_cap_reached": True
    }


# ==========================================
# 11. LOAD TICKETS FROM JSON
# ==========================================

def load_tickets():

    file_path = Path(__file__).parent / "tickets.json"

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


# ==========================================
# 12. PROCESS ALL SUPPORT TICKETS
# ==========================================

def process_all_tickets():

    tickets = load_tickets()

    print("\n====================================")
    print("       TICKETPILOT TRIAGE AGENT")
    print("====================================")

    for ticket in tickets:

        print("\n\n====================================")
        print("Ticket ID:", ticket["ticket_id"])
        print("Subject:", ticket["subject"])
        print("====================================")

        result = run_agent(ticket)

        print("\n--------- FINAL TRIAGE RESULT ---------")

        print("Ticket:", ticket["ticket_id"])
        print("Tools called:", result["tools_called"])
        print("Safety cap reached:", result["safety_cap_reached"])

        print("\nDraft and category:")
        print(result["reply"])

        print("---------------------------------------")


# ==========================================
# 13. SAFETY CAP TEST
# ==========================================

def run_safety_cap_test():

    print("\nRunning safety cap test...")

    # Simulate a model that continuously requests a tool.
    class FakeFunctionCall:
        name = "classify_ticket_category"
        args = {"text": "Test ticket"}

    class FakePart:
        function_call = FakeFunctionCall()

    class FakeContent:
        parts = [FakePart()]

    class FakeCandidate:
        content = FakeContent()

    class FakeResponse:
        candidates = [FakeCandidate()]

    class FakeModels:

        @staticmethod
        def generate_content(**kwargs):
            return FakeResponse()

    class FakeClient:
        models = FakeModels()

    global client
    original_client = client

    try:

        client = FakeClient()

        test_ticket = {
            "ticket_id": "TEST001",
            "subject": "Confusing test ticket",
            "body": "Please check everything.",
            "customer_email": "test@example.com",
            "order_id": None
        }

        result = run_agent(test_ticket, max_rounds=2)

        assert result["safety_cap_reached"] is True

        print("\nSUCCESS: Safety cap test passed!")
        print("Agent stopped after the configured maximum rounds.")

    finally:
        client = original_client


# ==========================================
# 14. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--test-safety-cap",
        action="store_true"
    )

    args = parser.parse_args()

    try:

        if args.test_safety_cap:
            run_safety_cap_test()

        else:
            process_all_tickets()

    except Exception as error:

        print("\nAn error occurred:")
        print(type(error).__name__)
        print(error)

    finally:

        client.close()
        print("\nGemini client closed.")
