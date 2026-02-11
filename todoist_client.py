"""
Todoist API client for fetching tasks and projects.
"""

import requests
from typing import Optional


class TodoistClient:
    """Client for interacting with the Todoist REST API."""
    
    BASE_URL = "https://api.todoist.com/rest/v2"
    
    def __init__(self, api_token: str):
        self.api_token = api_token
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json"
        }
    
    def validate_token(self) -> bool:
        """Validate the API token by fetching projects."""
        try:
            response = requests.get(
                f"{self.BASE_URL}/projects",
                headers=self.headers,
                timeout=10
            )
            return response.status_code == 200
        except requests.RequestException:
            return False
    
    def get_tasks(self, project_id: Optional[str] = None) -> Optional[list]:
        """
        Fetch active tasks from Todoist.
        
        Args:
            project_id: Optional project ID to filter tasks.
            
        Returns:
            List of tasks or None if request fails.
        """
        try:
            params = {}
            if project_id:
                params["project_id"] = project_id
            
            response = requests.get(
                f"{self.BASE_URL}/tasks",
                headers=self.headers,
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                tasks = response.json()
                return [self._parse_task(task) for task in tasks]
            return None
        except requests.RequestException:
            return None
    
    def get_projects(self) -> Optional[list]:
        """
        Fetch all projects from Todoist.
        
        Returns:
            List of projects or None if request fails.
        """
        try:
            response = requests.get(
                f"{self.BASE_URL}/projects",
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                projects = response.json()
                return [self._parse_project(project) for project in projects]
            return None
        except requests.RequestException:
            return None
    
    def _parse_task(self, task: dict) -> dict:
        """Parse a task from the API response into a simplified format."""
        return {
            "id": task.get("id"),
            "content": task.get("content"),
            "description": task.get("description", ""),
            "project_id": task.get("project_id"),
            "parent_id": task.get("parent_id"),  # For subtask relationships
            "priority": task.get("priority", 1),
            "due": task.get("due"),
            "labels": task.get("labels", []),
            "is_completed": task.get("is_completed", False),
            "created_at": task.get("created_at"),
            "url": task.get("url")
        }
    
    def _parse_project(self, project: dict) -> dict:
        """Parse a project from the API response into a simplified format."""
        return {
            "id": project.get("id"),
            "name": project.get("name"),
            "color": project.get("color"),
            "is_favorite": project.get("is_favorite", False),
            "url": project.get("url")
        }
    
    def get_labels(self) -> Optional[list]:
        """
        Fetch all labels from Todoist.
        
        Returns:
            List of labels or None if request fails.
        """
        try:
            response = requests.get(
                f"{self.BASE_URL}/labels",
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                labels = response.json()
                return [self._parse_label(label) for label in labels]
            return None
        except requests.RequestException:
            return None
    
    def get_comments(self, task_id: str) -> Optional[list]:
        """
        Fetch comments for a specific task.
        
        Args:
            task_id: The ID of the task to fetch comments for.
            
        Returns:
            List of comments or None if request fails.
        """
        try:
            response = requests.get(
                f"{self.BASE_URL}/comments",
                headers=self.headers,
                params={"task_id": task_id},
                timeout=10
            )
            
            if response.status_code == 200:
                comments = response.json()
                return [self._parse_comment(comment) for comment in comments]
            return None
        except requests.RequestException:
            return None
    
    def get_tasks_with_details(self, project_id: Optional[str] = None, include_comments: bool = False) -> Optional[list]:
        """
        Fetch tasks with full details including subtasks and comments.

        Args:
            project_id: Optional project ID to filter tasks.
            include_comments: Whether to fetch comments for each task (slower).

        Returns:
            List of tasks with full details or None if request fails.
        """
        tasks = self.get_tasks(project_id=project_id)
        if tasks is None:
            return None

        # Build parent-child relationships for subtasks
        task_map = {t["id"]: t for t in tasks}
        for task in tasks:
            task["subtasks"] = []
            task["comments"] = []  # Initialize empty comments list

        # Identify subtasks (tasks with parent_id)
        root_tasks = []
        for task in tasks:
            parent_id = task.get("parent_id")
            if parent_id and parent_id in task_map:
                task_map[parent_id]["subtasks"].append(task)
            else:
                root_tasks.append(task)

        # Fetch comments for each task if requested (using parallel requests)
        if include_comments:
            self._fetch_comments_parallel(tasks)

        return root_tasks

    def _fetch_comments_parallel(self, tasks: list) -> None:
        """
        Fetch comments for multiple tasks in parallel using threading.

        Args:
            tasks: List of tasks to fetch comments for.
        """
        from concurrent.futures import ThreadPoolExecutor, as_completed

        def fetch_task_comments(task):
            comments = self.get_comments(task["id"])
            task["comments"] = comments or []
            return task["id"]

        # Use ThreadPoolExecutor to fetch comments in parallel
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(fetch_task_comments, task) for task in tasks]
            # Wait for all to complete
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    # If comment fetching fails for a task, just continue
                    pass
    
    def _parse_label(self, label: dict) -> dict:
        """Parse a label from the API response into a simplified format."""
        return {
            "id": label.get("id"),
            "name": label.get("name"),
            "color": label.get("color"),
            "is_favorite": label.get("is_favorite", False)
        }
    
    def _parse_comment(self, comment: dict) -> dict:
        """Parse a comment from the API response into a simplified format."""
        return {
            "id": comment.get("id"),
            "content": comment.get("content"),
            "posted_at": comment.get("posted_at"),
            "task_id": comment.get("task_id")
        }
