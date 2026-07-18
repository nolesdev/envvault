import click
import os
import getpass
from .core import (
    init_vault, get_var, set_var, delete_var, list_vars,
    use_env, export_env, import_env, diff_envs, share_vault
)
from .web import run_ui

def get_password(prompt="Vault Password: ", confirm=False):
    env_pass = os.environ.get("ENVVAULT_PASSWORD")
    if env_pass:
        return env_pass
    pw = getpass.getpass(prompt)
    if confirm:
        pw2 = getpass.getpass("Confirm Password: ")
        if pw != pw2:
            click.echo("Passwords do not match!")
            exit(1)
    return pw

@click.group()
def main():
    """EnvVault - Encrypted .env vault for developers"""
    pass

@main.command()
def init():
    """Initialize a new encrypted vault"""
    pw = get_password("Set Vault Password: ", confirm=True)
    try:
        init_vault(pw)
        click.echo("Vault initialized successfully.")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@main.command()
@click.argument('key_value')
def set(key_value):
    """Set a variable: KEY=VALUE"""
    if "=" not in key_value:
        click.echo("Format must be KEY=VALUE")
        return
    k, v = key_value.split("=", 1)
    pw = get_password()
    try:
        set_var(pw, k, v)
        click.echo(f"Set {k}")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@main.command()
@click.argument('key')
def get(key):
    """Get a variable's value"""
    pw = get_password()
    try:
        val = get_var(pw, key)
        if val is not None:
            click.echo(val)
        else:
            click.echo(f"Variable {key} not found.")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@main.command()
@click.argument('key')
def delete(key):
    """Delete a variable"""
    pw = get_password()
    try:
        delete_var(pw, key)
        click.echo(f"Deleted {key}")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@main.command()
def list():
    """List all variables in current environment"""
    pw = get_password()
    try:
        vars_dict = list_vars(pw)
        for k, v in vars_dict.items():
            click.echo(f"{k}={v}")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@main.command()
@click.argument('env_name')
def use(env_name):
    """Switch to a specific environment profile"""
    pw = get_password()
    try:
        use_env(pw, env_name)
        click.echo(f"Switched to environment: {env_name}")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@main.command()
def export():
    """Export current environment variables in .env format"""
    pw = get_password()
    try:
        click.echo(export_env(pw))
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@main.command()
@click.argument('file_path')
def import_vars(file_path):
    """Import variables from a .env file"""
    pw = get_password()
    try:
        with open(file_path, "r") as f:
            content = f.read()
        import_env(pw, content)
        click.echo(f"Imported variables from {file_path}")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@main.command()
@click.argument('env1')
@click.argument('env2')
def diff(env1, env2):
    """Show differences between two environments"""
    pw = get_password()
    try:
        diffs = diff_envs(pw, env1, env2)
        if not diffs:
            click.echo("No differences found.")
            return
        for k, v in diffs.items():
            click.echo(f"{k}:")
            click.echo(f"  - {env1}: {v['env1']}")
            click.echo(f"  - {env2}: {v['env2']}")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@main.command()
@click.option('--output', required=True, help="Output JSON file for sharing")
def share(output):
    """Share vault via encrypted JSON file"""
    try:
        share_vault("", output)
        click.echo(f"Vault shared to {output}")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@main.command()
@click.option('--port', default=5000, help="Port to run UI on")
def ui(port):
    """Launch the Web GUI dashboard"""
    pw = get_password()
    try:
        run_ui(pw, port)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
