
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Debug settings
DEBUG_RAW_RESPONSE = True


# ==========================================
# 1. ENVIRONMENT CONFIGURATION
# ==========================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)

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
# 3. PYTHON TOOL FUNCTION
# ==========================================

def lookup_order_status(order_id: str) -> dict:
    """Look up the current shipping status of an order by its ID."""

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
# 4. DEFINE TOOL SCHEMA
# ==========================================

function_declaration = types.FunctionDeclaration(
    name="lookup_order_status",

    description=(
        "Look up the current shipping status "
        "of an order by its ID."
    ),

    parameters_json_schema={
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The customer's order ID"
            }
        },
        "required": ["order_id"]
    }
)


# ==========================================
# 5. REGISTER TOOL
# ==========================================

order_tool = types.Tool(
    function_declarations=[function_declaration]
)

print("\nOrder lookup tool registered successfully!")


# ==========================================
# 6. CONFIGURE GEMINI
# ==========================================

config = types.GenerateContentConfig(
    tools=[order_tool],
    temperature=0,
    tool_config=types.ToolConfig(
        function_calling_config=types.FunctionCallingConfig(
            mode="ANY"
        )
    )
)

print("Gemini configured with order lookup tool!")


# ==========================================
# 7. SEND REQUEST TO GEMINI
# ==========================================

user_prompt = "What's the status of order XYZ999?"

try:

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=user_prompt,
        config=config
    )

    if DEBUG_RAW_RESPONSE:
        print("\n--- RAW GEMINI RESPONSE ---")
        print(response.model_dump_json(indent=2))


    # ==========================================
    # 8. EXTRACT FUNCTION CALL
    # ==========================================

    function_calls = response.function_calls

    print("\n--- FUNCTION CALL DETAILS ---")

    if function_calls:

        user_prompt_content = types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_prompt)]
        )

        function_call_content = response.candidates[0].content

        function_response_parts = []

        for function_call in function_calls:

            print("Function name:", function_call.name)
            print("Arguments:", function_call.args)

            if function_call.name == "lookup_order_status":

                # Execute the Python function
                result = lookup_order_status(**function_call.args)

                print("\n--- PYTHON FUNCTION RESULT ---")
                print(result)

                # Prepare function response for Gemini
                function_response_part = types.Part.from_function_response(
                    name=function_call.name,
                    response={"result": result}
                )

                function_response_parts.append(function_response_part)

        # Send Python's result back to Gemini
        function_response_content = types.Content(
            role="user",
            parts=function_response_parts
        )

        final_response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                user_prompt_content,
                function_call_content,
                function_response_content
            ],
            config=types.GenerateContentConfig(
                temperature=0
            )
        )

        print("\n--- FINAL GEMINI RESPONSE ---")
        print(final_response.text)

    else:
        print("No function call received.")


except Exception as e:

    print("\nAn API error occurred:")
    print(type(e).__name__)
    print(e)


finally:

    client.close()
    print("\nGemini client closed.")
