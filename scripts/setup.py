#!/usr/bin/env python3
"""
Year in Review - Interactive Setup Wizard

A streamlined TUI wizard for setting up your Year in Review.

Usage:
    python scripts/setup.py              # Full interactive wizard
    python scripts/setup.py --demo       # Demo mode with sample data
    python scripts/setup.py --quick      # Quick setup with defaults

Examples:
    python scripts/setup.py
    python scripts/setup.py --demo --quick
"""

import argparse
import sys
from pathlib import Path

# Add scripts directory to path for imports
scripts_dir = Path(__file__).parent
sys.path.insert(0, str(scripts_dir))


def main():
    parser = argparse.ArgumentParser(
        description="Year in Review - Interactive Setup Wizard",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python scripts/setup.py              Full interactive wizard
    python scripts/setup.py --demo       Use sample data (no iMessage access needed)
    python scripts/setup.py --quick      Skip section customization
    python scripts/setup.py --demo --quick  Fastest path to preview
        """,
    )

    parser.add_argument(
        "--demo",
        action="store_true",
        help="Use demo mode with sample data (no iMessage access needed)",
    )

    parser.add_argument(
        "--quick",
        action="store_true",
        help="Quick setup with default section configuration",
    )

    args = parser.parse_args()

    # Check if rich is available
    try:
        from rich.console import Console
        console = Console()
    except ImportError:
        print("Error: 'rich' library not installed.")
        print("Install it with: pip install rich")
        print("Or run: pip install -r scripts/requirements.txt")
        sys.exit(1)

    # Run the wizard
    try:
        from setup.wizard import run_wizard
        success = run_wizard(demo_mode=args.demo, quick_mode=args.quick)
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        console.print("\n[yellow]Setup cancelled.[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        if "--debug" in sys.argv:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
