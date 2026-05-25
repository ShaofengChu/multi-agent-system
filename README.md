# Multi-Agent System (HR & IT)

This repository implements a multi-agent orchestration system using **Google Gemini** and the **Model Context Protocol (MCP)**. It demonstrates how specialized agents can interact with a centralized tool server to perform business operations like retrieving employee data and managing IT equipment.

## Architecture

The system consists of three primary components:

1.  **MCP Tool Server (`/mcp_server`)**: A `FastMCP` server that exposes tools for data retrieval and state modification (e.g., assigning laptops).
2.  **HR Agent (`/hr_agent`)**: A specialized Gemini-powered agent focused on employee information and onboarding. It is instructed to delegate hardware tasks to IT.
3.  **IT Agent (`/it_agent`)**: A specialized Gemini-powered agent focused on equipment management and assignment.

## Key Features

-   **Decoupled Tools**: Logic for data access is handled by the MCP server, making it reusable across different agents.
-   **Schema Translation**: Includes utility functions to convert MCP `inputSchema` (JSON Schema) into Gemini-compatible function declarations.
-   **Autonomous Tool Execution**: Agents can autonomously call tools in a loop (up to 5 iterations) to resolve complex queries.
-   **Persona-Based Routing**: System instructions ensure agents stay within their functional domain.

## Prerequisites

- Python 3.10 or higher
- A Google Gemini API Key

## Configuration

Set the following environment variables before running the services:

| Variable | Description |
| :--- | :--- |
| `GEMINI_API_KEY` | Your API key for Google Generative AI. |
| `MCP_SERVER_URL` | The URL where the MCP server is hosted (default: `http://localhost:8003/mcp`). |
| `PORT` | Port for the MCP server (defaults to `8080`). |

## Getting Started

1.  **Start the MCP Server**:
    ```bash
    python mcp_server/main.py
    ```

2.  **Integrate Agents**:
    The agents export asynchronous functions (`process_hr_task` and `process_it_task`) that can be integrated into your application or CLI.

## Project Structure

```text
multi-agent-system/
├── hr_agent/
│   └── agent.py       # HR Agent implementation & tool-calling loop
├── it_agent/
│   └── agent.py       # IT Agent implementation & tool-calling loop
└── mcp_server/
    ├── main.py        # FastMCP server definition and tool logic
    └── data.py        # Mock database for employees and laptops
```

## Tooling

The following tools are available via the MCP server:
- `get_employee_info`: Retrieve name, department, and hire date.
- `get_available_laptops`: List hardware with "available" status.
- `assign_equipment`: Link a specific laptop to an employee ID.