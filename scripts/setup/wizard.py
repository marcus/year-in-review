"""Main wizard class that orchestrates the setup flow."""

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm

from .steps import (
    step_prerequisites,
    step_data_source,
    step_chat_selection,
    step_configure_people,
    step_date_range,
    step_sections,
    step_run_pipeline,
    step_monthly_narratives_info,
    step_preview,
)

console = Console()


def print_header():
    """Print the wizard header."""
    console.print()
    console.print(
        Panel(
            "[bold white]Year in Review[/bold white]\n"
            "[dim]Create a beautiful retrospective of your messages[/dim]",
            title="🎉 Setup Wizard",
            border_style="cyan",
            padding=(1, 2),
        )
    )


def print_summary(
    person1: str,
    person2: str,
    start_date: str,
    end_date: str,
    title: str,
    demo_mode: bool,
    sections: list[str],
):
    """Print setup summary."""
    mode = "Demo mode (sample data)" if demo_mode else "Real iMessage data"

    console.print()
    console.print(
        Panel(
            f"[bold green]Setup Complete![/bold green]\n\n"
            f"[white]People:[/white] {person1} & {person2}\n"
            f"[white]Period:[/white] {start_date} to {end_date} ({title})\n"
            f"[white]Mode:[/white] {mode}\n"
            f"[white]Sections:[/white] {len(sections)} enabled",
            title="✓ Summary",
            border_style="green",
            padding=(1, 2),
        )
    )


def run_wizard(demo_mode: bool = False, quick_mode: bool = False):
    """Run the complete setup wizard."""
    print_header()

    # Step 1: Prerequisites
    prereq_ok, deps_skipped = step_prerequisites()
    if not prereq_ok:
        console.print("\n[red]Setup cannot continue. Please fix the issues above.[/red]")
        return False

    # Step 2: Confirm overwrite
    from pathlib import Path
    from .utils import get_project_root

    config_path = get_project_root() / "src" / "data" / "config.json"
    if config_path.exists():
        console.print("\n[yellow]⚠ Warning: This will overwrite existing Year in Review data[/yellow]")
        if not Confirm.ask(
            "Continue and replace all configuration and data?",
            default=False
        ):
            console.print("\n[cyan]Setup cancelled.[/cyan]")
            return False

    # Step 3: Data source
    if demo_mode:
        data_source = "demo"
        fda_available = False
    else:
        data_source, fda_available = step_data_source()

    # Step 4: Chat selection (only for real mode)
    chat_id = None
    chat_info = None
    if data_source == "real":
        chat_id, chat_info = step_chat_selection()
        if chat_id is None:
            console.print("\n[yellow]Could not select a chat. Switching to demo mode.[/yellow]")
            data_source = "demo"

    # Step 5: Configure people
    person1, person2, color1, color2 = step_configure_people(chat_info)

    # Step 6: Date range
    start_date, end_date, title = step_date_range(chat_info)

    # Step 7: Sections (skip in quick mode)
    if quick_mode:
        sections = [
            "hero", "by_the_numbers", "first_messages", "firsts",
            "emoji_section", "word_cloud", "message_patterns",
            "conversation_insights", "voice_and_poetry", "shared_music",
            "month_timeline", "photo_gallery", "looking_forward",
        ]
    else:
        sections = step_sections()

    # Step 8: Run pipeline
    success = step_run_pipeline(
        demo_mode=(data_source == "demo"),
        chat_id=chat_id,
        person1=person1,
        person2=person2,
        start_date=start_date,
        end_date=end_date,
        title=title,
        color1=color1,
        color2=color2,
        sections=sections,
        deps_skipped=deps_skipped,
    )

    if not success:
        console.print("\n[red]Setup encountered errors.[/red]")
        return False

    # Print summary
    print_summary(person1, person2, start_date, end_date, title, data_source == "demo", sections)

    # Step 9: Monthly narratives instructions
    step_monthly_narratives_info()

    # Step 10: Preview
    step_preview()

    return True
