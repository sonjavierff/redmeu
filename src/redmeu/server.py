from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolRequest,
    CallToolResult,
    ListToolsRequest,
    ListToolsResult,
    TextContent,
    Tool,
)

from .client import RedmineClient

app = Server("redmeu")
client: RedmineClient | None = None


def get_client() -> RedmineClient:
    global client
    if client is None:
        client = RedmineClient()
    return client


TOOLS: list[Tool] = [
    Tool(
        name="list_projects",
        description="List all Redmine projects",
        inputSchema={
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "default": 100, "description": "Max results"},
                "offset": {"type": "integer", "default": 0},
            },
        },
    ),
    Tool(
        name="get_project",
        description="Get a single project by ID",
        inputSchema={
            "type": "object",
            "required": ["project_id"],
            "properties": {
                "project_id": {"type": ["integer", "string"], "description": "Project ID or identifier"}
            },
        },
    ),
    Tool(
        name="list_issues",
        description="List issues, optionally filtered by project",
        inputSchema={
            "type": "object",
            "properties": {
                "project_id": {"type": "integer", "description": "Filter by project ID"},
                "status_id": {"type": "string", "default": "*", "description": "Status filter (open, closed, *, or numeric ID)"},
                "assigned_to_id": {"type": "integer", "description": "Filter by assigned user ID"},
                "tracker_id": {"type": "integer", "description": "Filter by tracker ID"},
                "limit": {"type": "integer", "default": 100},
                "offset": {"type": "integer", "default": 0},
            },
        },
    ),
    Tool(
        name="get_issue",
        description="Get a single issue/task by ID",
        inputSchema={
            "type": "object",
            "required": ["issue_id"],
            "properties": {
                "issue_id": {"type": "integer", "description": "Issue ID"},
                "include": {"type": "string", "description": "Comma-separated associations: journals, watchers, children, attachments, changesets"},
            },
        },
    ),
    Tool(
        name="create_issue",
        description="Create a new issue/task in a project",
        inputSchema={
            "type": "object",
            "required": ["project_id", "subject"],
            "properties": {
                "project_id": {"type": "integer", "description": "Project ID"},
                "subject": {"type": "string", "description": "Issue subject"},
                "description": {"type": "string", "description": "Issue description"},
                "tracker_id": {"type": "integer", "description": "Tracker ID"},
                "status_id": {"type": "integer", "description": "Status ID"},
                "priority_id": {"type": "integer", "description": "Priority ID"},
                "assigned_to_id": {"type": "integer", "description": "Assigned user ID"},
                "due_date": {"type": "string", "description": "Due date (YYYY-MM-DD)"},
                "estimated_hours": {"type": "number", "description": "Estimated hours"},
                "done_ratio": {"type": "integer", "description": "Done ratio (0-100)"},
            },
        },
    ),
    Tool(
        name="update_issue",
        description="Update an existing issue/task",
        inputSchema={
            "type": "object",
            "required": ["issue_id"],
            "properties": {
                "issue_id": {"type": "integer", "description": "Issue ID"},
                "subject": {"type": "string"},
                "description": {"type": "string"},
                "status_id": {"type": "integer"},
                "priority_id": {"type": "integer"},
                "assigned_to_id": {"type": "integer"},
                "due_date": {"type": "string"},
                "estimated_hours": {"type": "number"},
                "done_ratio": {"type": "integer"},
                "notes": {"type": "string", "description": "Add a note/journal entry"},
            },
        },
    ),
    Tool(
        name="delete_issue",
        description="Delete an issue/task",
        inputSchema={
            "type": "object",
            "required": ["issue_id"],
            "properties": {
                "issue_id": {"type": "integer", "description": "Issue ID to delete"}
            },
        },
    ),
    Tool(
        name="list_time_entries",
        description="List time entries (logged hours)",
        inputSchema={
            "type": "object",
            "properties": {
                "project_id": {"type": "integer", "description": "Filter by project"},
                "issue_id": {"type": "integer", "description": "Filter by issue"},
                "user_id": {"type": "integer", "description": "Filter by user"},
                "limit": {"type": "integer", "default": 100},
                "offset": {"type": "integer", "default": 0},
            },
        },
    ),
    Tool(
        name="create_time_entry",
        description="Log hours (create a time entry)",
        inputSchema={
            "type": "object",
            "required": ["hours", "activity_id"],
            "properties": {
                "issue_id": {"type": "integer", "description": "Issue ID to log time against"},
                "project_id": {"type": "integer", "description": "Project ID (required if no issue_id)"},
                "hours": {"type": "number", "description": "Number of hours logged"},
                "activity_id": {"type": "integer", "description": "Activity type ID (use list_time_entry_activities to find)"},
                "comments": {"type": "string", "description": "Comment for the time entry"},
                "spent_on": {"type": "string", "description": "Date (YYYY-MM-DD), defaults to today"},
            },
        },
    ),
    Tool(
        name="list_time_entry_activities",
        description="List available time entry activity types (for use with create_time_entry)",
        inputSchema={
            "type": "object",
            "properties": {},
        },
    ),
    Tool(
        name="get_my_account",
        description="Get information about the currently authenticated user",
        inputSchema={
            "type": "object",
            "properties": {},
        },
    ),
    Tool(
        name="list_trackers",
        description="List all available trackers (e.g. Bug, Feature, Support)",
        inputSchema={
            "type": "object",
            "properties": {},
        },
    ),
    Tool(
        name="list_issue_statuses",
        description="List all available issue statuses (e.g. New, In Progress, Closed)",
        inputSchema={
            "type": "object",
            "properties": {},
        },
    ),
    Tool(
        name="list_versions",
        description="List versions of a project",
        inputSchema={
            "type": "object",
            "required": ["project_id"],
            "properties": {
                "project_id": {"type": "integer", "description": "Project ID"}
            },
        },
    ),
    Tool(
        name="list_memberships",
        description="List members of a project",
        inputSchema={
            "type": "object",
            "required": ["project_id"],
            "properties": {
                "project_id": {"type": "integer", "description": "Project ID"}
            },
        },
    ),
]


