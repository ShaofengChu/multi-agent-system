PROJECT_ID=$(gcloud config get-value project)
REGION="asia-northeast1"

echo "▶ 1/3 deploy MCP Server..."
gcloud run deploy mcp-server \
  --source ./mcp_server \
  --region $REGION \
  --allow-unauthenticated \
  --port 8080 --quiet

MCP_URL=$(gcloud run services describe mcp-server \
  --region $REGION --format 'value(status.url)')
echo "   MCP URL: $MCP_URL"

echo "▶ 2/3 deploy HR Agent..."
gcloud run deploy hr-agent \
  --source ./hr_agent \
  --region $REGION \
  --allow-unauthenticated \
  --set-env-vars "MCP_SERVER_URL=${MCP_URL}/mcp,GEMINI_API_KEY=$GEMINI_API_KEY" \
  --port 8080 --quiet

HR_URL=$(gcloud run services describe hr-agent \
  --region $REGION --format 'value(status.url)')

echo "▶ 3/3 deploy IT Agent..."
gcloud run deploy it-agent \
  --source ./it_agent \
  --region $REGION \
  --allow-unauthenticated \
  --set-env-vars "MCP_SERVER_URL=${MCP_URL}/mcp,GEMINI_API_KEY=$GEMINI_API_KEY" \
  --port 8080 --quiet

IT_URL=$(gcloud run services describe it-agent \
  --region $REGION --format 'value(status.url)')

echo ""
echo "✅ deploy completed!"