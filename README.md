# Work Tracker — Daily Work Logger with AI Enhancement

A professional daily work tracker that logs your accomplishments, plans tomorrow's tasks, and generates weekly/monthly summaries — all stored in a clean Excel workbook.

## ✨ Features

| Feature | Description |
|---------|-------------|
| **Daily Logging** | Enter what you did → AI enhances grammar, categorizes, detects technologies |
| **Next-Day Planning** | Add tasks for tomorrow, carries forward automatically |
| **Weekly Summaries** | Auto-generated professional summaries (Mon-Sun) |
| **Monthly Summaries** | Comprehensive monthly review with tech breakdown |
| **Excel Storage** | Neat, formatted workbook — professional not AI-looking |
| **Dual Interface** | Streamlit web UI + CLI for terminal lovers |
| **Local AI** | Runs on Ollama (Llama 3, Mistral, Phi-3) — your data stays local |

## 🚀 Quick Start

### Prerequisites
1. **Python 3.10+**
2. **Ollama** (for AI enhancement) — [ollama.com](https://ollama.com)
   ```bash
   ollama serve
   ollama pull llama3.1:8b
   # Or lighter models:
   ollama pull phi3:mini
   ollama pull mistral:7b
   ```

### Install
```bash
cd work_tracker
pip install -r requirements.txt
```

### Run

**Web UI (Recommended):**
```bash
streamlit run streamlit_app.py
# Opens at http://localhost:8501
```

**CLI:**
```bash
# Interactive menu
python cli.py

# Quick log
python cli.py log "Fixed auth bug, wrote tests for API, reviewed PR #234"

# Plan tomorrow
python cli.py plan "Deploy to staging and run integration tests"

# View summaries
python cli.py weekly
python cli.py monthly
python cli.py stats
```

**Windows:**
```cmd
run.bat
```

## 📖 Usage Guide

### Web UI Tabs

| Tab | Purpose |
|-----|---------|
| **📝 Today** | Log today's work with AI preview before saving |
| **📅 Tomorrow** | View/add tasks for next day |
| **📊 Weekly** | View/generate weekly summaries (Mon-Sun) |
| **📈 Monthly** | View/generate monthly summaries with tech stats |
| **📜 History** | Browse/filter all entries |

### Daily Entry Flow

1. **Open "Today" tab**
2. **Write naturally** — "Fixed the login bug in auth module, wrote unit tests for new API endpoints"
3. **Click "✨ Preview Enhancement"** — AI shows enhanced version
4. **Click "💾 Save Entry"** — Stores in Excel with date, category, technologies
5. **Auto-prompts** for tomorrow's main task

### AI Enhancement

The AI (via Ollama) transforms your input:
- **Grammar & clarity** — Professional past-tense, third-person
- **Category** — Development, Testing, Meetings, Debugging, etc.
- **Technologies** — Detects Python, React, Docker, AWS, etc.
- **Accomplishments** — Extracts concrete outcomes
- **Next steps** — Suggests follow-ups

*Works offline with smart fallback if Ollama unavailable.*

### Excel Output

The workbook (`data/work_tracker.xlsx`) has 4 sheets:

| Sheet | Contents |
|-------|----------|
| **Daily Log** | Every entry with date, category, enhanced text, tech, accomplishments |
| **Weekly Summaries** | Auto-generated weekly narratives |
| **Monthly Summaries** | Monthly reviews with category/tech breakdown |
| **Next Day Tasks** | Planned tasks with priority, completion tracking |

**Formatting:** Color-coded categories, frozen headers, auto-filters, professional styling.

## 🎯 Example Workflow

```
Monday 9:00 AM
├── Open Work Tracker
├── Log: "Spent morning debugging the payment webhook timeout issue.
│        Found root cause in Redis connection pool. Fixed by increasing
│        max connections. Also wrote 3 integration tests."
├── AI enhances → Category: Debugging, Tech: Redis, Python
├── Save → Prompts for Tuesday
├── Plan Tuesday: "Deploy fix to staging, monitor webhook success rate"
│
Tuesday
├── Opens tracker → Sees Monday's entry + Tuesday's planned task
├── Completes deployment → Logs it
├── Friday → Weekly summary auto-generates
│
End of Month
├── Monthly summary with tech breakdown
├── Ready for performance review / standup updates
```

## ⚙️ Configuration

Edit `config.py` or use the web UI sidebar:

```python
# Key settings
llm_model = "llama3.1:8b"        # Ollama model
categories = ["Development", "Testing", "Documentation", "Meetings", ...]
technologies = ["Python", "React", "Docker", "AWS", "PostgreSQL", ...]
```

## 📁 Project Structure

```
work_tracker/
├── streamlit_app.py    # Web UI
├── cli.py              # Command-line interface
├── run.bat             # Windows launcher
├── requirements.txt
├── config.py           # Settings
├── storage.py          # Excel workbook management
├── ai_enhancer.py      # Ollama integration
├── data/
│   └── work_tracker.xlsx   # Your data (auto-created)
└── README.md
```

## 🛠 Troubleshooting

| Issue | Fix |
|-------|-----|
| Ollama connection failed | `ollama serve` in terminal |
| Model not found | `ollama pull llama3.1:8b` |
| "Module not found" | `pip install -r requirements.txt` |
| Excel permission error | Close Excel if open, then retry |
| No AI enhancement | Works with fallback; check Ollama URL in config |

## 💡 Tips

- **Be specific** — "Fixed bug" → "Fixed payment webhook timeout by increasing Redis pool"
- **Mention tech** — AI detects: Python, React, Docker, AWS, SQL, etc.
- **Use daily** — Best summaries come from consistent entries
- **Review weekly** — Monday morning: check last week's summary
- **Monthly review** — Great for performance reviews, resume updates

## 🔒 Privacy

- **100% local** — No data leaves your machine
- **Ollama runs locally** — Your work never sent to cloud
- **Excel file** — Portable, backupable, yours forever

## License

MIT — Use freely for personal or commercial work.