"""Configuration for Work Tracker."""
from pathlib import Path
from dataclasses import dataclass, field
from typing import List


@dataclass
class Config:
    """Application configuration."""
    
    # File paths
    data_dir: Path = Path("data")
    excel_file: Path = Path("data/work_tracker.xlsx")
    
    # Ollama settings
    ollama_url: str = "http://localhost:11434"
    llm_model: str = "llama3.1:8b"
    llm_temperature: float = 0.3
    
    # Categories for work classification
    categories: List[str] = field(default_factory=lambda: [
        "Development", "Testing", "Documentation", "Meetings",
        "Code Review", "Debugging", "Deployment", "Research",
        "Learning", "Planning", "Support", "Other"
    ])
    
    # Common technologies for detection
    technologies: List[str] = field(default_factory=lambda: [
        "Python", "JavaScript", "TypeScript", "Java", "C#", "Go", "Rust",
        "React", "Vue", "Angular", "Node.js", "Django", "FastAPI", "Spring",
        "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Terraform",
        "PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch",
        "Git", "GitHub", "GitLab", "Jenkins", "GitHub Actions",
        "Jira", "Confluence", "Slack", "Notion", "Figma"
    ])
    
    # Excel formatting
    date_format: str = "%Y-%m-%d"
    datetime_format: str = "%Y-%m-%d %H:%M"
    
    def __post_init__(self):
        self.data_dir.mkdir(exist_ok=True)


config = Config()


def get_config() -> Config:
    return config