async def handle_list_tools(request: ListToolsRequest) -> ListToolsResult:
    return ListToolsResult(tools=TOOLS)


async def handle_call_tool(request: CallToolRequest) -> CallToolResult:
    c = get_client()
    name = request.params.name
    args = request.params.arguments or {}

    try:
        match name:
            case "list_projects":
                result = c.list_projects(**args)
            case "get_project":
                result = c.get_project(args["project_id"])
            case "list_issues":
                result = c.list_issues(**args)
            case "get_issue":
                result = c.get_issue(args["issue_id"], args.get("include"))
            case "create_issue":
                data = {k: v for k, v in args.items()}
                result = c.create_issue(data)
            case "update_issue":
                issue_id = args.pop("issue_id")
                result = c.update_issue(issue_id, args)
            case "delete_issue":
                c.delete_issue(args["issue_id"])
                result = {"ok": True, "message": f"Issue {args['issue_id']} deleted"}
            case "list_time_entries":
                result = c.list_time_entries(**args)
            case "create_time_entry":
                data = {k: v for k, v in args.items()}
                result = c.create_time_entry(data)
            case "list_time_entry_activities":
                result = c.list_time_entries(limit=1)
                from .client import httpx
                try:
                    resp = httpx.get(
                        f"{c.base_url}/enumerations/time_entry_activities.json",
                        headers={"X-Redmine-API-Key": c.api_key},
                        timeout=30,
                    )
                    resp.raise_for_status()
                    result = resp.json().get("time_entry_activities", [])
                except Exception:
                    result = [{"error": "Could not fetch activities, try listing from your Redmine /enumerations page"}]
            case "get_my_account":
                result = c.get_current_user()
            case "list_trackers":
                result = c.list_trackers()
            case "list_issue_statuses":
                result = c.list_issue_statuses()
            case "list_versions":
                result = c.list_versions(args["project_id"])
            case "list_memberships":
                result = c.list_memberships(args["project_id"])
            case _:
                return CallToolResult(
                    content=[TextContent(type="text", text=f"Unknown tool: {name}")]
                )

        return CallToolResult(
            content=[TextContent(type="text", text=str(result))]
        )
    except Exception as e:
        return CallToolResult(
            content=[TextContent(type="text", text=str(e))],
            isError=True,
        )


app.request_handlers[ListToolsRequest] = handle_list_tools
app.request_handlers[CallToolRequest] = handle_call_tool


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    main()
