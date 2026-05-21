import google.generativeai as genai
import os, json
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

MCP_URL = os.environ.get("MCP_SERVER_URL", "http://localhost:8003/mcp")

genai.configure(api_key=os.environ["GEMINI_API_KEY"])

def convert_to_gemini_schema(schema: dict) -> dict:
    ALLOWED_KEYS = {
        "type", "description", "properties", "required",
        "items", "enum", "format", "nullable"
    }

    if isinstance(schema, dict):
        cleaned = {k: v for k, v in schema.items() if k in ALLOWED_KEYS}

        if "type" in cleaned and isinstance(cleaned["type"], str):
            cleaned["type"] = cleaned["type"].upper()

        # FIX: properties values are {prop_name: prop_schema} dicts,
        # so iterate over each property and clean its schema individually.
        if "properties" in cleaned and isinstance(cleaned["properties"], dict):
            cleaned["properties"] = {
                prop_name: convert_to_gemini_schema(prop_schema)
                for prop_name, prop_schema in cleaned["properties"].items()
            }

        # items is a single schema object, so recurse normally.
        if "items" in cleaned:
            cleaned["items"] = convert_to_gemini_schema(cleaned["items"])

        # Safety: remove 'required' if it references properties not in 'properties'
        if "required" in cleaned:
            defined = set(cleaned.get("properties", {}).keys())
            cleaned["required"] = [r for r in cleaned["required"] if r in defined]
            if not cleaned["required"]:
                del cleaned["required"]

        return cleaned

    elif isinstance(schema, list):
        return [convert_to_gemini_schema(item) for item in schema]

    return schema

async def process_it_task(user_input: str) -> str:
    async with streamablehttp_client(MCP_URL) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # MCPツールを取得してフォーマットを変換
            mcp_tools = await session.list_tools()
            gemini_tools = []
            
            for t in mcp_tools.tools:
                # Use the whitelist converter to strip ALL unsupported MCP fields
                safe_parameters = convert_to_gemini_schema(t.inputSchema)
                
                gemini_tools.append(
                    genai.protos.Tool(function_declarations=[
                        genai.protos.FunctionDeclaration(
                            name=t.name,
                            description=t.description,
                            parameters=safe_parameters 
                        )
                    ])
                )

            model = genai.GenerativeModel(
                model_name="gemini-2.5-flash",
                tools=gemini_tools,
                system_instruction = (
                    "あなたはIT機器管理アシスタントです。機器の照会と割り当て業務のみを担当します。"
                    "必要に応じてツールを呼び出して従業員情報を取得できますが、機器の割り当てが主な職務です。"
                )
            )

            chat = model.start_chat()
            response = chat.send_message(user_input)

            # ツール呼び出しループの処理
            for _ in range(5):  # 無限ループを防ぐため、最大5回のツール呼び出し
                part = response.candidates[0].content.parts[0]
                if not hasattr(part, "function_call"):
                    break

                fc = part.function_call
                if not fc or not fc.name:
                    break
                
                # Safely parse arguments to prevent errors on tools with no parameters
                args_dict = dict(fc.args) if fc.args else {}
                tool_result = await session.call_tool(fc.name, args_dict)

                # Extract text safely from MCP tool result
                result_text = "\n".join(item.text for item in tool_result.content if hasattr(item, "text")) if tool_result.content else "No result"

                response = chat.send_message(
                    genai.protos.Part(
                        function_response=genai.protos.FunctionResponse(
                            name=fc.name,
                            response={"result": result_text}
                        )
                    )
                )

            return response.text