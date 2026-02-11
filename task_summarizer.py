"""
Task summarizer for generating AI-friendly task summaries.
"""

from datetime import datetime
from typing import Optional


class TaskSummarizer:
    """Generates AI-friendly summaries of Todoist tasks."""
    
    PRIORITY_LABELS = {
        4: "Urgent",
        3: "High",
        2: "Medium",
        1: "Low"
    }
    
    def __init__(self, tasks: list, projects: list):
        self.tasks = tasks
        self.projects = projects
        self.project_map = {p["id"]: p["name"] for p in projects}
    
    def generate_summary(self, format_type: str = "markdown", include_details: bool = True) -> str:
        """
        Generate a summary of tasks.

        Args:
            format_type: Output format - 'markdown', 'plain', or 'structured'
            include_details: Whether to include comments and subtasks

        Returns:
            Formatted summary string.
        """
        if format_type == "markdown":
            return self._generate_markdown(include_details)
        elif format_type == "plain":
            return self._generate_plain(include_details)
        elif format_type == "structured":
            return self._generate_structured(include_details)
        else:
            return self._generate_markdown(include_details)
    
    def _generate_markdown(self, include_details: bool = True) -> str:
        """Generate a markdown-formatted summary."""
        lines = [
            "# Todoist Task Summary",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            f"Total active tasks: {len(self.tasks)}",
            ""
        ]

        # Group tasks by project
        tasks_by_project = self._group_by_project()

        for project_id, project_tasks in tasks_by_project.items():
            project_name = self.project_map.get(project_id, "Inbox")
            lines.append(f"## {project_name}")
            lines.append("")

            # Sort by priority (highest first) then by due date
            sorted_tasks = sorted(
                project_tasks,
                key=lambda t: (-t["priority"], t.get("due", {}).get("date", "9999") if t.get("due") else "9999")
            )

            for task in sorted_tasks:
                self._append_task_markdown(task, lines, include_details, indent=0)

            lines.append("")
        
        # Add high-priority summary
        urgent_tasks = [t for t in self.tasks if t["priority"] >= 3]
        if urgent_tasks:
            lines.append("## ⚠️ High Priority Items")
            lines.append("")
            for task in urgent_tasks:
                project_name = self.project_map.get(task["project_id"], "Inbox")
                lines.append(f"- {task['content']} ({project_name})")
            lines.append("")
        
        # Add overdue tasks
        overdue = self._get_overdue_tasks()
        if overdue:
            lines.append("## 🔴 Overdue Tasks")
            lines.append("")
            for task in overdue:
                project_name = self.project_map.get(task["project_id"], "Inbox")
                due_str = self._format_due_date(task.get("due"))
                lines.append(f"- {task['content']} ({project_name}) - Was due: {due_str}")
            lines.append("")
        
        return "\n".join(lines)
    
    def _append_task_markdown(self, task: dict, lines: list, include_details: bool, indent: int = 0):
        """Append a task and its details to the markdown output."""
        indent_str = "  " * indent
        priority = self.PRIORITY_LABELS.get(task["priority"], "")
        due_str = self._format_due_date(task.get("due"))
        labels_str = f" 🏷️ {', '.join(task['labels'])}" if task.get("labels") else ""

        line = f"{indent_str}- **{task['content']}**"
        if priority and task["priority"] > 1:
            line += f" (Priority: {priority})"
        if due_str:
            line += f" | Due: {due_str}"
        if labels_str:
            line += labels_str

        lines.append(line)

        # Add description if present
        if task.get("description"):
            lines.append(f"{indent_str}  - Description: {task['description']}")

        # Add comments if present and details requested
        if include_details and task.get("comments"):
            lines.append(f"{indent_str}  - 💬 Comments ({len(task['comments'])}):")
            for comment in task["comments"]:
                comment_date = self._format_iso_date(comment.get("posted_at", ""))
                lines.append(f"{indent_str}    - {comment['content']} ({comment_date})")

        # Add subtasks if present and details requested
        if include_details and task.get("subtasks"):
            lines.append(f"{indent_str}  - 📋 Subtasks ({len(task['subtasks'])}):")
            for subtask in task["subtasks"]:
                self._append_task_markdown(subtask, lines, include_details, indent + 2)

    def _generate_plain(self, include_details: bool = True) -> str:
        """Generate a plain text summary."""
        lines = [
            "TODOIST TASK SUMMARY",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            f"Total active tasks: {len(self.tasks)}",
            "-" * 40,
            ""
        ]

        tasks_by_project = self._group_by_project()

        for project_id, project_tasks in tasks_by_project.items():
            project_name = self.project_map.get(project_id, "Inbox")
            lines.append(f"[{project_name}]")

            for task in project_tasks:
                self._append_task_plain(task, lines, include_details, indent=1)

            lines.append("")

        return "\n".join(lines)

    def _append_task_plain(self, task: dict, lines: list, include_details: bool, indent: int = 1):
        """Append a task and its details to the plain text output."""
        indent_str = "  " * indent
        priority = self.PRIORITY_LABELS.get(task["priority"], "")
        due_str = self._format_due_date(task.get("due"))

        line = f"{indent_str}• {task['content']}"
        if priority and task["priority"] > 1:
            line += f" [{priority}]"
        if due_str:
            line += f" (Due: {due_str})"
        if task.get("labels"):
            line += f" [Labels: {', '.join(task['labels'])}]"

        lines.append(line)

        if task.get("description"):
            lines.append(f"{indent_str}  Description: {task['description']}")

        if include_details and task.get("comments"):
            lines.append(f"{indent_str}  Comments: {len(task['comments'])}")
            for comment in task["comments"]:
                lines.append(f"{indent_str}    - {comment['content']}")

        if include_details and task.get("subtasks"):
            lines.append(f"{indent_str}  Subtasks:")
            for subtask in task["subtasks"]:
                self._append_task_plain(subtask, lines, include_details, indent + 1)
    
    def _generate_structured(self, include_details: bool = True) -> str:
        """Generate a structured summary optimized for AI parsing."""
        lines = [
            "=== CONTEXT: CURRENT TASKS ===",
            f"Snapshot timestamp: {datetime.now().isoformat()}",
            f"Task count: {len(self.tasks)}",
            ""
        ]

        # Categorize by urgency
        urgent = [t for t in self.tasks if t["priority"] == 4]
        high = [t for t in self.tasks if t["priority"] == 3]
        overdue = self._get_overdue_tasks()
        today = self._get_today_tasks()

        if urgent:
            lines.append("URGENT (Priority 4):")
            for t in urgent:
                self._append_task_structured(t, lines, include_details, indent=1)
            lines.append("")

        if overdue:
            lines.append("OVERDUE:")
            for t in overdue:
                self._append_task_structured(t, lines, include_details, indent=1)
            lines.append("")

        if today:
            lines.append("DUE TODAY:")
            for t in today:
                self._append_task_structured(t, lines, include_details, indent=1)
            lines.append("")

        lines.append("ALL TASKS BY PROJECT:")
        tasks_by_project = self._group_by_project()
        for project_id, project_tasks in tasks_by_project.items():
            project_name = self.project_map.get(project_id, "Inbox")
            lines.append(f"  [{project_name}]")
            for task in project_tasks:
                self._append_task_structured(task, lines, include_details, indent=2)

        lines.append("")
        lines.append("=== END CONTEXT ===")

        return "\n".join(lines)

    def _append_task_structured(self, task: dict, lines: list, include_details: bool, indent: int = 1):
        """Append a task in structured format."""
        indent_str = "  " * indent
        line = f"{indent_str}- {task['content']}"

        if task.get("labels"):
            line += f" [labels: {', '.join(task['labels'])}]"
        if task.get("due"):
            line += f" [due: {task['due'].get('date', '')}]"

        lines.append(line)

        if task.get("description"):
            lines.append(f"{indent_str}  DESC: {task['description']}")

        if include_details and task.get("comments"):
            for comment in task["comments"]:
                lines.append(f"{indent_str}  COMMENT: {comment['content']}")

        if include_details and task.get("subtasks"):
            for subtask in task["subtasks"]:
                self._append_task_structured(subtask, lines, include_details, indent + 1)
    
    def _group_by_project(self) -> dict:
        """Group tasks by project ID."""
        grouped = {}
        for task in self.tasks:
            project_id = task.get("project_id")
            if project_id not in grouped:
                grouped[project_id] = []
            grouped[project_id].append(task)
        return grouped
    
    def _format_due_date(self, due: Optional[dict]) -> str:
        """Format a due date object into a readable string."""
        if not due:
            return ""

        date_str = due.get("date", "")
        if not date_str:
            return ""

        try:
            # Parse the date
            if "T" in date_str:
                dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                return dt.strftime("%Y-%m-%d %H:%M")
            else:
                return date_str
        except ValueError:
            return date_str

    def _format_iso_date(self, iso_str: str) -> str:
        """Format an ISO date string into a readable format."""
        if not iso_str:
            return ""

        try:
            dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
            return dt.strftime("%Y-%m-%d %H:%M")
        except ValueError:
            return iso_str
    
    def _get_overdue_tasks(self) -> list:
        """Get tasks that are past their due date."""
        today = datetime.now().date()
        overdue = []
        
        for task in self.tasks:
            due = task.get("due")
            if due and due.get("date"):
                try:
                    due_date = datetime.fromisoformat(due["date"].split("T")[0]).date()
                    if due_date < today:
                        overdue.append(task)
                except ValueError:
                    pass
        
        return overdue
    
    def _get_today_tasks(self) -> list:
        """Get tasks due today."""
        today = datetime.now().date().isoformat()
        return [
            t for t in self.tasks
            if t.get("due") and t["due"].get("date", "").startswith(today)
        ]
