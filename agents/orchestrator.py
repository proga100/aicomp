"""
Chief Agent Orchestrator - Manages and coordinates all AI agents
"""

import logging
import yaml
from typing import Dict, Any, List, Optional
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


class ChiefOrchestrator:
    """
    Central orchestrator that manages all agents and coordinates their work.
    This is the "brain" of the autonomous company.
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        self.logger = logging.getLogger("ChiefOrchestrator")
        self.config = self._load_config(config_path)
        self.agents: Dict[str, Any] = {}
        self.task_queue: List[Dict[str, Any]] = []
        self.completed_tasks: List[Dict[str, Any]] = []

        console.print(Panel.fit(
            "[bold cyan]Chief Orchestrator Initialized[/bold cyan]\n"
            "Ready to coordinate autonomous agents",
            border_style="cyan"
        ))

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            self.logger.error(f"Config file not found: {config_path}")
            raise

    def register_agent(self, agent_name: str, agent_instance: Any):
        """Register a new agent with the orchestrator"""
        self.agents[agent_name] = agent_instance
        self.logger.info(f"Agent registered: {agent_name}")
        console.print(f"✓ Agent registered: [bold green]{agent_name}[/bold green]")

    def add_task(
        self,
        task_type: str,
        agent_name: str,
        task_params: Dict[str, Any],
        priority: int = 5
    ):
        """Add a task to the queue"""
        task = {
            "id": len(self.task_queue) + 1,
            "type": task_type,
            "agent": agent_name,
            "params": task_params,
            "priority": priority,
            "status": "queued",
            "created_at": datetime.now().isoformat()
        }
        self.task_queue.append(task)
        self.logger.info(f"Task added: {task_type} -> {agent_name}")
        return task["id"]

    def execute_task(self, task_id: int) -> Dict[str, Any]:
        """Execute a specific task"""
        task = next((t for t in self.task_queue if t["id"] == task_id), None)

        if not task:
            raise ValueError(f"Task {task_id} not found")

        if task["agent"] not in self.agents:
            raise ValueError(f"Agent {task['agent']} not registered")

        console.print(f"\n[bold yellow]→ Executing Task #{task_id}:[/bold yellow] {task['type']}")

        try:
            task["status"] = "running"
            task["started_at"] = datetime.now().isoformat()

            # Execute the task using the appropriate agent
            agent = self.agents[task["agent"]]
            result = agent.execute(task["params"])

            task["status"] = "completed"
            task["completed_at"] = datetime.now().isoformat()
            task["result"] = result

            self.completed_tasks.append(task)
            self.task_queue.remove(task)

            console.print(f"[bold green]✓ Task #{task_id} completed successfully[/bold green]")
            return result

        except Exception as e:
            task["status"] = "failed"
            task["error"] = str(e)
            task["failed_at"] = datetime.now().isoformat()

            self.logger.error(f"Task {task_id} failed: {e}")
            console.print(f"[bold red]✗ Task #{task_id} failed: {e}[/bold red]")
            raise

    def execute_all_tasks(self):
        """Execute all queued tasks in priority order"""
        sorted_tasks = sorted(self.task_queue, key=lambda x: x["priority"], reverse=True)

        console.print(f"\n[bold cyan]Executing {len(sorted_tasks)} queued tasks...[/bold cyan]\n")

        for task in sorted_tasks[:]:  # Copy list to avoid modification issues
            try:
                self.execute_task(task["id"])
            except Exception as e:
                console.print(f"[red]Continuing to next task after error...[/red]")
                continue

    def get_status_report(self) -> Dict[str, Any]:
        """Generate a status report of all agents and tasks"""
        return {
            "agents": {
                "registered": len(self.agents),
                "names": list(self.agents.keys())
            },
            "tasks": {
                "queued": len(self.task_queue),
                "completed": len(self.completed_tasks),
                "queue": self.task_queue
            },
            "timestamp": datetime.now().isoformat()
        }

    def print_status(self):
        """Print a formatted status report to console"""
        status = self.get_status_report()

        # Agents table
        agents_table = Table(title="Registered Agents", border_style="cyan")
        agents_table.add_column("Agent Name", style="cyan")
        agents_table.add_column("Status", style="green")

        for agent_name in status["agents"]["names"]:
            agents_table.add_row(agent_name, "✓ Active")

        # Tasks table
        tasks_table = Table(title="Task Status", border_style="yellow")
        tasks_table.add_column("Metric", style="yellow")
        tasks_table.add_column("Count", style="white")

        tasks_table.add_row("Queued", str(status["tasks"]["queued"]))
        tasks_table.add_row("Completed", str(status["tasks"]["completed"]))

        console.print("\n")
        console.print(agents_table)
        console.print("\n")
        console.print(tasks_table)
        console.print("\n")

    def get_agent_results(self, agent_name: str) -> List[Dict[str, Any]]:
        """Get all completed tasks for a specific agent"""
        return [
            task for task in self.completed_tasks
            if task["agent"] == agent_name
        ]
