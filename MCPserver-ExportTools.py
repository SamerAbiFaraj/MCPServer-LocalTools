import json
import os
from pathlib import Path
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types
import ollama

app = Server("local-tools")

# --- TOOLS IMPLEMENTATIONS ---

def search_local_files(query: str, directory: str = ".", extensions: list = None) -> str:
    if extensions is None:
        extensions = [".txt", ".md", ".pdf", ".py", ".js", ".json", ".ts", ".dart"]  # Added common exts
    
    matches = []
    try:
        for path in Path(directory).rglob("*"):
            if path.suffix.lower() not in [e.lower() for e in extensions]:
                continue
            try:
                content = path.read_text(encoding="utf-8", errors="ignore")
                if query.lower() in content.lower() or query.lower() in path.name.lower():
                    preview = content[:300].replace("\n", " ")  # Preview
                    matches.append(f"FILE: {path}\nPREVIEW: {preview}...")
            except Exception:
                continue  # Skip unreadable files
    except Exception as e:
        return f"Error searching directory '{directory}': {e}"
    
    if not matches:
        return f"No files found matching '{query}' in '{directory}'."
    return f"Found {len(matches)} files:\n\n" + "\n---\n".join(matches[:10])  # Limit output

def read_note(filename: str, notes_dir: str = "./notes") -> str:
    path = Path(notes_dir) / filename
    if not path.exists():
        # Fuzzy search
        matches = list(Path(notes_dir).rglob(f"*{filename}*"))
        if not matches:
            return f"No note found '{filename}' in '{notes_dir}'."
        path = matches[0]
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
        return f"NOTE: {path}\nCONTENT:\n{content}"
    except Exception as e:
        return f"Error reading '{path}': {e}"

def list_notes(notes_dir: str = "./notes") -> str:
    p = Path(notes_dir)
    if not p.exists():
        return f"Notes directory '{notes_dir}' does not exist."
    files = sorted(p.rglob("*.md")) + sorted(p.rglob("*.txt"))
    if not files:
        return "No notes found."
    return "Notes:\n" + "\n".join(f"- {f.name}" for f in files[:50])

def summarize_file(filepath: str) -> str:
    try:
        if not Path(filepath).exists():
            return f"File '{filepath}' not found."
        content = Path(filepath).read_text(encoding="utf-8", errors="ignore")[:4000]
        response = ollama.chat(
            model="qwen2.5-coder:7b",
            messages=[
                {"role": "system", "content": "Summarize file content concisely (3-5 sentences, key points only)."},
                {"role": "user", "content": f"Summarize:\n\n{content}"}
            ]
        )
        return response["message"]["content"].strip()
    except Exception as e:
        return f"Error summarizing '{filepath}': {e}"

# --- MCP HANDLERS ---
@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="search_files",
            description="Search local files by content or filename",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search term"},
                    "directory": {"type": "string", "description": "Directory to search (default: current)"}
                },
                "required": ["query"]
            }
        ),
        types.Tool(
            name="read_note",
            description="Read a specific note file by name (fuzzy match)",
            inputSchema={
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "Note filename or partial"},
                    "notes_dir": {"type": "string", "description": "Notes dir (default: ./notes)"}
                },
                "required": ["filename"]
            }
        ),
        types.Tool(
            name="list_notes",
            description="List available notes in directory",
            inputSchema={
                "type": "object",
                "properties": {
                    "notes_dir": {"type": "string", "description": "Notes dir (default: ./notes)"}
                }
            }
        ),
        types.Tool(
            name="summarize_file",
            description="Get AI summary of any local file",
            inputSchema={
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Full file path"}
                },
                "required": ["filepath"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    try:
        if name == "search_files":
            result = search_local_files(arguments["query"], arguments.get("directory", "."))
        elif name == "read_note":
            result = read_note(arguments["filename"], arguments.get("notes_dir", "./notes"))
        elif name == "list_notes":
            result = list_notes(arguments.get("notes_dir", "./notes"))
        elif name == "summarize_file":
            result = summarize_file(arguments["filepath"])
        else:
            result = f"Unknown tool: {name}"
        return [types.TextContent(type="text", text=result)]
    except Exception as e:
        return [types.TextContent(type="text", text=f"Tool error: {e}")]

async def main():
    async with stdio_server() as streams:
        await app.run(streams[0], streams[1], app.create_initialization_options())

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
