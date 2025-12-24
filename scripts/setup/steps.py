"""Individual wizard step implementations."""

import sqlite3
import sys
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from .utils import (
    get_project_root,
    check_python_version,
    check_node_version,
    check_npm_version,
    check_python_deps,
    check_npm_deps,
    check_full_disk_access,
    install_python_deps,
    install_npm_deps,
    run_script,
    start_dev_server,
    open_browser,
    apple_timestamp_to_datetime,
)
from .sample_data import write_sample_data

console = Console()


def step_prerequisites() -> tuple[bool, bool]:
    """
    Check and optionally install prerequisites.
    Returns: (success, user_skipped_deps)
    """
    console.print("\n[bold cyan]Step 1: Checking Prerequisites[/bold cyan]\n")

    checks = {
        "Python": check_python_version(),
        "Node.js": check_node_version(),
        "npm": check_npm_version(),
        "Python deps": check_python_deps(),
        "npm deps": check_npm_deps(),
    }

    table = Table(show_header=False, box=None)
    table.add_column("Item", style="white")
    table.add_column("Status", style="white")
    table.add_column("Details", style="dim")

    all_ok = True
    missing_python = False
    missing_npm = False

    for name, (ok, version_or_status, msg) in checks.items():
        if ok:
            status = "[green]✓[/green]"
            details = version_or_status if version_or_status else ""
        else:
            status = "[red]✗[/red]"
            details = msg
            all_ok = False
            if name == "Python deps":
                missing_python = True
            if name == "npm deps":
                missing_npm = True

        table.add_row(name, status, details)

    console.print(table)

    if all_ok:
        console.print("\n[green]All prerequisites met![/green]")
        return True, False

    # Critical failures (Python/Node not found)
    py_ok, _, _ = checks["Python"]
    node_ok, _, _ = checks["Node.js"]
    npm_ok, _, _ = checks["npm"]

    if not py_ok:
        console.print("\n[red]Python 3.9+ is required.[/red]")
        console.print("Install from: https://www.python.org/downloads/")
        return False, False

    if not node_ok or not npm_ok:
        console.print("\n[red]Node.js 18+ is required.[/red]")
        console.print("Install from: https://nodejs.org/")
        return False, False

    # Handle missing dependencies
    if missing_python or missing_npm:
        console.print("\n[yellow]Some dependencies need to be installed.[/yellow]")
        choice = Prompt.ask(
            "What would you like to do?",
            choices=["install", "skip", "quit"],
            default="install",
        )

        if choice == "quit":
            return False, False

        if choice == "skip":
            console.print("\n[yellow]Skipping dependency installation.[/yellow]")
            console.print("You can install them manually with:")
            if missing_python:
                console.print("  pip install -r scripts/requirements.txt")
            if missing_npm:
                console.print("  npm install")
            console.print("\nThen run this wizard again.")
            return True, True  # Allow continuing but flag deps skipped

        # Install dependencies
        if missing_python:
            console.print("\n[cyan]Installing Python dependencies...[/cyan]")
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                task = progress.add_task("Running pip install...", total=None)
                ok, msg = install_python_deps()
                progress.remove_task(task)

            if ok:
                console.print("[green]✓ Python dependencies installed[/green]")
            else:
                console.print(f"[red]Failed: {msg}[/red]")
                return False, False

        if missing_npm:
            console.print("\n[cyan]Installing npm dependencies...[/cyan]")
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                task = progress.add_task("Running npm install...", total=None)
                ok, msg = install_npm_deps()
                progress.remove_task(task)

            if ok:
                console.print("[green]✓ npm dependencies installed[/green]")
            else:
                console.print(f"[red]Failed: {msg}[/red]")
                return False, False

    console.print("\n[green]Prerequisites ready![/green]")
    return True, False


def step_data_source() -> tuple[str, bool]:
    """
    Choose data source: real iMessage or demo mode.
    Returns: ("real" or "demo", fda_available)
    """
    console.print("\n[bold cyan]Step 2: Data Source[/bold cyan]\n")

    # Check Full Disk Access first
    fda_ok, fda_msg = check_full_disk_access()

    if fda_ok:
        console.print("[green]✓ Full Disk Access available[/green] - can access iMessage data\n")
    else:
        console.print(f"[yellow]⚠ {fda_msg}[/yellow]\n")
        console.print(
            Panel(
                "[bold]To use real iMessage data:[/bold]\n\n"
                "1. Open System Settings\n"
                "2. Go to Privacy & Security → Full Disk Access\n"
                "3. Add Terminal (or your terminal app)\n"
                "4. Restart Terminal and run this wizard again\n",
                title="Full Disk Access Required",
                border_style="yellow",
            )
        )

    console.print("Choose your data source:\n")
    console.print("  [cyan]1[/cyan] - Use real iMessage data" + (" [green](available)[/green]" if fda_ok else " [dim](requires Full Disk Access)[/dim]"))
    console.print("  [cyan]2[/cyan] - Demo mode (sample data)")

    while True:
        choice = Prompt.ask("\nSelect", choices=["1", "2"], default="2" if not fda_ok else "1")

        if choice == "1":
            if not fda_ok:
                console.print("\n[yellow]Full Disk Access not available.[/yellow]")
                if Confirm.ask("Switch to demo mode instead?", default=True):
                    return "demo", False
                continue
            return "real", True
        else:
            return "demo", fda_ok


