import argparse
import asyncio
import shutil
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PDF = REPO_ROOT / "examples" / "markitdown-mcp-test.pdf"
DEFAULT_MARKDOWN = REPO_ROOT / "examples" / "markitdown-mcp-test.md"


async def verify(server: str, pdf: Path, markdown_output: Path) -> None:
    params = StdioServerParameters(command=server, args=[])
    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            init = await session.initialize()
            tools = await session.list_tools()
            tool_names = [tool.name for tool in tools.tools]
            print(f"SERVER_NAME={init.serverInfo.name}")
            print(f"SERVER_VERSION={init.serverInfo.version}")
            print(f"TOOLS={','.join(tool_names)}")
            if "convert_to_markdown" not in tool_names:
                raise RuntimeError("convert_to_markdown was not advertised")

            result = await session.call_tool(
                "convert_to_markdown", {"uri": pdf.resolve().as_uri()}
            )
            if result.isError:
                raise RuntimeError(f"MCP conversion failed: {result.content!r}")

            markdown_parts = [
                item.text for item in result.content if getattr(item, "type", None) == "text"
            ]
            markdown = "\n".join(markdown_parts).rstrip() + "\n"
            if "MARKITDOWN_MCP_PDF_OK" not in markdown:
                raise RuntimeError("Verification token missing from converted Markdown")
            markdown_output.parent.mkdir(parents=True, exist_ok=True)
            markdown_output.write_text(markdown, encoding="utf-8")
            print(f"MARKDOWN={markdown_output}")
            print(f"CHARACTERS={len(markdown)}")
            print("TOKEN_FOUND=true")


def parse_args() -> argparse.Namespace:
    default_server = shutil.which("markitdown-mcp") or "markitdown-mcp"
    parser = argparse.ArgumentParser(description="Verify the MarkItDown MCP server")
    parser.add_argument("--server", default=default_server, help="MCP server executable")
    parser.add_argument("--pdf", type=Path, default=DEFAULT_PDF, help="PDF to convert")
    parser.add_argument(
        "--output", type=Path, default=DEFAULT_MARKDOWN, help="Markdown output path"
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    asyncio.run(verify(args.server, args.pdf, args.output))
