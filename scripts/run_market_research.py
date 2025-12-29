#!/usr/bin/env python3
"""
Main script to run market research and opportunity discovery
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

from agents.orchestrator import ChiefOrchestrator
from agents.market_intelligence.market_research_agent import MarketResearchAgent
from agents.market_intelligence.opportunity_scorer import OpportunityScorerAgent

console = Console()


def main():
    """Run market research workflow"""

    console.print(Panel.fit(
        "[bold cyan]AI Plugin Company - Market Research System[/bold cyan]\n"
        "Discovering WordPress plugin opportunities autonomously",
        border_style="cyan",
        box=box.DOUBLE
    ))

    try:
        # Initialize orchestrator
        console.print("\n[yellow]→ Initializing Chief Orchestrator...[/yellow]")
        orchestrator = ChiefOrchestrator()

        # Initialize agents
        console.print("[yellow]→ Initializing Market Research Agent...[/yellow]")
        research_agent = MarketResearchAgent()

        console.print("[yellow]→ Initializing Opportunity Scorer Agent...[/yellow]")
        scorer_agent = OpportunityScorerAgent()

        # Register agents
        orchestrator.register_agent("MarketResearch", research_agent)
        orchestrator.register_agent("OpportunityScorer", scorer_agent)

        console.print("\n[bold green]✓ All agents initialized successfully![/bold green]\n")

        # Create tasks
        console.print("[bold cyan]Creating research tasks...[/bold cyan]\n")

        # Task 1: Discover opportunities
        task1_id = orchestrator.add_task(
            task_type="discover_opportunities",
            agent_name="MarketResearch",
            task_params={
                "mode": "discover_opportunities",
                "limit": 10
            },
            priority=10
        )

        # Execute tasks
        console.print("[bold yellow]Executing market research...[/bold yellow]")
        console.print("[dim]This may take a few minutes as we analyze the WordPress ecosystem...[/dim]\n")

        research_result = orchestrator.execute_task(task1_id)

        # Score the opportunities
        console.print("\n[bold yellow]Scoring opportunities with AI...[/bold yellow]\n")

        task2_id = orchestrator.add_task(
            task_type="score_opportunities",
            agent_name="OpportunityScorer",
            task_params={
                "opportunities": research_result.get("opportunities", []),
                "threshold": 5.0  # Lowered from 7.0 to see more results
            },
            priority=9
        )

        scoring_result = orchestrator.execute_task(task2_id)

        # Display results
        display_results(scoring_result)

        # Save results
        save_results(research_result, scoring_result)

        # Show status
        console.print("\n")
        orchestrator.print_status()

        console.print("\n[bold green]✓ Market research completed successfully![/bold green]")
        console.print("\n[dim]Results saved to: data/research/latest_research.json[/dim]")

    except FileNotFoundError as e:
        console.print(f"\n[bold red]Error: Configuration file not found[/bold red]")
        console.print("[yellow]Please copy config.example.yaml to config.yaml and configure it[/yellow]")
        console.print(f"\n[dim]Run: cp config/config.example.yaml config/config.yaml[/dim]")
    except Exception as e:
        console.print(f"\n[bold red]Error: {e}[/bold red]")
        import traceback
        console.print(f"[dim]{traceback.format_exc()}[/dim]")
        sys.exit(1)


def display_results(scoring_result: dict):
    """Display scoring results in a nice table"""

    console.print("\n")
    console.print(Panel.fit(
        "[bold green]Market Research Results[/bold green]",
        border_style="green"
    ))

    opportunities = scoring_result.get("opportunities", [])

    if not opportunities:
        console.print("[yellow]No opportunities found above threshold[/yellow]")
        return

    # Create results table
    table = Table(
        title=f"\n🎯 Top Plugin Opportunities (Score ≥ {scoring_result.get('threshold')})",
        border_style="cyan",
        box=box.ROUNDED
    )

    table.add_column("Rank", style="cyan", width=6)
    table.add_column("Category", style="yellow", width=15)
    table.add_column("Score", style="green", width=8)
    table.add_column("Priority", style="magenta", width=12)
    table.add_column("Competition", style="blue", width=12)
    table.add_column("Ideas", style="white", width=50)

    for idx, opp in enumerate(opportunities[:10], 1):
        score = opp.get('total_score', 0)
        priority = opp.get('priority', 'UNKNOWN')

        # Color priority
        if priority == "VERY HIGH":
            priority_str = f"[bold green]{priority}[/bold green]"
        elif priority == "HIGH":
            priority_str = f"[green]{priority}[/green]"
        elif priority == "MEDIUM":
            priority_str = f"[yellow]{priority}[/yellow]"
        else:
            priority_str = f"[red]{priority}[/red]"

        # Get first plugin idea
        ideas = opp.get('plugin_ideas', [])
        first_idea = ideas[0] if ideas else "No ideas generated"
        if len(first_idea) > 50:
            first_idea = first_idea[:47] + "..."

        table.add_row(
            f"#{idx}",
            opp.get('category', 'Unknown'),
            f"{score:.1f}/10",
            priority_str,
            opp.get('competition_level', 'Unknown'),
            first_idea
        )

    console.print(table)

    # Show detailed view of top opportunity
    if opportunities:
        show_top_opportunity_details(opportunities[0])


def show_top_opportunity_details(opportunity: dict):
    """Show detailed breakdown of the top opportunity"""

    console.print("\n")
    console.print(Panel.fit(
        f"[bold cyan]🏆 Top Opportunity: {opportunity.get('category', 'Unknown').upper()}[/bold cyan]",
        border_style="cyan"
    ))

    scores = opportunity.get('scores', {})
    reasoning = scores.get('reasoning', {})

    # Scores breakdown
    scores_table = Table(box=box.SIMPLE)
    scores_table.add_column("Criterion", style="yellow")
    scores_table.add_column("Score", style="green", justify="right")
    scores_table.add_column("Reasoning", style="white")

    for criterion in ['market_size', 'competition', 'technical_feasibility', 'revenue_potential', 'development_time']:
        if criterion in scores:
            score_val = scores[criterion]
            reason = reasoning.get(criterion, "N/A")

            # Color code the score
            if score_val >= 7.5:
                score_str = f"[bold green]{score_val:.1f}/10[/bold green]"
            elif score_val >= 5.0:
                score_str = f"[yellow]{score_val:.1f}/10[/yellow]"
            else:
                score_str = f"[red]{score_val:.1f}/10[/red]"

            scores_table.add_row(
                criterion.replace('_', ' ').title(),
                score_str,
                reason[:60] + "..." if len(reason) > 60 else reason
            )

    console.print(scores_table)

    # Plugin ideas
    console.print(f"\n[bold cyan]💡 Plugin Ideas:[/bold cyan]")
    ideas = opportunity.get('plugin_ideas', [])
    for idea in ideas[:3]:
        console.print(f"  {idea}")

    # Recommendation
    recommendation = opportunity.get('recommendation', '')
    console.print(f"\n[bold yellow]📋 Recommendation:[/bold yellow]")
    console.print(f"  {recommendation}")


def save_results(research_result: dict, scoring_result: dict):
    """Save results to JSON file"""

    os.makedirs("data/research", exist_ok=True)

    output = {
        "research": research_result,
        "scoring": scoring_result,
        "saved_at": scoring_result.get("scored_at")
    }

    # Save latest
    with open("data/research/latest_research.json", "w") as f:
        json.dump(output, f, indent=2)

    # Save timestamped version
    timestamp = scoring_result.get("scored_at", "unknown").replace(":", "-").split(".")[0]
    with open(f"data/research/research_{timestamp}.json", "w") as f:
        json.dump(output, f, indent=2)


if __name__ == "__main__":
    main()
