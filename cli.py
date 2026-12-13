"""CLI interface for Work Tracker."""
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional
import argparse

from config import get_config
from storage import WorkTrackerStorage
from ai_enhancer import WorkEntryEnhancer, test_ollama_connection


def get_next_work_day(target_date: date) -> date:
    """Get next work day (Mon-Fri)."""
    if target_date.weekday() == 4:  # Friday
        return target_date + timedelta(days=3)  # Monday
    elif target_date.weekday() == 5:  # Saturday
        return target_date + timedelta(days=2)  # Monday
    elif target_date.weekday() == 6:  # Sunday
        return target_date + timedelta(days=1)  # Monday
    else:
        return target_date + timedelta(days=1)


class WorkTrackerCLI:
    """Command-line interface for work tracking."""
    
    def __init__(self):
        self.config = get_config()
        self.storage = WorkTrackerStorage()
        self.enhancer = WorkEntryEnhancer()
        self.ollama_ok = test_ollama_connection()
    
    def run(self, args):
        """Main entry point."""
        if args.command == "log":
            self.log_work(args.text, args.date)
        elif args.command == "log-past":
            self.log_past_work(args.text, args.date)
        elif args.command == "plan":
            self.plan_next_day(args.text, args.category, args.priority, args.notes)
        elif args.command == "weekly":
            self.show_weekly(args.week_start)
        elif args.command == "monthly":
            self.show_monthly(args.year, args.month)
        elif args.command == "history":
            self.show_history(args.days, args.category, args.work_days_only)
        elif args.command == "stats":
            self.show_stats()
        elif args.command == "summarize-week":
            self.generate_weekly(args.week_start)
        elif args.command == "summarize-month":
            self.generate_monthly(args.year, args.month)
        else:
            self.interactive()
    
    def log_work(self, text: str = None, date_str: str = None):
        """Log today's work."""
        target_date = date_str or date.today().strftime("%Y-%m-%d")
        day_name = datetime.strptime(target_date, "%Y-%m-%d").strftime("%A")
        
        print(f"\n📝 Logging work for {day_name}, {target_date}")
        
        if not text:
            print("Enter your work (press Ctrl+D / Ctrl+Z when done):")
            try:
                lines = []
                while True:
                    line = input()
                    lines.append(line)
            except EOFError:
                text = "\n".join(lines).strip()
        
        if not text:
            print("❌ No input provided.")
            return
        
        print("✨ Enhancing with AI..." if self.ollama_ok else "📝 Processing...")
        enhanced = self.enhancer.enhance_entry(text, target_date)
        enhanced['date'] = target_date
        
        # Show preview
        print(f"\n📋 Preview:")
        print(f"   Category: {enhanced['category']}")
        print(f"   Enhanced: {enhanced['enhanced_text']}")
        if enhanced['technologies']:
            print(f"   Tech: {', '.join(enhanced['technologies'])}")
        if enhanced['key_accomplishments']:
            print(f"   Accomplishments: {', '.join(enhanced['key_accomplishments'])}")
        
        confirm = input("\nSave? (Y/n): ").strip().lower()
        if confirm in ('', 'y', 'yes'):
            row = self.storage.add_daily_entry(enhanced)
            print(f"✅ Saved to row {row}")
            
            # Ask for next day only if logging for today
            if target_date == date.today().strftime("%Y-%m-%d"):
                self._prompt_next_day()
        else:
            print("❌ Cancelled.")
    
    def log_past_work(self, text: str = None, date_str: str = None):
        """Log work for a past date (within 7 days)."""
        if not date_str:
            # Default to yesterday
            yesterday = date.today() - timedelta(days=1)
            date_str = yesterday.strftime("%Y-%m-%d")
        
        target_date = date_str
        target_dt = datetime.strptime(target_date, "%Y-%m-%d").date()
        day_name = target_dt.strftime("%A")
        days_ago = (date.today() - target_dt).days
        
        # Validate: within 7 days, not future
        if days_ago < 0:
            print("❌ Cannot log for future dates.")
            return
        if days_ago > 7:
            print("❌ Can only log for past 7 days.")
            return
        if target_dt.weekday() >= 5:
            print(f"⚠️  {day_name} is a weekend. Continue anyway? (y/N): ", end="")
            if input().strip().lower() not in ('y', 'yes'):
                print("Cancelled.")
                return
        
        print(f"\n📝 Logging work for {day_name}, {target_date} ({days_ago} day{'s' if days_ago != 1 else ''} ago)")
        
        if not text:
            print("Enter your work (press Ctrl+D / Ctrl+Z when done):")
            try:
                lines = []
                while True:
                    line = input()
                    lines.append(line)
            except EOFError:
                text = "\n".join(lines).strip()
        
        if not text:
            print("❌ No input provided.")
            return
        
        print("✨ Enhancing with AI..." if self.ollama_ok else "📝 Processing...")
        enhanced = self.enhancer.enhance_entry(text, target_date)
        enhanced['date'] = target_date
        
        # Show preview
        print(f"\n📋 Preview:")
        print(f"   Category: {enhanced['category']}")
        print(f"   Enhanced: {enhanced['enhanced_text']}")
        if enhanced['technologies']:
            print(f"   Tech: {', '.join(enhanced['technologies'])}")
        if enhanced['key_accomplishments']:
            print(f"   Accomplishments: {', '.join(enhanced['key_accomplishments'])}")
        
        confirm = input("\nSave? (Y/n): ").strip().lower()
        if confirm in ('', 'y', 'yes'):
            row = self.storage.add_daily_entry(enhanced)
            print(f"✅ Saved to row {row}")
        else:
            print("❌ Cancelled.")
    
    def _prompt_next_day(self):
        """Prompt for next work day task."""
        print("\n" + "="*50)
        next_work_day = get_next_work_day(date.today())
        next_work_day_str = next_work_day.strftime("%Y-%m-%d")
        next_work_day_name = next_work_day.strftime("%A")
        next_task = input(f"📅 What's your main task for {next_work_day_name} ({next_work_day_str})? (Enter to skip): ").strip()
        if next_task:
            category = input(f"Category [{self.config.categories[0]}]: ").strip() or self.config.categories[0]
            priority = input("Priority [Medium]: ").strip() or "Medium"
            notes = input("Notes (optional): ").strip()
            
            task = {
                'date': next_work_day_str,
                'task': next_task,
                'category': category,
                'priority': priority,
                'notes': notes
            }
            self.storage.add_next_day_task(task)
            print(f"✅ Added to {next_work_day_name}'s plan ({next_work_day_str})")
    
    def plan_next_day(self, text: str = None, category: str = None, priority: str = None, notes: str = None):
        """Add a next work day task."""
        next_work_day = get_next_work_day(date.today())
        next_work_day_str = next_work_day.strftime("%Y-%m-%d")
        next_work_day_name = next_work_day.strftime("%A")
        
        if not text:
            text = input(f"Task for {next_work_day_name} ({next_work_day_str}): ").strip()
        
        if not text:
            print("❌ No task provided.")
            return
        
        task = {
            'date': next_work_day_str,
            'task': text,
            'category': category or self.config.categories[0],
            'priority': priority or "Medium",
            'notes': notes or ""
        }
        self.storage.add_next_day_task(task)
        print(f"✅ Added to {next_work_day_name}'s plan ({next_work_day_str})")
    
    def show_weekly(self, week_start: str = None):
        """Show weekly summary."""
        if not week_start:
            today = date.today()
            week_start = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")
        
        week_start_dt = datetime.strptime(week_start, "%Y-%m-%d")
        week_end_dt = week_start_dt + timedelta(days=6)
        week_end = week_end_dt.strftime("%Y-%m-%d")
        
        entries = self.storage.get_entries_for_period(week_start, week_end)
        
        print(f"\n📊 Weekly Summary: {week_start} to {week_end}")
        print(f"Entries: {len(entries)}")
        
        if not entries:
            print("No entries for this week.")
            return
        
        # Group by day
        from collections import defaultdict
        by_day = defaultdict(list)
        for e in entries:
            by_day[e['date']].append(e)
        
        for day in sorted(by_day.keys()):
            day_obj = datetime.strptime(day, "%Y-%m-%d")
            day_name = day_obj.strftime("%A")
            print(f"\n  {day_name} ({day}) — {len(by_day[day])} entries:")
            for e in by_day[day]:
                tech = f" [{', '.join(e['technologies'])}]" if e['technologies'] else ""
                print(f"    • {e['category']}: {e['enhanced_text']}{tech}")
        
        # Show or generate summary
        existing = self.storage.get_latest_weekly_summary(week_start)
        if existing:
            print(f"\n📝 Summary:\n{existing}")
        else:
            gen = input("\nGenerate AI summary? (Y/n): ").strip().lower()
            if gen in ('', 'y', 'yes'):
                print("🤖 Generating...")
                summary = self.enhancer.generate_weekly_summary(entries, week_start, week_end)
                self.storage.add_weekly_summary(week_start, week_end, summary, entries)
                print(f"\n{summary}")
    
    def show_monthly(self, year: int = None, month: int = None):
        """Show monthly summary."""
        if not year or not month:
            today = date.today()
            year = today.year
            month = today.month
        
        month_str = f"{year}-{month:02d}"
        entries = self.storage.get_monthly_entries(year, month)
        
        print(f"\n📈 Monthly Summary: {month_str}")
        print(f"Entries: {len(entries)}")
        
        if not entries:
            print("No entries for this month.")
            return
        
        # Stats
        from collections import Counter
        cats = Counter(e['category'] for e in entries)
        techs = Counter()
        for e in entries:
            techs.update(e.get('technologies', []))
        
        print("\nCategories:")
        for cat, count in cats.most_common():
            print(f"  • {cat}: {count}")
        
        print("\nTop Technologies:")
        for tech, count in techs.most_common(10):
            print(f"  • {tech}: {count}")
        
        existing = self.storage.get_latest_monthly_summary(month_str)
        if existing:
            print(f"\n📝 Summary:\n{existing}")
        else:
            gen = input("\nGenerate AI summary? (Y/n): ").strip().lower()
            if gen in ('', 'y', 'yes'):
                print("🤖 Generating...")
                summary = self.enhancer.generate_monthly_summary(entries, datetime(year, month, 1).strftime("%B %Y"))
                self.storage.add_monthly_summary(month_str, summary, entries)
                print(f"\n{summary}")
    
    def show_history(self, days: int = 30, category: str = None, work_days_only: bool = False):
        """Show recent history."""
        end = date.today()
        start = end - timedelta(days=days)
        
        entries = self.storage.get_entries_for_period(
            start.strftime("%Y-%m-%d"),
            end.strftime("%Y-%m-%d")
        )
        
        if category:
            entries = [e for e in entries if e['category'].lower() == category.lower()]
        
        if work_days_only:
            entries = [e for e in entries if datetime.strptime(e['date'], "%Y-%m-%d").weekday() < 5]
        
        entries.sort(key=lambda x: x['date'], reverse=True)
        
        filter_str = ""
        if category:
            filter_str += f", category: {category}"
        if work_days_only:
            filter_str += ", work days only"
        
        print(f"\n📜 History: Last {days} days ({len(entries)} entries){filter_str}")
        
        for e in entries:
            day_obj = datetime.strptime(e['date'], "%Y-%m-%d")
            day_name = day_obj.strftime("%a")
            is_weekend = day_obj.weekday() >= 5
            weekend_marker = " (weekend)" if is_weekend else ""
            tech = f" [{', '.join(e['technologies'])}]" if e['technologies'] else ""
            print(f"  {e['date']} ({day_name}){weekend_marker} — {e['category']}: {e['enhanced_text']}{tech}")
    
    def show_stats(self):
        """Show overall statistics."""
        stats = self.storage.get_stats()
        
        print("\n📊 Work Tracker Statistics")
        print("=" * 40)
        print(f"Total Entries: {stats['total_entries']}")
        print(f"Days Tracked: {stats['unique_days']}")
        if stats['date_range'][0]:
            print(f"Date Range: {stats['date_range'][0]} to {stats['date_range'][1]}")
        
        print("\nCategories:")
        for cat, count in stats['categories'].items():
            print(f"  • {cat}: {count}")
        
        print("\nTop Technologies:")
        for tech, count in list(stats['technologies'].items())[:15]:
            print(f"  • {tech}: {count}")
    
    def generate_weekly(self, week_start: str = None):
        """Force generate weekly summary."""
        if not week_start:
            today = date.today()
            week_start = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")
        
        week_start_dt = datetime.strptime(week_start, "%Y-%m-%d")
        week_end = (week_start_dt + timedelta(days=6)).strftime("%Y-%m-%d")
        
        entries = self.storage.get_entries_for_period(week_start, week_end)
        if not entries:
            print("No entries for this week.")
            return
        
        print("🤖 Generating weekly summary...")
        summary = self.enhancer.generate_weekly_summary(entries, week_start, week_end)
        self.storage.add_weekly_summary(week_start, week_end, summary, entries)
        print(f"\n{summary}")
    
    def generate_monthly(self, year: int = None, month: int = None):
        """Force generate monthly summary."""
        if not year or not month:
            today = date.today()
            year = today.year
            month = today.month
        
        month_str = f"{year}-{month:02d}"
        entries = self.storage.get_monthly_entries(year, month)
        if not entries:
            print("No entries for this month.")
            return
        
        print("🤖 Generating monthly summary...")
        summary = self.enhancer.generate_monthly_summary(entries, datetime(year, month, 1).strftime("%B %Y"))
        self.storage.add_monthly_summary(month_str, summary, entries)
        print(f"\n{summary}")
    
    def interactive(self):
        """Interactive menu."""
        print("\n" + "=" * 50)
        print("📋 WORK TRACKER — Interactive Mode (Mon-Fri)")
        print("=" * 50)
        
        if not self.ollama_ok:
            print("⚠️  Ollama not connected — using fallback enhancement")
        
        while True:
            today_info = get_next_work_day(date.today())
            today = date.today()
            print(f"\nToday: {today.strftime('%A, %Y-%m-%d')} | Next work day: {today_info.strftime('%A, %Y-%m-%d')}")
            
            print("\nOptions:")
            print("  1. Log today's work")
            print("  2. Log past day (yesterday / past week)")
            print("  3. Plan next work day's task")
            print("  4. View weekly summary (Mon-Fri)")
            print("  5. View monthly summary")
            print("  6. Browse history")
            print("  7. Show statistics")
            print("  8. Generate weekly summary")
            print("  9. Generate monthly summary")
            print("  10. Exit")
            
            choice = input("\nChoose (1-10): ").strip()
            
            if choice == "1":
                self.log_work()
            elif choice == "2":
                date_input = input("Date (YYYY-MM-DD) [yesterday]: ").strip()
                self.log_past_work(date_str=date_input if date_input else None)
            elif choice == "3":
                self.plan_next_day()
            elif choice == "4":
                self.show_weekly()
            elif choice == "5":
                self.show_monthly()
            elif choice == "6":
                days = input("Days to show [30]: ").strip()
                work_only = input("Work days only? (Y/n): ").strip().lower() in ('', 'y', 'yes')
                self.show_history(int(days) if days.isdigit() else 30, work_days_only=work_only)
            elif choice == "7":
                self.show_stats()
            elif choice == "8":
                self.generate_weekly()
            elif choice == "9":
                self.generate_monthly()
            elif choice in ("10", "q", "quit", "exit"):
                print("👋 Goodbye!")
                break
            else:
                print("Invalid choice.")