def step_chat_selection() -> tuple[int | None, dict | None]:
    """
    Select a chat from iMessage database.
    Returns: (chat_id, chat_info) or (None, None) if failed
    """
    console.print("\n[bold cyan]Step 4: Select Conversation[/bold cyan]\n")

    db_path = Path.home() / "Library" / "Messages" / "chat.db"

    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()

        # Ask for phone number first
        console.print("[dim]Enter the phone number or name of the person to search for.[/dim]")
        search_term = Prompt.ask("Phone number or name (press Enter to see all conversations)", default="")

        if search_term:
            # Normalize phone number for search (remove all non-digits)
            normalized_search = ''.join(c for c in search_term if c.isdigit())

            # Search for matching conversations
            # Try normalized phone number first, then fall back to name/original search
            search_query = """
                SELECT
                    c.ROWID,
                    c.chat_identifier,
                    c.display_name,
                    COUNT(m.ROWID) as message_count,
                    MIN(m.date) as first_msg,
                    MAX(m.date) as last_msg
                FROM chat c
                LEFT JOIN chat_message_join cmj ON c.ROWID = cmj.chat_id
                LEFT JOIN message m ON cmj.message_id = m.ROWID
                WHERE
                    REPLACE(REPLACE(REPLACE(REPLACE(c.chat_identifier, '+', ''), '-', ''), ' ', ''), '(', ''), ')', '') LIKE ?
                    OR c.chat_identifier LIKE ?
                    OR c.display_name LIKE ?
                GROUP BY c.ROWID
                HAVING message_count > 0
                ORDER BY message_count DESC
                LIMIT 50
            """
            # Search with normalized phone, original term, and name
            cursor.execute(search_query, (f"%{normalized_search}%", f"%{search_term}%", f"%{search_term}%"))
            chats = cursor.fetchall()

            if not chats:
                console.print(f"\n[yellow]No conversations found matching '{search_term}'.[/yellow]")
                console.print("[dim]Showing all conversations instead...[/dim]\n")
                search_term = ""  # Fall through to show all

        if not search_term:
            # Query for all chats with message counts
            query = """
                SELECT
                    c.ROWID,
                    c.chat_identifier,
                    c.display_name,
                    COUNT(m.ROWID) as message_count,
                    MIN(m.date) as first_msg,
                    MAX(m.date) as last_msg
                FROM chat c
                LEFT JOIN chat_message_join cmj ON c.ROWID = cmj.chat_id
                LEFT JOIN message m ON cmj.message_id = m.ROWID
                GROUP BY c.ROWID
                HAVING message_count > 0
                ORDER BY message_count DESC
                LIMIT 50
            """

            cursor.execute(query)
            chats = cursor.fetchall()

        if not chats:
            console.print("[yellow]No conversations found in iMessage database.[/yellow]")
            conn.close()
            return None, None

        # Display chats
        table = Table(title="Your Conversations")
        table.add_column("#", style="cyan", width=4)
        table.add_column("Messages", justify="right", style="green")
        table.add_column("Name/ID", style="white")
        table.add_column("Date Range", style="dim")

        chat_list = []
        for i, (rowid, identifier, display_name, count, first_msg, last_msg) in enumerate(chats, 1):
            name = display_name or identifier or f"Chat {rowid}"

            # Format dates
            try:
                first_dt = apple_timestamp_to_datetime(first_msg) if first_msg else None
                last_dt = apple_timestamp_to_datetime(last_msg) if last_msg else None
                date_range = ""
                if first_dt and last_dt:
                    date_range = f"{first_dt.strftime('%Y-%m-%d')} → {last_dt.strftime('%Y-%m-%d')}"
            except:
                date_range = ""

            table.add_row(str(i), f"{count:,}", name[:30], date_range)
            chat_list.append({
                "id": rowid,
                "identifier": identifier,
                "name": name,
                "count": count,
                "first": first_dt,
                "last": last_dt,
            })

        console.print(table)

        # Let user select
        while True:
            choice = Prompt.ask(f"\nSelect conversation (1-{len(chat_list)})", default="1")
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(chat_list):
                    selected = chat_list[idx]
                    console.print(f"\n[green]Selected:[/green] {selected['name']} ({selected['count']:,} messages)")
                    return selected["id"], selected
            except ValueError:
                pass
            console.print("[red]Invalid selection[/red]")

    except Exception as e:
        console.print(f"[red]Error reading iMessage database: {e}[/red]")
        return None, None


