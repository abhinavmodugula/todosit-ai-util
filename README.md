# Todoist AI Summary

A local web application that fetches and summarizes your Todoist tasks in an AI-friendly format, perfect for providing context to AI assistants like Claude.

## Features

- **Secure Local Connection**: Your Todoist API token is stored only in your browser session
- **Rich Task Details**:
  - 📝 Task descriptions
  - 💬 Comments on tasks
  - 📋 Subtasks (hierarchical display)
  - 🏷️ Labels
- **Multiple Export Formats**:
  - Markdown (human-readable with formatting)
  - Structured (optimized for AI parsing)
  - Plain Text (simple and clean)
- **Smart Filtering**: Filter tasks by project
- **Priority & Due Date Highlighting**: Automatically surfaces urgent and overdue tasks
- **Flexible Detail Level**: Toggle between full details or basic summaries
- **One-Click Copy**: Easy copy to clipboard for pasting into AI chats

## Setup

1. **Install dependencies** (already done if you followed the previous steps):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure environment** (optional):
   Edit `.env` file to customize settings:
   ```
   FLASK_SECRET_KEY=your-secret-key-here
   FLASK_DEBUG=true
   PORT=5000
   ```

3. **Get your Todoist API Token**:
   - Go to [Todoist Settings → Integrations → Developer](https://todoist.com/app/settings/integrations/developer)
   - Copy your API token

## Running the App

Start the Flask server:
```bash
source venv/bin/activate
python app.py
```

Then open your browser to: **http://localhost:5000**

## Usage

1. **Connect**: Enter your Todoist API token on the main page
2. **Filter** (optional): Select a specific project or view all tasks
3. **Choose Format**: Pick the output format that works best for your needs
4. **Select Details**: Check/uncheck "Include comments, subtasks, and labels" for detail level
5. **Generate**: Click "Generate Summary" to create an AI-friendly summary
6. **Copy**: Use the "Copy to Clipboard" button to paste into your AI chat

### Detail Levels

- **Subtasks, Labels, Descriptions (default, fast)**: Shows task structure with descriptions and labels
- **Include Comments (optional, slower)**: Fetches comments from Todoist - requires one API call per task
  - For 50 tasks: adds ~5-10 seconds
  - Uses parallel fetching to minimize delay
  - Only enable if you need comments in your summary
- **Basic Only**: Just task titles, priorities, and due dates - fastest option

### Performance Tips

- **Default mode (no comments)**: ⚡ Fast - typically under 2 seconds
- **With comments enabled**: 🐢 Slower - depends on task count (50 tasks ≈ 5-10 seconds)
- The app uses parallel API requests when fetching comments to minimize wait time

## Use Cases

### With Claude or Other AI Assistants

1. Generate a summary using this tool
2. Copy the output
3. Paste it into your conversation with Claude:
   ```
   Here's my current task list:
   [paste summary here]

   Can you help me prioritize these tasks?
   ```

### Example Prompts

- "Based on my tasks, what should I focus on today?"
- "Help me break down the high-priority items into smaller steps"
- "Suggest a schedule for completing these tasks this week"
- "Are there any tasks that seem related or could be batched together?"

## API Endpoints

- `GET /` - Main web interface
- `POST /api/connect` - Connect to Todoist
- `POST /api/disconnect` - Disconnect from Todoist
- `GET /api/status` - Check connection status
- `GET /api/tasks` - Fetch all active tasks
- `GET /api/projects` - Fetch all projects
- `GET /api/summary` - Generate task summary

## Output Formats

### Markdown
Organized by project with priority indicators and due dates. Great for documentation.

### Structured
Optimized for AI parsing with clear sections for urgent, overdue, and today's tasks.

### Plain Text
Simple bullet-point list without formatting. Good for minimalist views.

## Security

- API tokens are stored only in Flask sessions (not in files or databases)
- All communication happens locally - no external services involved
- The app runs on localhost only

## Troubleshooting

**Port already in use?**
Change the `PORT` in `.env` file.

**Can't connect to Todoist?**
Verify your API token is correct and you have internet connectivity.

**Dependencies not installing?**
Make sure you've activated the virtual environment: `source venv/bin/activate`

## Technology Stack

- **Backend**: Flask (Python)
- **Frontend**: Vanilla JavaScript, HTML, CSS
- **API**: Todoist REST API v2

## License

MIT License - Feel free to modify and use as needed!
