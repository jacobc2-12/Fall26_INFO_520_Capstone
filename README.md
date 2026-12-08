# Fall26_INFO_520_Capstone
INFO 520 Group Capstone - agentic AI in Google Cloud Platform for campus use cases

Autonomous Multi-Agent Campus Support System on GCP

A student types a campus question into a chat page, for example "I need to move my advising meeting and my laptop cannot connect to campus WiFi." A Coordinator agent splits the request and sends each part to a helper agent over the Agent2Agent (A2A) protocol. Each agent uses tools by MCP servers to do the work. Every part runs as its own service on Google Cloud Run, and all the traffic between parts is HTTPS with Google Identity tokens.

No real student records was used. All student data in this project is fake.

Architecture
Public Zone: the student chat page (sa-ui)
Private Zone (Cloud Run, IAM Authentication): Coordinator agent with its safety check, three helper agents (Advising, IT, Library), and three MCP servers (Calendar, Ticket, Knowledge Base (kb)).
Data: Firstore stores IT tickets. The knowledge base server search IT and Library documents stored with the server.
Model: Every agent calls Gemini (gemini-3.8-flash) through Gemini Enterprise Agent Platform (formerly Vertex AI), using global location. Region=us-central1 was not always offered.

Services
chat-ui - chat page - HTTPS +SSE calls coordinator - service account: sa-ui
coordinator - ADK agent - ADK API (HTTP + SSE) calls helper agents - service account: sa-coordinator
advising-agent - ADK agent - A2A (JSON - RPC) calls calendar-mcp - service account: sa-advising
it-agent - ADK agent - A2A (JSON-RPC) calls ticket-mcp, kb-mcp - service account: sa-it
library-agent - ADK agent - A2A (JSON-RPC) calls kb-mcp - service account: library-agent
calendar-mcp - MCP server - MCP over streamable HTTP - service account: sa-calendar-mcp
ticket-mcp - MCP server - MCP over streamable HTTP - service account: sa-ticket-mcp
kb-mcp - MCP server  MCP over streamable HTTP - service account: sa-kb-mcp

GCP project: info520-capstone-jacob-stevens
Region=us-central1

MCP 
calendar-mcp
ticket-mcp
kb-mcp

Message Format (JSON-RPC2.0)
Both A2A (agent to agent) and MCP (agent to tool) use JSON-RPC2.0. The caller sends a HTTPS POST. The callee replies with Id and either result or error. A2A uses message/send. MCP uses initialize, tools/list and tools/call. 

Security
All services were set in Cloud Run - Services with the appropriate authentication linked to the service account. Only the Student-coordinator (chat page) allows public access. The coordinator, advising-agent, it-agent, library-agent, calendar-mcp, ticket-mcp, and kb-mcp require authentication linked to their service account. 

No account has project-wide invoke rights.

Every *.run.app URL is served over HTTPS, and every URL in the code starts with https://. The tunnel from gcloud run services proxy uses plain HTTP only between Cloud Shell and the local proxy process.

Measurements
Hop-status
<img width="975" height="544" alt="image" src="https://github.com/user-attachments/assets/776a01cb-1d0e-4cfc-9a11-fb422655ad9c" />


Problems solved during build
Problem	- Resolution
* Test requests through gcloud proxy tunnel hung - Sent requests directly to the HTTPS service URL with an identity token
* 401 and 403 responses from private services	- Added Authorization: Bearer token to each call
*Agent Card file held an HTML error page - Downloaded it with a token and replaced the local address with the Cloud Run URL
* “Model not found” errors	Model not offered in Region=us-central1. - Retyped the name and used gemini-3.8-flash through global location
* Container failed to start -	Replaced them with real model ID and service URLs
* Malformed_Function_Call from the agents - HTTPx client factory that adds a fresh ID token to every MCP request
* Chat page showed no reply though curl worked - Normalized line endings in the page's stream reader

GitHub Repository
advising_agent/ 
calendar_mcp/
it_agent/
kb_mcp/
library_agent/
tests/
chat_ui/
ticket_mcp/

Sources
A2A protocol specification - https://a2a-protocol.org/latest/specification/
Model Context Protocol specification - https://modelcontextprotocol.io/specification/2026-07-28 and Streamable HTTP transport - https://modelcontextprotocol.io/specification/2025-06-18/basic/transports
Agent Development Kit: exposing an agent via A2A - https://adk.dev/a2a/quickstart-exposing/
Agent Development Kit: MCP tools deployment - https://adk.dev/tools-custom/mcp-tools/deployment/
Build and deploy a remote MCP server on Cloud Run - https://docs.cloud.google.com/run/docs/tutorials/deploy-remote-mcp-server
Deploy A2A agents to Cloud Run - https://docs.cloud.google.com/run/docs/deploy-a2a-agents
Cloud Run service-to-service authentication - https://docs.cloud.google.com/run/docs/authenticating/service-to-service
Gemini model versions - https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/model-versions
Codelab: Getting Started with MCP, ADK and A2A - https://codelabs.developers.google.com/codelabs/currency-agent

AI Assistance
Claude, Gemini, CoPilot, and Cloud Assist helped draft deploy and test commands, write first versions of the server and agent code, and troubleshoot deployment errors. The team ran, tested and revised all code.

Team
Christine Jacob - Architecture Diagram, Coordinator Agent, Library FAQs, created .txt files for Library documents, helper agents, testing
Kimberly Stevens - Architecture Diagram, GCP setup, budget alerts, service accounts, MCP servers, helper agents, testing, created .txt files for IT documents