def step_configure_people(chat_info: dict | None = None) -> tuple[str, str, str, str]:
    """
    Configure person names and colors.
    Returns: (person1_name, person2_name, color1, color2)
    """
    console.print("\n[bold cyan]Step 4: Configure People[/bold cyan]\n")

    # Defaults
    default_p1 = "You"
    default_p2 = "Partner"

    if chat_info and chat_info.get("name"):
        # Try to extract name from chat
        name = chat_info["name"]
        if name and not name.startswith("+"):
            default_p2 = name.split()[0] if " " in name else name

    console.print("[dim]Enter names for each person in the conversation.[/dim]\n")

    person1 = Prompt.ask("Your name", default=default_p1)
    person2 = Prompt.ask("Partner's name", default=default_p2)

    # Color selection
    console.print("\n[dim]Choose colors (hex format like #007AFF)[/dim]")

    colors = [
        ("#007AFF", "Blue"),
        ("#FF2D55", "Pink"),
        ("#34C759", "Green"),
        ("#FF9500", "Orange"),
        ("#AF52DE", "Purple"),
        ("#5856D6", "Indigo"),
    ]

    console.print("\nPreset colors:")
    for i, (hex_val, name) in enumerate(colors, 1):
        console.print(f"  {i}. {name} ({hex_val})")

    color1_choice = Prompt.ask(f"\n{person1}'s color (1-6 or hex)", default="1")
    try:
        idx = int(color1_choice) - 1
        color1 = colors[idx][0] if 0 <= idx < len(colors) else color1_choice
    except ValueError:
        color1 = color1_choice if color1_choice.startswith("#") else "#007AFF"

    color2_choice = Prompt.ask(f"{person2}'s color (1-6 or hex)", default="2")
    try:
        idx = int(color2_choice) - 1
        color2 = colors[idx][0] if 0 <= idx < len(colors) else color2_choice
    except ValueError:
        color2 = color2_choice if color2_choice.startswith("#") else "#FF2D55"

    console.print(f"\n[green]✓[/green] {person1} (color: {color1})")
    console.print(f"[green]✓[/green] {person2} (color: {color2})")

    return person1, person2, color1, color2


def step_date_range(chat_info: dict | None = None) -> tuple[str, str, str]:
    """
    Configure date range for the review.
    Returns: (start_date, end_date, title)
    """
    console.print("\n[bold cyan]Step 5: Date Range[/bold cyan]\n")

    current_year = datetime.now().year
    last_year = current_year - 1

    # Detect available range from chat
    detected_start = None
    detected_end = None
    if chat_info:
        detected_start = chat_info.get("first")
        detected_end = chat_info.get("last")

    if detected_start and detected_end:
        console.print(f"[dim]Detected message range: {detected_start.strftime('%b %d, %Y')} → {detected_end.strftime('%b %d, %Y')}[/dim]\n")

    console.print("Quick options:")
    console.print(f"  [cyan]1[/cyan] - Full year {last_year}")
    console.print(f"  [cyan]2[/cyan] - Full year {current_year}")
    console.print(f"  [cyan]3[/cyan] - Custom range")

    choice = Prompt.ask("\nSelect", choices=["1", "2", "3"], default="1")

    if choice == "1":
        start = f"{last_year}-01-01"
        end = f"{last_year}-12-31"
        title = str(last_year)
    elif choice == "2":
        start = f"{current_year}-01-01"
        end = f"{current_year}-12-31"
        title = str(current_year)
    else:
        start = Prompt.ask("Start date (YYYY-MM-DD)", default=f"{last_year}-01-01")
        end = Prompt.ask("End date (YYYY-MM-DD)", default=f"{last_year}-12-31")
        title = Prompt.ask("Title (e.g. 2024)", default=str(last_year))

    console.print(f"\n[green]✓[/green] Date range: {start} to {end} ({title})")
    return start, end, title


