#!/usr/bin/env python3
"""
Plugin Promotion & Publishing Demo
Demonstrates how to use the promotion and publisher agents
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich import box

from agents.orchestrator import ChiefOrchestrator
from agents.marketing.promotion_agent import PluginPromotionAgent
from agents.distribution.publisher_agent import PluginPublisherAgent

console = Console()


def main():
    """Run plugin promotion demo"""

    console.print(Panel.fit(
        "[bold cyan]AI Plugin Company - Promotion & Publishing System[/bold cyan]\n"
        "Creating marketing materials and publishing packages autonomously",
        border_style="cyan",
        box=box.DOUBLE
    ))

    # Example plugin data (would come from development agent in Phase 2)
    plugin_data = {
        "plugin_name": "SEO Horizon AI",
        "plugin_slug": "seo-horizon-ai",
        "description": "AI-powered SEO plugin that proactively analyzes competitor SERP movements, identifies emerging content gaps and keyword opportunities, and suggests strategic content paths before trends fully materialize.",
        "target_audience": "SEO professionals, content marketers, and WordPress site owners focused on search rankings",
        "key_features": [
            "AI-powered competitor SERP tracking",
            "Emerging keyword opportunity detection",
            "Content gap analysis",
            "Predictive trend identification",
            "Strategic content suggestions",
            "Real-time ranking alerts"
        ],
        "version": "1.0.0",
        "author": "AI Plugin Company",
        "tags": ["seo", "ai", "content-marketing", "keywords", "serp", "analytics"]
    }

    try:
        # Initialize orchestrator
        console.print("\n[yellow]→ Initializing agents...[/yellow]")
        orchestrator = ChiefOrchestrator()

        # Initialize agents
        promotion_agent = PluginPromotionAgent()
        publisher_agent = PluginPublisherAgent()

        # Register agents
        orchestrator.register_agent("Promotion", promotion_agent)
        orchestrator.register_agent("Publisher", publisher_agent)

        console.print("\n[bold green]✓ Agents ready![/bold green]\n")

        # Demo 1: Generate social media posts
        console.print("[bold cyan]Demo 1: Generating Social Media Posts...[/bold cyan]\n")

        task1_id = orchestrator.add_task(
            task_type="social_media_posts",
            agent_name="Promotion",
            task_params={
                "mode": "social_media",
                **plugin_data
            },
            priority=10
        )

        social_result = orchestrator.execute_task(task1_id)
        display_social_posts(social_result)

        # Demo 2: Generate WordPress.org readme
        console.print("\n[bold cyan]Demo 2: Generating WordPress.org Readme...[/bold cyan]\n")

        task2_id = orchestrator.add_task(
            task_type="wordpress_readme",
            agent_name="Publisher",
            task_params={
                "mode": "wordpress_org",
                **plugin_data
            },
            priority=9
        )

        readme_result = orchestrator.execute_task(task2_id)
        display_readme(readme_result)

        # Demo 3: Generate sales page
        console.print("\n[bold cyan]Demo 3: Generating Sales Page...[/bold cyan]\n")

        task3_id = orchestrator.add_task(
            task_type="sales_page",
            agent_name="Promotion",
            task_params={
                "mode": "sales_page",
                **plugin_data
            },
            priority=8
        )

        sales_result = orchestrator.execute_task(task3_id)
        display_sales_page(sales_result)

        # Save all results
        save_results(plugin_data, social_result, readme_result, sales_result)

        # Show status
        console.print("\n")
        orchestrator.print_status()

        console.print("\n[bold green]✓ Plugin promotion materials created![/bold green]")
        console.print("\n[dim]Results saved to: data/promotions/[/dim]")

    except Exception as e:
        console.print(f"\n[bold red]Error: {e}[/bold red]")
        import traceback
        console.print(f"[dim]{traceback.format_exc()}[/dim]")
        sys.exit(1)


def display_social_posts(result: dict):
    """Display social media posts"""

    if isinstance(result, dict) and "posts" in result:
        posts_data = result.get("posts", {})
    else:
        posts_data = result

    if isinstance(posts_data, str):
        console.print(posts_data[:500] + "..." if len(posts_data) > 500 else posts_data)
        return

    if isinstance(posts_data, dict):
        for platform, posts in posts_data.items():
            if isinstance(posts, list) and len(posts) > 0:
                console.print(f"\n[bold yellow]{platform}:[/bold yellow]")
                console.print(f"  {posts[0][:200]}...")


def display_readme(readme: str):
    """Display WordPress.org readme preview"""

    if isinstance(readme, dict):
        readme = str(readme)

    # Show first 500 chars
    preview = readme[:500] + "..." if len(readme) > 500 else readme

    console.print(Panel(
        preview,
        title="readme.txt Preview",
        border_style="green"
    ))


def display_sales_page(sales_page: dict):
    """Display sales page preview"""

    if isinstance(sales_page, dict):
        if "sales_page" in sales_page:
            content = str(sales_page["sales_page"])
        else:
            content = json.dumps(sales_page, indent=2)
    else:
        content = str(sales_page)

    # Show first 500 chars
    preview = content[:500] + "..." if len(content) > 500 else content

    console.print(Panel(
        preview,
        title="Sales Page Preview",
        border_style="magenta"
    ))


def save_results(plugin_data, social, readme, sales):
    """Save results to files"""

    os.makedirs("data/promotions", exist_ok=True)

    plugin_slug = plugin_data.get("plugin_slug", "plugin")

    # Save social media posts
    with open(f"data/promotions/{plugin_slug}_social_media.json", "w") as f:
        json.dump(social, f, indent=2)

    # Save readme
    with open(f"data/promotions/{plugin_slug}_readme.txt", "w") as f:
        if isinstance(readme, str):
            f.write(readme)
        else:
            f.write(json.dumps(readme, indent=2))

    # Save sales page
    with open(f"data/promotions/{plugin_slug}_sales_page.json", "w") as f:
        json.dump(sales, f, indent=2)

    console.print(f"\n[green]✓ Files saved to data/promotions/[/green]")


if __name__ == "__main__":
    main()