def main():
    parser = argparse.ArgumentParser(description="Work Tracker - Daily work logging with AI enhancement")
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Log work
    p_log = subparsers.add_parser('log', help='Log today\'s work')
    p_log.add_argument('text', nargs='?', help='Work description (omit for interactive)')
    p_log.add_argument('--date', help='Date (YYYY-MM-DD), default: today')
    
    # Plan next day
    p_plan = subparsers.add_parser('plan', help='Plan tomorrow\'s task')
    p_plan.add_argument('text', nargs='?', help='Task description')
    p_plan.add_argument('--category', default='Development')
    p_plan.add_argument('--priority', default='Medium', choices=['High', 'Medium', 'Low'])
    p_plan.add_argument('--notes', default='')
    
    # Weekly
    p_week = subparsers.add_parser('weekly', help='View weekly summary')
    p_week.add_argument('--week-start', help='Week start date (YYYY-MM-DD), default: this week')
    
    # Monthly
    p_month = subparsers.add_parser('monthly', help='View monthly summary')
    p_month.add_argument('--year', type=int, help='Year, default: current')
    p_month.add_argument('--month', type=int, help='Month (1-12), default: current')
    
    # History
    p_hist = subparsers.add_parser('history', help='Browse history')
    p_hist.add_argument('--days', type=int, default=30, help='Days back to show')
    p_hist.add_argument('--category', help='Filter by category')
    p_hist.add_argument('--work-days-only', action='store_true', help='Show only Mon-Fri entries')
    
    # Log for past date
    p_log_past = subparsers.add_parser('log-past', help='Log work for a past date (within 7 days)')
    p_log_past.add_argument('text', nargs='?', help='Work description')
    p_log_past.add_argument('--date', help='Date (YYYY-MM-DD), default: yesterday')
    
    # Stats
    subparsers.add_parser('stats', help='Show statistics')
    
    # Generate summaries
    p_gen_week = subparsers.add_parser('summarize-week', help='Generate weekly summary')
    p_gen_week.add_argument('--week-start', help='Week start date (YYYY-MM-DD)')
    
    p_gen_month = subparsers.add_parser('summarize-month', help='Generate monthly summary')
    p_gen_month.add_argument('--year', type=int)
    p_gen_month.add_argument('--month', type=int)
    
    args = parser.parse_args()
    
    cli = WorkTrackerCLI()
    
    if args.command:
        cli.run(args)
    else:
        cli.interactive()


if __name__ == "__main__":
    main()