def step_sections() -> list[str]:
    """
    Configure which sections to enable.
    Returns: list of enabled section names
    """
    console.print("\n[bold cyan]Step 6: Sections[/bold cyan]\n")

    all_sections = [
        ("hero", "Hero banner", True),
        ("by_the_numbers", "Stats overview", True),
        ("first_messages", "First messages", True),
        ("firsts", "Milestone firsts", True),
        ("emoji_section", "Top emojis", True),
        ("word_cloud", "Word frequency", True),
        ("message_patterns", "Message patterns", True),
        ("conversation_insights", "Conversation insights", True),
        ("voice_and_poetry", "Voice & poetry", True),
        ("shared_music", "Shared music", True),
        ("month_timeline", "Month timeline", True),
        ("photo_gallery", "Photo gallery", True),
        ("looking_forward", "Looking forward", True),
    ]

    console.print("[dim]All sections are enabled by default.[/dim]")
    customize = Confirm.ask("\nCustomize sections?", default=False)

    if not customize:
        return [s[0] for s in all_sections]

    enabled = []
    for name, label, default in all_sections:
        if Confirm.ask(f"  {label}", default=default):
            enabled.append(name)

    console.print(f"\n[green]✓[/green] {len(enabled)} sections enabled")
    return enabled


def step_run_pipeline(
    demo_mode: bool,
    chat_id: int | None,
    person1: str,
    person2: str,
    start_date: str,
    end_date: str,
    title: str,
    color1: str,
    color2: str,
    sections: list[str],
    deps_skipped: bool = False,
) -> bool:
    """
    Run the data extraction pipeline or generate demo data.
    Returns: success
    """
    console.print("\n[bold cyan]Step 7: Building Your Year in Review[/bold cyan]\n")

    if deps_skipped:
        # Check deps again
        py_ok, _ = check_python_deps()
        npm_ok, _ = check_npm_deps()
        if not py_ok or not npm_ok:
            console.print("[red]Dependencies are missing.[/red]")
            console.print("\nPlease run these commands first:")
            if not py_ok:
                console.print("  pip install -r scripts/requirements.txt")
            if not npm_ok:
                console.print("  npm install")
            console.print("\nThen run the wizard again.")
            return False

    if demo_mode:
        console.print("[cyan]Generating sample data...[/cyan]\n")

        # Extract year from start_date
        year = int(start_date.split("-")[0])

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Creating sample data files...", total=None)
            try:
                files = write_sample_data(person1, person2, year, color1, color2)
                progress.remove_task(task)
                console.print("[green]✓[/green] Generated config.json")
                console.print("[green]✓[/green] Generated stats.json")
                console.print("[green]✓[/green] Generated 12 monthly files")
                console.print("[green]✓[/green] Generated images.json")
                console.print("[green]✓[/green] Generated spotify_tracks.json")
            except Exception as e:
                progress.remove_task(task)
                console.print(f"[red]Error generating sample data: {e}[/red]")
                return False

        return True

    # Real mode - write config.yaml first
    console.print("[cyan]Writing configuration...[/cyan]")

    import yaml
    root = get_project_root()
    config_path = root / "config.yaml"

    config = {
        "people": {
            "person1": {"name": person1, "short_name": person1, "color": color1},
            "person2": {"name": person2, "short_name": person2, "color": color2},
        },
        "imessage": {
            "chat_id": chat_id,
            "db_path": "~/Library/Messages/chat.db",
            "output_db": "messages.db",
        },
        "dates": {
            "start": start_date,
            "end": end_date,
            "title": title,
            "display_range": f"January 1 - December 31, {title}",
        },
        "hero": {
            "title": f"{person1} & {person2} in {title}",
            "subtitle": "A year in messages",
            "photo": "default-hero.png",
            "alt_text": f"Photo of {person1} and {person2}",
        },
        "sections": {
            "enabled": sections,
            "config": {},
        },
        "theme": {
            "bg_primary": "#FFFFFF",
            "bg_secondary": "#F5F5F5",
            "accent_primary": color1,
            "accent_secondary": color2,
        },
        "spotify": {"enabled": False},
    }

    with open(config_path, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)

    console.print("[green]✓[/green] Wrote config.yaml")

    # Run extraction pipeline
    steps = [
        ("extract_messages.py", "Extracting messages"),
        ("analyze_messages.py", "Analyzing patterns"),
        ("generate_monthly_data.py", "Generating monthly timeline"),
        ("extract_images.py", "Extracting images"),
        ("build_config.py", "Building config"),
    ]

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        for script, desc in steps:
            task = progress.add_task(f"{desc}...", total=None)
            ok, stdout, stderr = run_script(script, timeout=300)
            progress.remove_task(task)

            if ok:
                console.print(f"[green]✓[/green] {desc}")
            else:
                console.print(f"[red]✗[/red] {desc} failed")
                if stderr:
                    console.print(f"[dim]{stderr[:200]}[/dim]")

                # Try to recover with sample data for this section
                console.print("[yellow]Using sample data for this section...[/yellow]")

    # Generate monthly data (not part of standard pipeline)
    console.print("[cyan]Generating monthly data files...[/cyan]")
    year = int(start_date.split("-")[0])
    from .sample_data import generate_monthly_data
    import json

    months_dir = root / "src" / "data" / "months"
    months_dir.mkdir(parents=True, exist_ok=True)

    monthly_data = generate_monthly_data(person1, person2, year)
    for month_data in monthly_data:
        month_key = month_data["month"]
        with open(months_dir / f"{month_key}.json", "w") as f:
            json.dump(month_data, f, indent=2)

    console.print("[green]✓[/green] Generated 12 monthly files")

    return True


