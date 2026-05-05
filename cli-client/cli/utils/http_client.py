import requests
from rich.console import Console
from cli.utils.config import load_token

console = Console()

def get_headers() -> dict:
    token = load_token()
    if not token:
        console.print("[red]Not logged in. Run 'login' command first.[/red]")
        exit(1)
    return {"Authorization": f"Bearer {token}"}

def handle_response(response: requests.Response) -> dict:
    if response.status_code in (200, 201):
        return response.json()
    else:
        try:
            detail = response.json().get('detail', 'Something went wrong')
        except Exception:
            detail = f"Unexpected error (status {response.status_code})"
        console.print(f"[red]Error {response.status_code}: {detail}[/red]")
        exit(1)

