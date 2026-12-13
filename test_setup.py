"""Test script to verify Work Tracker setup."""
import sys
from pathlib import Path
from datetime import date, timedelta


def test_imports():
    """Test all required imports."""
    print("Testing imports...")
    
    try:
        import streamlit
        print(f"  [OK] streamlit {streamlit.__version__}")
    except ImportError as e:
        print(f"  [FAIL] streamlit: {e}")
        return False
    
    try:
        import openpyxl
        print(f"  [OK] openpyxl {openpyxl.__version__}")
    except ImportError as e:
        print(f"  [FAIL] openpyxl: {e}")
        return False
    
    try:
        import pandas
        print(f"  [OK] pandas {pandas.__version__}")
    except ImportError as e:
        print(f"  [FAIL] pandas: {e}")
        return False
    
    try:
        import ollama
        print(f"  [OK] ollama (version detected)")
    except ImportError as e:
        print(f"  [FAIL] ollama: {e}")
        return False
    
    try:
        from dateutil import parser
        print(f"  [OK] python-dateutil")
    except ImportError as e:
        print(f"  [FAIL] python-dateutil: {e}")
        return False
    
    return True


def test_ollama():
    """Test Ollama connection."""
    print("\nTesting Ollama connection...")
    import ollama
    
    try:
        client = ollama.Client(host="http://localhost:11434")
        models = client.list()
        model_list = models.get("models", [])
        print(f"  [OK] Ollama running with {len(model_list)} model(s)")
        for m in model_list:
            size_gb = m.get('size', 0) / 1e9
            print(f"      * {m['name']} ({size_gb:.1f}GB)")
        return True
    except Exception as e:
        print(f"  [WARN] Ollama not available: {e}")
        print("      AI enhancement will use fallback mode")
        print("      Run: ollama serve")
        print("      Run: ollama pull llama3.1:8b")
        return True  # Not a hard failure


def test_modules():
    """Test local modules."""
    print("\nTesting local modules...")
    
    try:
        from config import get_config
        config = get_config()
        print(f"  [OK] config loaded")
        print(f"      Data dir: {config.data_dir}")
        print(f"      Excel: {config.excel_file}")
        print(f"      Model: {config.llm_model}")
        print(f"      Categories: {len(config.categories)}")
        print(f"      Technologies: {len(config.technologies)}")
    except Exception as e:
        print(f"  [FAIL] config: {e}")
        return False
    
    try:
        from storage import WorkTrackerStorage
        storage = WorkTrackerStorage()
        stats = storage.get_stats()
        print(f"  [OK] storage initialized")
        print(f"      Total entries: {stats['total_entries']}")
        print(f"      Days tracked: {stats['unique_days']}")
    except Exception as e:
        print(f"  [FAIL] storage: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    try:
        from ai_enhancer import WorkEntryEnhancer
        enhancer = WorkEntryEnhancer()
        print(f"  [OK] AI enhancer ready (model: {enhancer.model})")
    except Exception as e:
        print(f"  [FAIL] AI enhancer: {e}")
        return False
    
    return True


def test_pipeline():
    """Test the full pipeline with a sample entry."""
    print("\nTesting pipeline...")
    
    try:
        from storage import WorkTrackerStorage
        from ai_enhancer import WorkEntryEnhancer
        from config import get_config
        
        storage = WorkTrackerStorage()
        enhancer = WorkEntryEnhancer()
        
        # Test enhancement
        test_text = "Fixed the login bug in auth module, wrote unit tests for new API endpoints, reviewed PR #234"
        print(f"  Input: {test_text[:60]}...")
        
        enhanced = enhancer.enhance_entry(test_text, date.today().strftime("%Y-%m-%d"))
        print(f"  Enhanced: {enhanced['enhanced_text'][:60]}...")
        print(f"  Category: {enhanced['category']}")
        print(f"  Technologies: {enhanced['technologies']}")
        
        # Test storage
        enhanced['date'] = date.today().strftime("%Y-%m-%d")
        row = storage.add_daily_entry(enhanced)
        print(f"  [OK] Saved to row {row}")
        
        # Test retrieval
        entries = storage.get_entries_for_period(
            date.today().strftime("%Y-%m-%d"),
            date.today().strftime("%Y-%m-%d")
        )
        print(f"  [OK] Retrieved {len(entries)} entry(ies)")
        
        # Test next day
        storage.add_next_day_task({
            'date': (date.today() + timedelta(days=1)).strftime("%Y-%m-%d"),
            'task': 'Deploy fix to staging',
            'category': 'Deployment',
            'priority': 'High',
            'notes': 'Related to login fix'
        })
        print(f"  [OK] Next-day task added")
        
        return True
    except Exception as e:
        print(f"  [FAIL] Pipeline error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_summaries():
    """Test summary generation."""
    print("\nTesting summary generation...")
    
    try:
        from storage import WorkTrackerStorage
        from ai_enhancer import WorkEntryEnhancer
        from config import get_config
        
        storage = WorkTrackerStorage()
        enhancer = WorkEntryEnhancer()
        
        # Get some entries
        end = date.today()
        start = end - timedelta(days=7)
        entries = storage.get_entries_for_period(
            start.strftime("%Y-%m-%d"),
            end.strftime("%Y-%m-%d")
        )
        
        if entries:
            print(f"  Found {len(entries)} entries for testing")
            
            # Test weekly
            week_start = (end - timedelta(days=end.weekday())).strftime("%Y-%m-%d")
            week_end = (end - timedelta(days=end.weekday()) + timedelta(days=6)).strftime("%Y-%m-%d")
            
            print("  Generating weekly summary...")
            weekly = enhancer.generate_weekly_summary(entries, week_start, week_end)
            print(f"  [OK] Weekly summary ({len(weekly)} chars)")
            
            # Test monthly
            month_str = end.strftime("%Y-%m")
            print("  Generating monthly summary...")
            monthly = enhancer.generate_monthly_summary(entries, end.strftime("%B %Y"))
            print(f"  [OK] Monthly summary ({len(monthly)} chars)")
        else:
            print("  [WARN] No entries to test summaries")
        
        return True
    except Exception as e:
        print(f"  [FAIL] Summary error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("=" * 50)
    print("Work Tracker - Setup Test")
    print("=" * 50)
    
    all_passed = True
    
    all_passed &= test_imports()
    all_passed &= test_ollama()
    all_passed &= test_modules()
    all_passed &= test_pipeline()
    all_passed &= test_summaries()
    
    print("\n" + "=" * 50)
    if all_passed:
        print("[OK] All tests passed! You're ready to run the tracker.")
        print("\nNext steps:")
        print("  Web UI:  streamlit run streamlit_app.py")
        print("  CLI:     python cli.py")
        print("  Windows: run.bat")
    else:
        print("[FAIL] Some tests failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  - pip install -r requirements.txt")
        print("  - ollama serve")
        print("  - ollama pull llama3.1:8b")
    print("=" * 50)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())