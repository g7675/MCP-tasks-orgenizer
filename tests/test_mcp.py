"""End to end: a real MCP client starts the server, like Claude does."""
import asyncio
import json
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def session(folder, steps):
    async def main():
        params = StdioServerParameters(
            command=sys.executable, args=["-m", "tasks_mcp"],
            env={**os.environ, "TASKS_DIR": str(folder)})
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as client:
                await client.initialize()
                return await steps(client)
    return asyncio.run(asyncio.wait_for(main(), 60))


async def call(client, name, **args):
    result = await client.call_tool(name, args)
    return json.loads(result.content[0].text)


def test_tools_have_names_and_descriptions(tmp_path):
    async def steps(client):
        return (await client.list_tools()).tools
    tools = session(tmp_path, steps)
    assert {t.name for t in tools} == {"add_task", "list_tasks", "read_task",
                                       "update_task", "delete_task", "refresh_page"}
    assert all("Use when" in t.description for t in tools)


def test_full_flow(tmp_path):
    async def steps(client):
        task = (await call(client, "add_task", title="בדיקה", details="x" * 500))["data"]
        listed = (await call(client, "list_tasks"))["data"]
        assert len(listed["tasks"][0]["details"]) == 200
        assert len((await call(client, "read_task", task_id=task["id"]))["data"]["details"]) == 500
        assert (await call(client, "update_task", task_id=task["id"], status="done"))["ok"]
        assert (await call(client, "refresh_page"))["data"].endswith("index.html")
        assert (await call(client, "delete_task", task_id=task["id"]))["ok"]
        assert (await call(client, "list_tasks"))["data"]["total"] == 0
    session(tmp_path, steps)


def test_list_limit(tmp_path):
    async def steps(client):
        for i in range(55):
            await call(client, "add_task", title=str(i))
        for limit, expected in [(999, 50), (0, 1), (-5, 1), (3, 3)]:
            data = (await call(client, "list_tasks", limit=limit))["data"]
            assert (data["total"], len(data["tasks"])) == (55, expected)
    session(tmp_path, steps)


def test_failures_do_not_crash_the_server(tmp_path):
    async def steps(client):
        assert (await call(client, "read_task", task_id=9))["error"]["code"] == "NOT_FOUND"
        assert (await call(client, "add_task", title=""))["error"]["code"] == "INVALID_INPUT"
        # Wrong types are rejected by the library before our code runs.
        for name, args in [("add_task", {}), ("read_task", {"task_id": "abc"}),
                           ("add_task", {"title": "a", "priority": "urgent"}),
                           ("no_such_tool", {})]:
            assert (await client.call_tool(name, args)).isError
        (tmp_path / "task-007.json").write_text("{broken", encoding="utf-8")
        assert (await call(client, "read_task", task_id=7))["error"]["code"] == "STORAGE_ERROR"
        assert (await call(client, "add_task", title="still alive"))["ok"]
    session(tmp_path, steps)
