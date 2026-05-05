import click
import requests
from rich.console import Console
from cli.utils.config import save_token
from cli.logger import get_logger

logger = get_logger(__name__)

console = Console()
IDENTITY_SERVICE_URL = "http://127.0.0.1:8000"

@click.command()
def login():
    email = click.prompt("Email")
    password = click.prompt("Password", hide_input=True)
    response = requests.post(
        f"{IDENTITY_SERVICE_URL}/auth/login",
        data={"username": email, "password": password}
    )
    if response.status_code == 200:
        token = response.json()["access_token"]
        save_token(token)
        console.print("[green]Login successful![/green]")
        logger.info(f"User logged in successfully: {email}")
    else:
        console.print(f"[red]Login failed: {response.json().get('detail', 'Unknown error')}[/red]")
        logger.warning(f"Login failed for: {email}")

@click.command()
def register():
    email = click.prompt("Email")
    password = click.prompt("Password", hide_input=True)
    confirm_password = click.prompt("Confirm Password", hide_input=True)
    if password != confirm_password:
        console.print("[red]Passwords do not match.[/red]")
        logger.warning(f"Registration failed - passwords did not match for: {email}")
        return
    full_name = click.prompt("Full Name")
    response = requests.post(
        f"{IDENTITY_SERVICE_URL}/auth/register",
        json={"email": email, "password": password, "full_name": full_name}
    )
    if response.status_code == 200:
        console.print("[green]Registration successful! You can now login.[/green]")
        logger.info(f"User registered successfully: {email}")
    else:
        console.print(f"[red]Registration failed: {response.json().get('detail', 'Unknown error')}[/red]")
        logger.warning(f"Registration failed for: {email}")

