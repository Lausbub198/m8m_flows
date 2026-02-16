#!/bin/bash
# n8n MCP Server Helper
# Usage: ./n8n_mcp.sh <method> <params_json>
# Example: ./n8n_mcp.sh tools/list '{}'
# Example: ./n8n_mcp.sh tools/call '{"name":"list_workflows","arguments":{}}'

N8N_MCP_URL="https://sherpatrace.app.n8n.cloud/mcp-server/http"
N8N_MCP_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJjMDQ5YmI2NS01OWM2LTRmZTMtYmE4Zi04MjY0MDRmYzcwN2IiLCJpc3MiOiJuOG4iLCJhdWQiOiJtY3Atc2VydmVyLWFwaSIsImp0aSI6ImZiNGZjMGQ5LTJiN2EtNGUwNC05ZWEzLWU5ZmMwOWEyM2NjMiIsImlhdCI6MTc3MDkyMzYzOX0.a0fzOIhJR7Uu46zIcSXwSzzcbL7pCREiBJPe9IhLyls"

METHOD="${1:-tools/list}"
PARAMS="${2:-{}}"
ID="${3:-1}"

curl -s -X POST "$N8N_MCP_URL" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "Authorization: Bearer $N8N_MCP_TOKEN" \
  -d "{\"jsonrpc\":\"2.0\",\"id\":$ID,\"method\":\"$METHOD\",\"params\":$PARAMS}" \
  2>/dev/null | grep "^data:" | sed 's/^data: //' | python3 -m json.tool 2>/dev/null
