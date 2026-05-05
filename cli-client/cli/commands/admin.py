import click
import requests
from rich.console import Console
from rich.table import Table
from cli.utils.http_client import get_headers, handle_response
from cli.logger import get_logger

logger = get_logger(__name__)

console = Console()
IDENTITY_SERVICE_URL = "http://127.0.0.1:8000"

@click.command()
def list_users():
    response = requests.get(
        f"{IDENTITY_SERVICE_URL}/users/",
        headers=get_headers()
    )
    data = handle_response(response)
    if not data:
        console.print("[yellow]No users found.[/yellow]")
        logger.info("No users found")
        return
    table = Table(title="All Users")
    table.add_column("ID", style="cyan")
    table.add_column("Email", style="white")
    table.add_column("Full Name", style="white")
    table.add_column("Role", style="green")
    table.add_column("Active", style="yellow")
    for user in data:
        table.add_row(
            user["id"],
            user["email"],
            user["full_name"],
            user["role"],
            str(user["is_active"])
        )
    console.print(table)
    logger.info("User list retrieved successfully")

@click.command()
@click.argument("user_id")
@click.argument("role")
def change_role(user_id, role):
    if role not in ("admin", "user"):
        console.print("[red]Invalid role. Must be 'admin' or 'user'.[/red]")
        logger.warning(f"Invalid role provided: {role}")
        return
    response = requests.patch(
        f"{IDENTITY_SERVICE_URL}/users/{user_id}/role",
        headers=get_headers(),
        params={"role": role}
    )
    data = handle_response(response)
    console.print(f"[green]{data['message']}[/green]")
    logger.info(f"Role changed successfully for user: {user_id} to {role}")

@click.command()
@click.argument("user_id")
def deactivate_user(user_id):
    confirm = click.confirm(f"Are you sure you want to deactivate user '{user_id}'?")
    if not confirm:
        console.print("[yellow]Deactivation cancelled.[/yellow]")
        logger.info(f"Deactivation cancelled for user: {user_id}")
        return
    response = requests.delete(
        f"{IDENTITY_SERVICE_URL}/users/{user_id}",
        headers=get_headers()
    )
    data = handle_response(response)
    console.print(f"[green]{data['message']}[/green]")
    logger.info(f"User deactivated successfully: {user_id}")

