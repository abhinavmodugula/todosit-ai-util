"""
Todoist AI Summary - A local web app to fetch and summarize Todoist tasks for AI context.
"""

import os
from flask import Flask, render_template, jsonify, request, session
from flask_cors import CORS
from dotenv import load_dotenv
from todoist_client import TodoistClient
from task_summarizer import TaskSummarizer

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", os.urandom(24))
CORS(app)


@app.route("/")
def index():
    """Serve the main page."""
    return render_template("index.html")


@app.route("/api/connect", methods=["POST"])
def connect_todoist():
    """Store the Todoist API token in session."""
    data = request.get_json()
    api_token = data.get("api_token")
    
    if not api_token:
        return jsonify({"error": "API token is required"}), 400
    
    # Validate the token by making a test request
    client = TodoistClient(api_token)
    if not client.validate_token():
        return jsonify({"error": "Invalid API token"}), 401
    
    session["todoist_token"] = api_token
    return jsonify({"success": True, "message": "Connected to Todoist"})


@app.route("/api/disconnect", methods=["POST"])
def disconnect_todoist():
    """Remove the Todoist API token from session."""
    session.pop("todoist_token", None)
    return jsonify({"success": True, "message": "Disconnected from Todoist"})


@app.route("/api/status")
def connection_status():
    """Check if connected to Todoist."""
    is_connected = "todoist_token" in session
    return jsonify({"connected": is_connected})


@app.route("/api/tasks")
def get_tasks():
    """Fetch all active tasks from Todoist."""
    api_token = session.get("todoist_token")
    
    if not api_token:
        return jsonify({"error": "Not connected to Todoist"}), 401
    
    client = TodoistClient(api_token)
    tasks = client.get_tasks()
    
    if tasks is None:
        return jsonify({"error": "Failed to fetch tasks"}), 500
    
    return jsonify({"tasks": tasks})


@app.route("/api/projects")
def get_projects():
    """Fetch all projects from Todoist."""
    api_token = session.get("todoist_token")
    
    if not api_token:
        return jsonify({"error": "Not connected to Todoist"}), 401
    
    client = TodoistClient(api_token)
    projects = client.get_projects()
    
    if projects is None:
        return jsonify({"error": "Failed to fetch projects"}), 500
    
    return jsonify({"projects": projects})


@app.route("/api/summary")
def get_summary():
    """Generate an AI-friendly summary of tasks."""
    api_token = session.get("todoist_token")

    if not api_token:
        return jsonify({"error": "Not connected to Todoist"}), 401

    # Get filter options from query params
    project_id = request.args.get("project_id")
    include_completed = request.args.get("include_completed", "false").lower() == "true"
    include_details = request.args.get("include_details", "true").lower() == "true"
    include_comments = request.args.get("include_comments", "false").lower() == "true"
    format_type = request.args.get("format", "markdown")

    client = TodoistClient(api_token)

    # Use detailed fetch if requested
    if include_details:
        tasks = client.get_tasks_with_details(project_id=project_id, include_comments=include_comments)
    else:
        tasks = client.get_tasks(project_id=project_id)

    projects = client.get_projects()

    if tasks is None or projects is None:
        return jsonify({"error": "Failed to fetch data from Todoist"}), 500

    summarizer = TaskSummarizer(tasks, projects)
    summary = summarizer.generate_summary(format_type=format_type, include_details=include_details)

    return jsonify({
        "summary": summary,
        "task_count": len(tasks),
        "format": format_type,
        "includes_details": include_details
    })


if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "true").lower() == "true"
    port = int(os.getenv("PORT", 5000))
    app.run(debug=debug_mode, port=port)
