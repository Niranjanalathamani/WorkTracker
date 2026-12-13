"""AI enhancement for work entries using Ollama."""
import json
import re
from typing import Dict, List, Optional, Any
from datetime import datetime
import ollama
from config import get_config


class WorkEntryEnhancer:
    """Enhances work entries with AI for grammar, categorization, and tech detection."""
    
    def __init__(self, model: str = None):
        self.config = get_config()
        self.model = model or self.config.llm_model
        self.client = ollama.Client(host=self.config.ollama_url)
    
    def enhance_entry(self, raw_text: str, date: str = None) -> Dict[str, Any]:
        """
        Enhance a work entry with:
        - Grammar and clarity improvements
        - Category classification
        - Technology detection
        - Structured formatting
        """
        date = date or datetime.now().strftime("%Y-%m-%d")
        
        prompt = self._build_enhancement_prompt(raw_text, date)
        
        try:
            response = self.client.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                format="json",
                options={
                    "temperature": 0.0,
                    "num_predict": 160,
                },
            )
            content = response["message"]["content"]
            return self._parse_response(content, raw_text)
        except Exception as e:
            print(f"AI enhancement failed: {e}")
            return self._fallback_enhancement(raw_text)
    
    def _build_enhancement_prompt(self, raw_text: str, date: str) -> str:
        categories = ", ".join(self.config.categories)
        techs = ", ".join(self.config.technologies)
        
        return f"""Polish this work log entry into clean, concise JSON. Stay 100% faithful to the text.

Date: {date}
Raw Entry: "{raw_text}"

Return ONLY valid JSON:
{{
  "enhanced_text": "1 concise past-tense sentence polishing ONLY what was written.",
  "category": "One of: {categories}",
  "technologies": [],
  "duration_hours": null,
  "key_accomplishments": [],
  "next_steps": []
}}

Strict Rules:
1. NEVER use pronouns like "he", "she", "his", "her", or "him". Start directly with a past-tense verb (e.g., "Completed...", "Worked on...", "Fixed...").
2. ONLY rephrase what is explicitly in Raw Entry. Do NOT add or invent extra tasks, team reviews, client meetings, or follow-ups.
3. Keep "key_accomplishments" and "next_steps" as [] unless explicitly stated in Raw Entry.
4. Keep "technologies" as [] unless a technology from [{techs}] is literally mentioned in Raw Entry. Never guess technologies.
5. Set "duration_hours" to null unless hours/time is explicitly mentioned."""
    
    def _parse_response(self, content: str, raw_text: str) -> Dict[str, Any]:
        """Parse AI response, with fallback."""
        try:
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
            else:
                data = json.loads(content)
            
            # Validate and clean
            return {
                "enhanced_text": data.get("enhanced_text", raw_text).strip(),
                "category": data.get("category", "Other"),
                "technologies": data.get("technologies", []) if isinstance(data.get("technologies"), list) else [],
                "duration_hours": data.get("duration_hours"),
                "key_accomplishments": data.get("key_accomplishments", []) if isinstance(data.get("key_accomplishments"), list) else [],
                "next_steps": data.get("next_steps", []) if isinstance(data.get("next_steps"), list) else [],
                "raw_text": raw_text
            }
        except Exception:
            return self._fallback_enhancement(raw_text)
    
    def _fallback_enhancement(self, raw_text: str) -> Dict[str, Any]:
        """Basic enhancement without AI."""
        # Simple cleanup
        text = raw_text.strip()
        if not text.endswith('.'):
            text += '.'
        
        # Basic category detection
        category = "Other"
        text_lower = text.lower()
        if any(kw in text_lower for kw in ['develop', 'code', 'implement', 'build', 'feature']):
            category = "Development"
        elif any(kw in text_lower for kw in ['test', 'qa', 'verify', 'validate']):
            category = "Testing"
        elif any(kw in text_lower for kw in ['document', 'doc', 'readme', 'wiki']):
            category = "Documentation"
        elif any(kw in text_lower for kw in ['meet', 'call', 'standup', 'sync']):
            category = "Meetings"
        elif any(kw in text_lower for kw in ['review', 'pr', 'pull request']):
            category = "Code Review"
        elif any(kw in text_lower for kw in ['debug', 'fix', 'bug', 'issue']):
            category = "Debugging"
        elif any(kw in text_lower for kw in ['deploy', 'release', 'ci/cd', 'pipeline']):
            category = "Deployment"
        
        # Basic tech detection
        detected_tech = []
        for tech in self.config.technologies:
            if tech.lower() in text_lower:
                detected_tech.append(tech)
        
        return {
            "enhanced_text": text,
            "category": category,
            "technologies": detected_tech[:5],  # Limit to 5
            "duration_hours": None,
            "key_accomplishments": [],
            "next_steps": [],
            "raw_text": raw_text
        }
    
    def generate_weekly_summary(self, entries: List[Dict], week_start: str, week_end: str) -> str:
        """Generate a professional weekly summary."""
        if not entries:
            return "No work entries for this period."
        
        # Prepare data for AI
        entries_text = "\n".join([
            f"- {e['date']}: {e['enhanced_text']} ({e['category']})"
            for e in entries
        ])
        
        prompt = f"""Write a professional weekly work summary for {week_start} to {week_end}.

Entries:
{entries_text}

Write 3-4 paragraphs covering:
1. Overall focus and key achievements
2. Major deliverables completed
3. Technologies and tools used
4. Next week's priorities

Style: Professional, concise, first-person ("I completed...", "I focused on...").
No bullet points. No fluff. 150-250 words total."""
        
        try:
            response = self.client.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                options={"temperature": 0.4}
            )
            return response["message"]["content"].strip()
        except Exception as e:
            return self._fallback_weekly_summary(entries, week_start, week_end)
    
    def generate_monthly_summary(self, entries: List[Dict], month: str) -> str:
        """Generate a comprehensive monthly summary with tech breakdown."""
        if not entries:
            return f"No work entries for {month}."
        
        # Aggregate stats
        categories = {}
        technologies = {}
        total_entries = len(entries)
        
        for e in entries:
            cat = e.get('category', 'Other')
            categories[cat] = categories.get(cat, 0) + 1
            for tech in e.get('technologies', []):
                technologies[tech] = technologies.get(tech, 0) + 1
        
        top_cats = sorted(categories.items(), key=lambda x: x[1], reverse=True)[:5]
        top_tech = sorted(technologies.items(), key=lambda x: x[1], reverse=True)[:10]
        
        entries_text = "\n".join([
            f"- {e['date']}: {e['enhanced_text']}"
            for e in entries[-20:]  # Last 20 entries for context
        ])
        
        prompt = f"""Write a professional monthly work summary for {month}.

Total entries: {total_entries}
Top categories: {', '.join([f'{c}({n})' for c,n in top_cats])}
Top technologies: {', '.join([f'{t}({n})' for t,n in top_tech])}

Recent entries:
{entries_text}

Write 4-5 paragraphs covering:
1. Monthly overview and major themes
2. Key accomplishments and deliverables
3. Technology stack used (reference the top technologies)
4. Category distribution insight
5. Looking ahead - priorities for next month

Style: Professional, reflective, first-person. 250-400 words. No bullet points."""
        
        try:
            response = self.client.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                options={"temperature": 0.4}
            )
            return response["message"]["content"].strip()
        except Exception as e:
            return self._fallback_monthly_summary(entries, month, top_cats, top_tech)
    
    def _fallback_weekly_summary(self, entries: List[Dict], week_start: str, week_end: str) -> str:
        cats = {}
        for e in entries:
            c = e.get('category', 'Other')
            cats[c] = cats.get(c, 0) + 1
        
        top_cat = max(cats.items(), key=lambda x: x[1])[0] if cats else "various tasks"
        
        return (
            f"This week ({week_start} to {week_end}), I focused primarily on {top_cat.lower()}, "
            f"completing {len(entries)} work entries. Key activities included "
            f"{', '.join([e['enhanced_text'][:50] for e in entries[:3]])}. "
            f"Moving into next week, priorities will continue around these areas."
        )
    
    def _fallback_monthly_summary(self, entries: List[Dict], month: str, 
                                   top_cats: List, top_tech: List) -> str:
        cat_str = ", ".join([f"{c}({n})" for c, n in top_cats])
        tech_str = ", ".join([f"{t}({n})" for t, n in top_tech])
        
        return (
            f"In {month}, I logged {len(entries)} work entries across {cat_str}. "
            f"Primary technologies used: {tech_str}. "
            f"The month centered on {top_cats[0][0].lower() if top_cats else 'core responsibilities'} "
            f"with significant progress on deliverables. "
            f"Next month will build on this foundation with continued focus on key priorities."
        )


def test_ollama_connection(model: str = None) -> bool:
    """Fast check (<2s) to see if Ollama server is reachable without running inference."""
    config = get_config()
    try:
        client = ollama.Client(host=config.ollama_url, timeout=2.0)
        client.list()
        return True
    except Exception:
        return False