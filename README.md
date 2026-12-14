# tasks-mcp

A local MCP server that lets an AI coding agent manage your tasks.
Each task is a file in `Desktop/TASKS`, and the server builds a readable
Hebrew (right-to-left) HTML board from them.

## Features
- Create, read, update and delete tasks from any MCP client that supports stdio
- Due dates, priorities, statuses and late marking
- Safe delete: tasks move to `TASKS/trash`
- Validated input and structured errors
- No database and no API keys

## Tools
| Tool | Parameters | What it does |
|---|---|---|
| `add_task` | `title`, `details`, `due`, `priority` | Create a task |
| `list_tasks` | `status`, `limit` | List by due date, then priority (max 50) |
| `read_task` | `task_id` | Full details of one task |
| `update_task` | `task_id` and any field | Edit a task or change its status |
| `delete_task` | `task_id` | Move a task to the trash |
| `refresh_page` | none | Rebuild `index.html` |

Values: `due` is `YYYY-MM-DD`; `priority` is `low`, `medium` or `high`;
`status` is `todo`, `in_progress` or `done`.

## Installation
Requires Python 3.10+. On Windows (PowerShell):

```powershell
python -m venv venv
venv\Scripts\python.exe -m pip install -e .
```

On macOS or Linux, use `python3` and `venv/bin/python`.

## Connect to an agent
Cursor (`.cursor/mcp.json`) and Claude Desktop (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "tasks": {
      "command": "C:\\tasks-mcp\\venv\\Scripts\\python.exe",
      "args": ["-m", "tasks_mcp"]
    }
  }
}
```

Claude Code:

```powershell
claude mcp add --scope user tasks -- C:\tasks-mcp\venv\Scripts\python.exe -m tasks_mcp
```

Restart the application after changing its configuration.
To store tasks elsewhere, set the `TASKS_DIR` environment variable.

## Example requests
- "Add a task: math exercise 5, due 2026-12-17, high priority"
- "What is still open?"
- "Mark task 1 as done"
- "Delete task 2"

## Responses
Success: `{"ok": true, "data": ...}`.
Failure: `{"ok": false, "error": {"code": ..., "message": ..., "hint": ...}}`.
Codes: `NOT_FOUND`, `INVALID_INPUT`, `STORAGE_ERROR`.
Values of the wrong type are rejected earlier by the MCP library.

## Architecture
    agent (MCP host) -> tools/ -> service.py -> storage.py  (JSON files)
                                             -> render.py   (HTML board)

| File | Responsibility |
|---|---|
| `server.py` | Wires the layers and loads tool modules |
| `tools/` | MCP layer: names, parameters, descriptions |
| `service.py` | Business logic, independent of MCP |
| `models.py` | Task fields and validation |
| `storage.py` | One JSON file per task |
| `render.py` | HTML board |
| `errors.py` | Turns exceptions into structured results |
| `config.py` | Folder location and limits |

## Design decisions
- **stdio transport:** the server runs locally as a child process of the agent.
  Logs go to stderr because stdout carries the protocol.
- **One file per task:** easy to inspect, and a damaged file affects one task only.
- **Numeric file names:** tool input never becomes a file path.
- **Size limits:** lists are capped and details shortened to protect the model context.

## Testing
```powershell
venv\Scripts\python.exe -m pip install -e ".[dev]"
venv\Scripts\python.exe -m pytest tests
```

The tests cover validation, damaged files, business logic, HTML escaping, errors
and end-to-end calls from a real MCP client.

Manual testing with MCP Inspector (requires Node.js):

```powershell
npx @modelcontextprotocol/inspector venv\Scripts\python.exe -m tasks_mcp
```

## Extending
Add a file in `src/tasks_mcp/tools/` with a `register(mcp, service)` function.
It is loaded automatically. To use SQLite or a web API, implement the
`TaskStorage` methods and pass your class in `server.py`.

## Known limitations
- Two agents writing at the same moment may overwrite each other's task.
- The board is a static file: refresh the browser to see changes.
- Data is stored as plain text and is not encrypted.
