# TicketPilot – Support Order Assistant

A beginner-friendly AI-powered order support assistant built using Python and Google's Gemini API. TicketPilot demonstrates how an LLM can use Python functions through tool calling to retrieve information and generate accurate, context-aware responses.

## Project Overview

TicketPilot allows users to ask questions about their orders using natural language. Instead of generating an answer based on assumptions, Gemini identifies when it needs order information and requests a Python function to retrieve the relevant details.

The Python application executes the function, returns the result to Gemini, and Gemini generates a natural-language response.

## Features

- Gemini API integration using the Google Gen AI Python SDK.
- Custom Python function for order status lookup.
- Function declaration using a JSON schema.
- LLM-powered tool selection and argument generation.
- Python function execution and tool response handling.
- Natural-language responses based on retrieved data.
- Handles both existing and unknown order IDs.
- Environment variables for API key security.
- Optional raw Gemini response output for debugging.

## Technology Stack

- **Language:** Python
- **LLM:** Google Gemini API
- **Model:** Gemini 3.5 Flash-Lite
- **SDK:** Google Gen AI Python SDK
- **Environment Management:** python-dotenv

## Project Structure

```text
TicketPilot/
│
├── main.py
├── requirements.txt
├── tickets.json       # Sample customer support tickets for Week 2
├── .env
├── .gitignore
└── README.md
```

The `.env` file contains the API key and must never be committed to GitHub.

## How It Works

1. The user asks a question about an order.
2. Gemini receives the request and decides whether to call the available tool.
3. Gemini generates a function call with the required order ID.
4. The Python application reads the function name and arguments.
5. The `lookup_order_status()` function searches the sample order database.
6. Python sends the function result back to Gemini.
7. Gemini generates the final response using the returned information.

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/MadhuB667/TicketPilot.git
cd TicketPilot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Get your API key from [Google AI Studio](https://aistudio.google.com/).

Never share or commit your actual API key.

### 5. Run the application

```bash
python main.py
```

## Sample Tests

### Test 1: Existing Order

**Input:**

```text
What's the status of order A123?
```

**Tool Result:**

```python
{
    "found": True,
    "order_id": "A123",
    "status": "Shipped",
    "delivery_date": "December 16"
}
```

**Expected Response:**

```text
Order A123 has been shipped and is scheduled
to be delivered on December 16.
```

### Test 2: Unknown Order

**Input:**

```text
What's the status of order XYZ999?
```

**Tool Result:**

```python
{
    "found": False,
    "order_id": "XYZ999",
    "message": "Order not found"
}
```

**Expected Response:**

```text
I'm sorry, but I couldn't find an order with
the ID "XYZ999". Please double-check the
order number and try again.
```

## What Is Tool Calling?

Tool calling is a capability that allows a Large Language Model (LLM) to request the execution of an external function.

The model does not directly execute the Python function. Instead, it identifies the appropriate tool, provides the required arguments, and allows the application to execute the function.

The application then sends the function result back to the model, which uses that information to generate its final response.

## Learning Outcomes

Through this project, I learned:

- How to integrate an LLM API with Python.
- How to define and register function-calling tools.
- How to read function calls and their arguments.
- How to execute Python functions requested by an LLM.
- How to return tool results to an LLM.
- How to build a basic tool-calling workflow.


## Week 2 – Multi-Tool Triage Agent

In Week 2, I extended TicketPilot to handle customer support tickets. Instead of only checking order status, the agent can now identify the type of issue, check order details, and check refund eligibility before preparing a reply.

### Tools Added

- **classify_ticket_category(text):** Classifies a ticket into billing, shipping, bug, or other using keyword-based rules.
- **lookup_order_status(order_id):** Checks the current status of an order. This function was carried forward from Week 1.
- **check_refund_eligibility(order_id):** Checks whether an order is eligible for a refund review based on the sample order data and demo rules.

### How It Works

1. The agent reads customer tickets from `tickets.json`.
2. It classifies each ticket based on the issue mentioned.
3. Depending on the ticket, it calls the required tools to get more information.
4. The tool results are sent back to Gemini.
5. Gemini uses the results to prepare a reply for the customer.

The agent can call more than one tool for a ticket when required. For example, a refund request may need both the order status and refund eligibility checks.

### Safety Limit

A maximum of five tool-call rounds is allowed for each ticket. If the agent reaches this limit, it displays a warning and stops instead of continuing indefinitely.

### Testing

I tested the agent using 10 sample tickets covering billing issues, delivery problems, refund requests, application errors, login problems, and general enquiries.

I also tested the safety limit separately and made changes to the classification rules and system prompt after reviewing some incorrect outputs.

### Running the Project

To process all sample tickets:

```bash
python main.py
```

To test the safety limit:

```bash
python main.py --test-safety-cap
```

**Note:** The tickets and order details are sample data. Refund eligibility is checked using simple demo rules and does not represent an actual company's refund policy.

## Week 3 – RAG for Policy-Grounded Replies

In Week 3, I added a policy search feature to TicketPilot so that the agent can refer to policy documents before replying to customer queries.

### What I Added

- Created five policy documents covering refunds, shipping, returns, escalation, and general support.
- Added text chunking and embeddings using Gemini.
- Stored generated embeddings in a JSON cache so they can be reused.
- Implemented `search_policy_docs()` to find relevant policy information.
- Added policy search as a tool alongside the existing Week 2 tools.
- Updated the agent to include policy file names and chunk IDs in its replies.
- Added retry handling for temporary Gemini API errors.

### Testing

I tested the agent with the sample support tickets and checked whether it retrieved the correct policy information before replying.

I also tested questions about information that was not available in the policy documents. The agent correctly stated that it could not confirm the information instead of making up an answer.

### Running the Week 3 Tests

To test policy search:

```bash
python main.py --test-policy-search
```

To process all sample tickets:

```bash
python main.py
```

**Note:** The policy documents used in this project are sample documents created for testing purposes.

## Acknowledgement

This project was developed as part of Week 1 of the AI Engineer Internship at **SkillMe**.

---

**Project:** TicketPilot – Support Order Assistant  
**Developer:** Madhavi Praneetha Bhagavathi