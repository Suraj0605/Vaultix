import click
import requests
from rich.console import Console
from rich.table import Table
from cli.utils.http_client import get_headers, handle_response
import os
from cli.logger import get_logger

logger = get_logger(__name__)

console = Console()
FILE_SERVICE_URL = "http://127.0.0.1:8001"

@click.command()
@click.argument("filepath")
def upload(filepath):
    if not os.path.exists(filepath):
        console.print("[red]File not found.[/red]")
        logger.warning(f"Upload failed - file not found: {filepath}")
        return
    with open(filepath, "rb") as f:
        filename = os.path.basename(filepath)
        response = requests.post(
            f"{FILE_SERVICE_URL}/files/upload",
            headers=get_headers(),
            files={"file": (filename, f)}
        )
    data = handle_response(response)
    console.print(f"[green]Uploaded:[/green] {data['file_name']}")
    logger.info(f"File uploaded successfully: {filepath}")

@click.command()
def list_files():
    response = requests.get(
        f"{FILE_SERVICE_URL}/files/",
        headers=get_headers()
    )
    data = handle_response(response)
    if not data:
        console.print("[yellow]No files found.[/yellow]")
        logger.info("No files found for current user")
        return
    table = Table(title="Your Files")
    table.add_column("File Name", style="cyan")
    table.add_column("Size (bytes)", style="green")
    table.add_column("Last Modified", style="white")
    for file in data:
        table.add_row(
            file["file_name"],
            str(file["size"]),
            str(file["last_modified"])
        )
    console.print(table)
    logger.info("File list retrieved successfully")

@click.command()
@click.argument("filename")
def download(filename):
    response = requests.get(
        f"{FILE_SERVICE_URL}/files/download/{filename}",
        headers=get_headers(),
        stream=True
    )
    if response.status_code != 200:
        console.print(f"[red]Error: {response.json().get('detail', 'File not found')}[/red]")
        logger.warning(f"Download failed - file not found: {filename}")
        return
    with open(filename, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    console.print(f"[green]Downloaded:[/green] {filename}")
    logger.info(f"File downloaded successfully: {filename}")

@click.command()
@click.argument("filename")
def delete(filename):
    confirm = click.confirm(f"Are you sure you want to delete '{filename}'?")
    if not confirm:
        console.print("[yellow]Deletion cancelled.[/yellow]")
        logger.info(f"Deletion cancelled by user for file: {filename}")
        return
    response = requests.delete(
        f"{FILE_SERVICE_URL}/files/{filename}",
        headers=get_headers()
    )
    data = handle_response(response)
    console.print(f"[green]{data['message']}[/green]")
    logger.info(f"File deleted successfully: {filename}")

