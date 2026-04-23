# Linux Automation

A command-line Linux automation helper built with Python and SSH.

This project provides an interactive command deck to perform common Linux tasks remotely, such as file operations, user/group management, permissions, navigation, package install, SCP transfers, and Docker commands.

![Linux Automation Title](snippets/image.png)

## How It Works

1. Run the script.
2. Enter your username and target host/IP.
3. Choose actions from the menu-driven interface.
4. Commands are executed remotely over SSH.

![How It Works](snippets/image2.png)

## Features

- Interactive terminal UI with colorized output
- SSH-based remote command execution
- File and directory operations
- User and group management
- Permission management
- SCP upload/download and remote copy
- Docker command submenu
- Nano/Vim support for remote editing

## Project Structure

- `ssh.py`: Main CLI application
- `snippets/image.png`: Title image
- `snippets/image2.png`: Workflow/demo image

## Requirements

- Python 3.10+
- OpenSSH client available in PATH
- Network access to target Linux host
- Proper SSH credentials and sudo permissions (for privileged commands)

Optional (for enhanced intro ASCII art):

- `pyfiglet`
- `cowsay`

## Setup

### 1. Create and activate virtual environment

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Windows (cmd):

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install optional dependencies

```bash
pip install pyfiglet cowsay
```

### 3. Run

```bash
python ssh.py
```

## Usage Notes

- The app sends each action as a separate SSH command.
- Directory changes do not persist between independent SSH calls.
- Use caution with destructive actions like delete/remove operations.

## Security Notes

- Prefer SSH key-based authentication over passwords.
- Use least-privilege users whenever possible.
- Review commands before running them in production systems.

## License

Add your preferred license here (for example, MIT).
