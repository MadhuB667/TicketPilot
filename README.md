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

## Acknowledgement

This project was developed as part of Week 1 of the AI Engineer Internship at **SkillMe**.

---

**Project:** TicketPilot – Support Order Assistant  
**Developer:** Madhavi Praneetha Bhagavathi