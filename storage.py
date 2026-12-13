"""Excel storage for work tracker with neat formatting."""
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side, numbers
from openpyxl.utils import get_column_letter
from pathlib import Path
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
import json
from config import get_config


class WorkTrackerStorage:
    """Manages Excel workbook for work tracking."""
    
    SHEET_DAILY = "Daily Log"
    SHEET_WEEKLY = "Weekly Summaries"
    SHEET_MONTHLY = "Monthly Summaries"
    SHEET_NEXT_DAY = "Next Day Tasks"
    
    def __init__(self, file_path: Path = None):
        self.config = get_config()
        self.file_path = file_path or self.config.excel_file
        self.wb = None
        self._init_workbook()
    
    def _init_workbook(self):
        """Create or load workbook with all sheets."""
        if self.file_path.exists():
            self.wb = openpyxl.load_workbook(self.file_path)
        else:
            self.wb = openpyxl.Workbook()
            self._create_sheets()
        self._ensure_sheets()
    
    def _create_sheets(self):
        """Create all required sheets with headers."""
        # Daily Log
        ws = self.wb.active
        ws.title = self.SHEET_DAILY
        self._setup_daily_sheet(ws)
        
        # Weekly Summaries
        ws_weekly = self.wb.create_sheet(self.SHEET_WEEKLY)
        self._setup_weekly_sheet(ws_weekly)
        
        # Monthly Summaries
        ws_monthly = self.wb.create_sheet(self.SHEET_MONTHLY)
        self._setup_monthly_sheet(ws_monthly)
        
        # Next Day Tasks
        ws_next = self.wb.create_sheet(self.SHEET_NEXT_DAY)
        self._setup_next_day_sheet(ws_next)
    
    def _ensure_sheets(self):
        """Ensure all sheets exist (for existing files)."""
        for sheet_name, setup_func in [
            (self.SHEET_DAILY, self._setup_daily_sheet),
            (self.SHEET_WEEKLY, self._setup_weekly_sheet),
            (self.SHEET_MONTHLY, self._setup_monthly_sheet),
            (self.SHEET_NEXT_DAY, self._setup_next_day_sheet),
        ]:
            if sheet_name not in self.wb.sheetnames:
                ws = self.wb.create_sheet(sheet_name)
                setup_func(ws)
    
    def _get_style(self):
        """Common styles."""
        return {
            'header_font': Font(bold=True, color="FFFFFF", size=11),
            'header_fill': PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid"),
            'header_align': Alignment(horizontal="center", vertical="center", wrap_text=True),
            'cell_align': Alignment(vertical="top", wrap_text=True),
            'date_align': Alignment(horizontal="center", vertical="center"),
            'thin_border': Border(
                left=Side(style="thin"), right=Side(style="thin"),
                top=Side(style="thin"), bottom=Side(style="thin")
            ),
            'category_fills': {
                'Development': PatternFill(start_color="D6E4F0", end_color="D6E4F0", fill_type="solid"),
                'Testing': PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid"),
                'Documentation': PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid"),
                'Meetings': PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid"),
                'Code Review': PatternFill(start_color="E4DFEC", end_color="E4DFEC", fill_type="solid"),
                'Debugging': PatternFill(start_color="F8CBAD", end_color="F8CBAD", fill_type="solid"),
                'Deployment': PatternFill(start_color="D9E2F3", end_color="D9E2F3", fill_type="solid"),
            }
        }
    
    def _apply_header_style(self, ws, row: int, max_col: int):
        style = self._get_style()
        for col in range(1, max_col + 1):
            cell = ws.cell(row=row, column=col)
            cell.font = style['header_font']
            cell.fill = style['header_fill']
            cell.alignment = style['header_align']
            cell.border = style['thin_border']
    
    def _apply_cell_style(self, ws, row: int, max_col: int, category: str = None):
        style = self._get_style()
        for col in range(1, max_col + 1):
            cell = ws.cell(row=row, column=col)
            cell.alignment = style['cell_align']
            cell.border = style['thin_border']
            if category and col == 3:  # Category column
                fill = style['category_fills'].get(category)
                if fill:
                    cell.fill = fill
    
    def _setup_daily_sheet(self, ws):
        headers = [
            "Date", "Day", "Category", "Work Description",
            "Technologies", "Duration (hrs)", "Key Accomplishments",
            "Next Steps", "Raw Input", "Entry Time"
        ]
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)
        self._apply_header_style(ws, 1, len(headers))
        
        # Column widths
        widths = [12, 10, 16, 50, 25, 12, 35, 30, 30, 18]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        
        # Freeze panes
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = f"A1:J1"
    
    def _setup_weekly_sheet(self, ws):
        headers = ["Week Start", "Week End", "Summary", "Total Entries", "Categories", "Generated"]
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)
        self._apply_header_style(ws, 1, len(headers))
        
        widths = [12, 12, 80, 14, 40, 18]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
    
    def _setup_monthly_sheet(self, ws):
        headers = ["Month", "Summary", "Total Entries", "Top Categories", "Top Technologies", "Generated"]
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)
        self._apply_header_style(ws, 1, len(headers))
        
        widths = [12, 100, 14, 40, 50, 18]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
    
    def _setup_next_day_sheet(self, ws):
        headers = ["Date", "Planned Task", "Category", "Priority", "Notes", "Created", "Completed"]
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)
        self._apply_header_style(ws, 1, len(headers))
        
        widths = [12, 50, 16, 12, 30, 18, 12]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
    
    def _get_next_row(self, ws) -> int:
        return ws.max_row + 1
    
    def add_daily_entry(self, entry: Dict[str, Any]) -> int:
        """Add a daily work entry."""
        ws = self.wb[self.SHEET_DAILY]
        row = self._get_next_row(ws)
        
        # Prepare data
        entry_date = entry.get('date', datetime.now().strftime("%Y-%m-%d"))
        day_name = datetime.strptime(entry_date, "%Y-%m-%d").strftime("%A")
        
        technologies = entry.get('technologies', [])
        tech_str = ", ".join(technologies) if technologies else ""
        
        accomplishments = entry.get('key_accomplishments', [])
        acc_str = "; ".join(accomplishments) if accomplishments else ""
        
        next_steps = entry.get('next_steps', [])
        ns_str = "; ".join(next_steps) if next_steps else ""
        
        data = [
            entry_date,
            day_name,
            entry.get('category', 'Other'),
            entry.get('enhanced_text', ''),
            tech_str,
            entry.get('duration_hours'),
            acc_str,
            ns_str,
            entry.get('raw_text', ''),
            datetime.now().strftime("%H:%M")
        ]
        
        for col, value in enumerate(data, 1):
            cell = ws.cell(row=row, column=col, value=value)
            if col == 1:  # Date
                cell.number_format = 'YYYY-MM-DD'
                cell.alignment = self._get_style()['date_align']
            elif col == 6 and value is not None:  # Duration
                cell.number_format = '0.0'
        
        self._apply_cell_style(ws, row, len(data), entry.get('category'))
        
        # Adjust row height
        ws.row_dimensions[row].height = max(30, min(120, len(entry.get('enhanced_text', '')) * 0.25 + 20))
        
        self.save()
        return row
    
    def add_next_day_task(self, task: Dict[str, Any]) -> int:
        """Add a next-day task."""
        ws = self.wb[self.SHEET_NEXT_DAY]
        row = self._get_next_row(ws)
        
        data = [
            task.get('date', (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")),
            task.get('task', ''),
            task.get('category', 'Other'),
            task.get('priority', 'Medium'),
            task.get('notes', ''),
            datetime.now().strftime("%Y-%m-%d %H:%M"),
            "No"
        ]
        
        for col, value in enumerate(data, 1):
            cell = ws.cell(row=row, column=col, value=value)
            if col == 1:
                cell.number_format = 'YYYY-MM-DD'
                cell.alignment = self._get_style()['date_align']
            elif col == 7:
                cell.alignment = self._get_style()['date_align']
        
        self._apply_cell_style(ws, row, len(data), task.get('category'))
        self.save()
        return row
    
    def mark_next_day_completed(self, task_date: str, task_text: str):
        """Mark a next-day task as completed."""
        ws = self.wb[self.SHEET_NEXT_DAY]
        for row in range(2, ws.max_row + 1):
            if (ws.cell(row=row, column=1).value == task_date and
                ws.cell(row=row, column=2).value == task_text):
                ws.cell(row=row, column=7, value="Yes")
                self.save()
                return True
        return False
    
    def get_entries_for_period(self, start_date: str, end_date: str) -> List[Dict]:
        """Get all daily entries within date range."""
        ws = self.wb[self.SHEET_DAILY]
        entries = []
        
        for row in range(2, ws.max_row + 1):
            cell_date = ws.cell(row=row, column=1).value
            if not cell_date:
                continue
            
            # Normalize date
            if isinstance(cell_date, datetime):
                cell_date = cell_date.strftime("%Y-%m-%d")
            elif isinstance(cell_date, date):
                cell_date = cell_date.strftime("%Y-%m-%d")
            
            if start_date <= cell_date <= end_date:
                entries.append({
                    'date': cell_date,
                    'day': ws.cell(row=row, column=2).value,
                    'category': ws.cell(row=row, column=3).value,
                    'enhanced_text': ws.cell(row=row, column=4).value,
                    'technologies': [t.strip() for t in (ws.cell(row=row, column=5).value or "").split(",") if t.strip()],
                    'duration_hours': ws.cell(row=row, column=6).value,
                    'key_accomplishments': [a.strip() for a in (ws.cell(row=row, column=7).value or "").split(";") if a.strip()],
                    'next_steps': [n.strip() for n in (ws.cell(row=row, column=8).value or "").split(";") if n.strip()],
                    'raw_text': ws.cell(row=row, column=9).value,
                })
        return entries
    
    def get_weekly_entries(self, week_start: str) -> List[Dict]:
        """Get entries for a week (Mon-Sun)."""
        start = datetime.strptime(week_start, "%Y-%m-%d")
        end = start + timedelta(days=6)
        return self.get_entries_for_period(week_start, end.strftime("%Y-%m-%d"))
    
    def get_monthly_entries(self, year: int, month: int) -> List[Dict]:
        """Get entries for a month."""
        start = date(year, month, 1)
        if month == 12:
            end = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            end = date(year, month + 1, 1) - timedelta(days=1)
        return self.get_entries_for_period(start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d"))
    
    def add_weekly_summary(self, week_start: str, week_end: str, summary: str, entries: List[Dict]):
        """Add weekly summary."""
        ws = self.wb[self.SHEET_WEEKLY]
        row = self._get_next_row(ws)
        
        # Count categories
        cats = {}
        for e in entries:
            c = e.get('category', 'Other')
            cats[c] = cats.get(c, 0) + 1
        cat_str = ", ".join([f"{k}({v})" for k, v in sorted(cats.items())])
        
        data = [
            week_start,
            week_end,
            summary,
            len(entries),
            cat_str,
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ]
        
        for col, value in enumerate(data, 1):
            cell = ws.cell(row=row, column=col, value=value)
            if col in (1, 2):
                cell.number_format = 'YYYY-MM-DD'
                cell.alignment = self._get_style()['date_align']
            elif col == 3:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        
        ws.row_dimensions[row].height = max(60, min(300, len(summary) * 0.3 + 20))
        self.save()
    
    def add_monthly_summary(self, month: str, summary: str, entries: List[Dict]):
        """Add monthly summary."""
        ws = self.wb[self.SHEET_MONTHLY]
        row = self._get_next_row(ws)
        
        cats = {}
        techs = {}
        for e in entries:
            c = e.get('category', 'Other')
            cats[c] = cats.get(c, 0) + 1
            for t in e.get('technologies', []):
                techs[t] = techs.get(t, 0) + 1
        
        cat_str = ", ".join([f"{k}({v})" for k, v in sorted(cats.items(), key=lambda x: -x[1])[:5]])
        tech_str = ", ".join([f"{k}({v})" for k, v in sorted(techs.items(), key=lambda x: -x[1])[:10]])
        
        data = [
            month,
            summary,
            len(entries),
            cat_str,
            tech_str,
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ]
        
        for col, value in enumerate(data, 1):
            cell = ws.cell(row=row, column=col, value=value)
            if col == 1:
                cell.alignment = self._get_style()['date_align']
            elif col == 2:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        
        ws.row_dimensions[row].height = max(80, min(400, len(summary) * 0.3 + 30))
        self.save()
    
    def get_latest_weekly_summary(self, week_start: str) -> Optional[str]:
        """Check if weekly summary exists."""
        ws = self.wb[self.SHEET_WEEKLY]
        for row in range(2, ws.max_row + 1):
            if ws.cell(row=row, column=1).value == week_start:
                return ws.cell(row=row, column=3).value
        return None
    
    def get_latest_monthly_summary(self, month: str) -> Optional[str]:
        """Check if monthly summary exists."""
        ws = self.wb[self.SHEET_MONTHLY]
        for row in range(2, ws.max_row + 1):
            if ws.cell(row=row, column=1).value == month:
                return ws.cell(row=row, column=2).value
        return None
    
    def get_pending_next_day_tasks(self, for_date: str = None) -> List[Dict]:
        """Get uncompleted next-day tasks."""
        ws = self.wb[self.SHEET_NEXT_DAY]
        tasks = []
        for row in range(2, ws.max_row + 1):
            if ws.cell(row=row, column=7).value != "Yes":
                task_date = ws.cell(row=row, column=1).value
                if isinstance(task_date, datetime):
                    task_date = task_date.strftime("%Y-%m-%d")
                elif isinstance(task_date, date):
                    task_date = task_date.strftime("%Y-%m-%d")
                
                if for_date is None or task_date == for_date:
                    tasks.append({
                        'date': task_date,
                        'task': ws.cell(row=row, column=2).value,
                        'category': ws.cell(row=row, column=3).value,
                        'priority': ws.cell(row=row, column=4).value,
                        'notes': ws.cell(row=row, column=5).value,
                    })
        return tasks
    
    def get_stats(self) -> Dict[str, Any]:
        """Get overall statistics."""
        ws = self.wb[self.SHEET_DAILY]
        total_entries = max(0, ws.max_row - 1)
        
        cats = {}
        techs = {}
        dates = set()
        
        for row in range(2, ws.max_row + 1):
            cat = ws.cell(row=row, column=3).value
            if cat:
                cats[cat] = cats.get(cat, 0) + 1
            
            tech_cell = ws.cell(row=row, column=5).value
            if tech_cell:
                for t in tech_cell.split(","):
                    t = t.strip()
                    if t:
                        techs[t] = techs.get(t, 0) + 1
            
            d = ws.cell(row=row, column=1).value
            if d:
                if isinstance(d, datetime):
                    dates.add(d.strftime("%Y-%m-%d"))
                elif isinstance(d, date):
                    dates.add(d.strftime("%Y-%m-%d"))
                else:
                    dates.add(str(d))
        
        return {
            'total_entries': total_entries,
            'unique_days': len(dates),
            'categories': dict(sorted(cats.items(), key=lambda x: -x[1])),
            'technologies': dict(sorted(techs.items(), key=lambda x: -x[1])[:15]),
            'date_range': (min(dates), max(dates)) if dates else (None, None)
        }
    
    def save(self):
        """Save workbook."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self.wb.save(self.file_path)

    def clear_all(self):
        """Delete the existing Excel file and re-initialize an empty workbook."""
        if self.file_path.exists():
            self.file_path.unlink()
        self.wb = openpyxl.Workbook()
        self._create_sheets()
        self.save()

    def delete_daily_entry(self, date_str: str, enhanced_text: str) -> bool:
        """Delete the first matching entry from Daily Log and save."""
        ws = self.wb[self.SHEET_DAILY]
        for row_idx in range(2, ws.max_row + 1):
            d = ws.cell(row=row_idx, column=1).value
            row_date = d.strftime("%Y-%m-%d") if isinstance(d, (datetime, date)) else str(d or "")
            row_text = str(ws.cell(row=row_idx, column=4).value or "")
            if row_date == date_str and row_text == enhanced_text:
                ws.delete_rows(row_idx, 1)
                self.save()
                return True
        return False