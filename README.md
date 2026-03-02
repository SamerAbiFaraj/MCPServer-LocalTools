# MCP Server - Local Tools Export

This repository contains a minimal Python example of an [MCP server](https://github.com/microsoft/microsoft-code-pilot) that exposes several simple local utility tools. It is designed to run as a **stdio‑based** server to be consumed by AI agents or other clients that speak the Microsoft **Model Context Protocol (MCP)**.

## 🚀 Overview

The `MCPserver-ExportTools.py` script implements a `Server` instance named `local-tools` and registers four tools:

1. **search_files** – search for text or filenames in a directory tree
2. **read_note** – open a text/markdown note by filename (with fuzzy matching)
3. **list_notes** – produce a list of notes in a directory
4. **summarize_file** – call an Ollama LLM to return a short summary of a local file

Each tool is defined with an input JSON schema and a handler function; the server uses the standard MCP pattern to make them available over stdio.

> The script uses [`ollama`](https://github.com/jmorganca/ollama) to query a local LLM (`qwen2.5-coder:7b` by default) for file summarization. Make sure you have Ollama installed and the model pulled if you plan to use that tool.

## 📦 Requirements

- Python **3.8+**
- `mcp` Python package (for the server and types)
- `ollama` Python package (only if you need `summarize_file`)

Install via `pip`:

```powershell
python -m pip install mcp ollama
```

> On Windows you may want to run this in a virtual environment: `python -m venv .venv` then `.\.venv\Scripts\Activate.ps1`.

## 🛠 Installation & Setup

1. **Clone or copy** this repository into your workspace.
2. (Optional) Create a notes directory if you intend to use the note tools:
   ```powershell
   mkdir notes
   ```
   and add `.md`/`.txt` files.
3. **Pull the Ollama model** if using summarization:
   ```powershell
   ollama pull qwen2.5-coder:7b
   ```
4. Ensure all dependencies are installed as shown above.

## ▶️ Running the Server

Run the script directly with Python:

```powershell
python MCPserver-ExportTools.py
```

The program will start an MCP `Server` listening on stdio. It is intended to be launched by a client (for example, an AI agent) that communicates over standard input/output.

> For manual testing you can simply type JSON requests at the prompt, but typical usage is from another program.

### Example startup log
```
$ python MCPserver-ExportTools.py
[INFO] MCP server local-tools initialized
```

## 🧩 Tool Details

Each tool returns a simple string wrapped in a `TextContent` response. The `call_tool` handler dispatches based on the tool name.

### search_files
- **Input**: `{ "query": "term", "directory": "./" }`
- **Output**: Text listing up to 10 matching files, with a brief preview snippet
- **Behavior**: Walks every file under `directory`, ignoring files without one of the default extensions. Case-insensitive substring match against content and filename.

### read_note
- **Input**: `{ "filename": "foo", "notes_dir": "./notes" }`
- **Output**: Content of the matching file or an error message if not found
- **Behavior**: If the exact filename doesn’t exist it attempts a fuzzy match using `rglob`.

### list_notes
- **Input**: `{ "notes_dir": "./notes" }`
- **Output**: A bullet list of up to 50 note filenames
- **Behavior**: Scans the directory for `.md` and `.txt` files.

### summarize_file
- **Input**: `{ "filepath": "./somefile.txt" }`
- **Output**: Response text from the Ollama model
- **Behavior**: Reads the first 4000 characters of a file and sends them to the LLM with a fixed system prompt.

## 🧪 Testing

You can exercise the tools by sending appropriate JSON objects on stdin. For example:

```json
{"jsonrpc":"2.0","method":"initialize","params":{}}
{"jsonrpc":"2.0","method":"workspace/listTools","id":1}
{"jsonrpc":"2.0","method":"tool/call","params":{"name":"search_files","arguments":{"query":"TODO"}},"id":2}
```

A simple Python client or any MCP‑aware agent can automate these calls.

## 📝 Notes & Tips

- The server is intentionally minimal; extend it by adding new functions and registering them in `list_tools` and `call_tool`.
- Errors from tool implementations are caught and returned as text.
- Feel free to modify the default extensions list or add additional filtering logic.

## ⚠️ Troubleshooting

- If `ollama.chat` raises an error, verify the model ID and that the Ollama daemon is running.
- Path arguments should be absolute or relative to the script’s working directory.

## 📄 License

This example is provided under the MIT License. See [LICENSE](LICENSE) if included or adapt as needed for your use.

---

Happy hacking! 🛠️
