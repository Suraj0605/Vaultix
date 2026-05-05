import click
from cli.commands.auth import login, register
from cli.commands.files import upload, list_files, download, delete
from cli.commands.admin import list_users, change_role, deactivate_user

@click.group()
def cli():
    pass

cli.add_command(login)
cli.add_command(register)
cli.add_command(upload)
cli.add_command(list_files, name="list-files")
cli.add_command(download)
cli.add_command(delete)
cli.add_command(list_users, name="list-users")
cli.add_command(change_role, name="change-role")
cli.add_command(deactivate_user, name="deactivate-user")

if __name__ == "__main__":
    cli()