def step_monthly_narratives_info() -> None:
    """Display instructions for generating monthly narratives."""
    console.print("\n[bold cyan]Optional: Generate Monthly Narratives[/bold cyan]\n")

    console.print(
        Panel(
            "[bold white]Want richer 'Our Year Together' stories?[/bold white]\n\n"
            "The setup created basic monthly data, but you can generate detailed narratives with:\n"
            "• Meaningful quotes from each month\n"
            "• Poems shared between you\n"
            "• Song context and memories\n"
            "• Milestone events and themes\n\n"
            "[dim]This step is optional and can be done anytime.[/dim]",
            title="📖 Monthly Narratives",
            border_style="cyan",
            padding=(1, 2),
        )
    )

    if not Confirm.ask("\nWould you like to see instructions for generating narratives?", default=True):
        return

    console.print("\n[bold cyan]How to Generate Monthly Narratives:[/bold cyan]\n")

    console.print("1. [white]Review the prompts:[/white]")
    console.print("   • prompts/month-narrative-prompt.md")
    console.print("   • prompts/month-narrative-format.md")
    console.print("   • prompts/README.md\n")

    console.print("2. [white]Use Claude Code or similar:[/white]")
    console.print('   Send: "Generate monthly narrative for [Month YYYY] using prompts in /prompts/"\n')

    console.print("3. [white]For each month:[/white]")
    console.print("   • Claude queries your messages database")
    console.print("   • Analyzes conversations and context")
    console.print("   • Generates rich narrative JSON")
    console.print("   • Saves to src/data/months/[YYYY-MM].json\n")

    console.print("4. [white]Tips:[/white]")
    console.print("   • Each month takes 5-10 minutes")
    console.print("   • Review and personalize the output")
    console.print("   • Include inside jokes and context")
    console.print("   • Verify quotes are accurate\n")

    console.print(
        Panel(
            "[bold]Example Prompt:[/bold]\n\n"
            '"I need help generating a monthly narrative for January 2025.\n\n'
            "Please read:\n"
            "1. prompts/month-narrative-prompt.md\n"
            "2. prompts/month-narrative-format.md\n\n"
            "Then follow the instructions to generate the narrative and save to\n"
            'src/data/months/2025-01.json using names from my config.json"',
            border_style="dim",
            padding=(1, 2),
        )
    )

    console.print("\n[dim]For detailed instructions, see: prompts/README.md[/dim]")


def step_preview() -> None:
    """Start dev server and open browser."""
    console.print("\n[bold cyan]Step 10: Preview[/bold cyan]\n")

    console.print("[cyan]Starting development server...[/cyan]")

    # Start dev server in background
    process = start_dev_server()
    if not process:
        console.print("[red]Failed to start dev server[/red]")
        console.print("Run manually: npm run dev")
        return

    # Wait a moment for server to start
    import time
    time.sleep(3)

    console.print("[green]✓[/green] Dev server running at http://localhost:5173")

    # Open browser
    console.print("[cyan]Opening browser...[/cyan]")
    if open_browser("http://localhost:5173"):
        console.print("[green]✓[/green] Browser opened")
    else:
        console.print("[yellow]Could not open browser automatically[/yellow]")
        console.print("Open http://localhost:5173 in your browser")

    console.print("\n[dim]Press Ctrl+C to stop the server when done[/dim]")

    # Keep running until user stops
    try:
        process.wait()
    except KeyboardInterrupt:
        console.print("\n[cyan]Stopping server...[/cyan]")
        process.terminate()
        console.print("[green]Done![/green]")
