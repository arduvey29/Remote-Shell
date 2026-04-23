import os
import shlex
import subprocess


class UI:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"

    CYAN = "\033[38;5;45m"
    BLUE = "\033[38;5;39m"
    GREEN = "\033[38;5;83m"
    YELLOW = "\033[38;5;220m"
    RED = "\033[38;5;203m"
    MAGENTA = "\033[38;5;177m"
    SLATE = "\033[38;5;250m"


PANEL_WIDTH = 92


def enable_windows_ansi():
    if os.name != "nt":
        return

    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint32()

        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        # If ANSI mode cannot be enabled, the script still works.
        pass


def paint(style, text):
    return f"{style}{text}{UI.RESET}"


def clip(text, width):
    if len(text) <= width:
        return text
    return text[: width - 3] + "..."


def panel(title, rows):
    inner = PANEL_WIDTH - 4

    print(paint(UI.CYAN, "+" + "=" * (PANEL_WIDTH - 2) + "+"))
    print(paint(UI.BOLD + UI.CYAN, f"| {clip(title, inner).ljust(inner)} |"))
    print(paint(UI.CYAN, "+" + "-" * (PANEL_WIDTH - 2) + "+"))

    for row in rows:
        print(paint(UI.SLATE, f"| {clip(row, inner).ljust(inner)} |"))

    print(paint(UI.CYAN, "+" + "=" * (PANEL_WIDTH - 2) + "+"))


def info(message):
    print(paint(UI.BLUE, f"[i] {message}"))


def success(message):
    print(paint(UI.GREEN, f"[+] {message}"))


def warn(message):
    print(paint(UI.YELLOW, f"[!] {message}"))


def fail(message):
    print(paint(UI.RED, f"[x] {message}"))


def shell_echo(command):
    print(paint(UI.DIM + UI.MAGENTA, f"$ {command}"))


def prompt(message):
    return input(paint(UI.BOLD + UI.YELLOW, f"[?] {message}: ")).strip()


def has_token(text, token):
    normalized = text.replace("/", " ")
    return token in normalized.split()


def q(value):
    return shlex.quote(str(value))


def run_command(command, input_text=None):
    shell_echo(" ".join(command))

    try:
        completed = subprocess.run(command, text=True, input=input_text, check=False)
    except FileNotFoundError:
        fail(f"Executable not found: {command[0]}")
        return 127
    except Exception as exc:
        fail(f"Execution error: {exc}")
        return 1

    if completed.returncode != 0:
        fail(f"Command failed with exit code {completed.returncode}.")

    return completed.returncode


def run_ssh(host, remote_command, tty=False, input_text=None):
    command = ["ssh"]
    if tty:
        command.append("-t")
    command.extend([host, remote_command])
    return run_command(command, input_text=input_text)


def run_scp(arguments):
    return run_command(["scp", *arguments])


def write_remote_file(host, remote_path, content):
    payload = content
    if payload and not payload.endswith("\n"):
        payload += "\n"
    return run_ssh(host, f"cat > {q(remote_path)}", input_text=payload)


def read_multiline(end_token="END"):
    lines = []
    info(f"Enter content line by line. Type '{end_token}' on a new line to finish.")

    while True:
        line = input()
        if line.strip().upper() == end_token.upper():
            break
        lines.append(line)

    return "\n".join(lines)


def build_intro_art():
    blocks = []

    try:
        from pyfiglet import Figlet

        figlet = Figlet(font="slant", width=110)
        blocks.append(figlet.renderText("Linux"))
        blocks.append(figlet.renderText("AutoUp"))
    except Exception:
        blocks.append("Linux AutoUp\n")

    try:
        import cowsay

        blocks.append(cowsay.get_output_string("tux", "Linux AutoUp ready"))
    except Exception:
        blocks.append(
            r"""
   .--.
  |o_o |
  |:_/ |
 //   \ \
(|     | )
/'\_   _/`\
\___)=(___/
"""
        )

    return "\n".join(part.rstrip("\n") for part in blocks) + "\n"


def show_intro():
    art = build_intro_art()

    print(paint(UI.CYAN, art))

    panel(
        "Linux Automation Command Deck",
        [
            "Use 'help' for the full list of commands and submenus.",
            "Use 'exit' to close the session cleanly.",
        ],
    )


def show_quick_menu():
    panel(
        "Quick Command Map",
        [
            "Core      : date | calendar | ip | list | help | exit",
            "Files     : read | create | write | delete file | top line | copy/cp | move/mv | find | locate",
            "Dirs      : new folder | delete folder | go to | navigate",
            "Users     : add user | delete user | group | switch user | sudo command",
            "Editors   : nano | vim",
            "Security  : permission | scp",
            "Containers: docker",
        ],
    )


def show_help():
    panel(
        "Basic System Commands",
        [
            "date                  : Show current date/time",
            "calendar              : Show calendar",
            "ip                    : Show network details",
            "list                  : List files in current directory",
            "file with permissions : Show permissions for a file",
        ],
    )

    panel(
        "File And Directory Operations",
        [
            "copy/cp               : Copy files/directories",
            "move/mv               : Move or rename files/directories",
            "find                  : Search files/folders with options",
            "locate                : Locate files using updatedb + locate",
            "read                  : Read file contents",
            "create                : Create a new file",
            "write                 : Append text to a file",
            "delete file           : Delete file",
            "top line              : Show top N lines from a file",
            "new folder/directory  : Create directory",
            "delete folder         : Delete directory",
            "go to/navigate        : Directory navigation menu",
        ],
    )

    panel(
        "User, Group, Access, And Containers",
        [
            "add user              : Add Linux user",
            "delete user           : Delete Linux user",
            "group                 : Group management submenu",
            "switch user/su        : Switch user remotely",
            "sudo command          : Run any command through sudo",
            "permission            : Modify file permissions",
            "scp                   : Transfer files securely",
            "docker                : Docker management submenu",
            "nano/vim              : Open files in text editors",
            "exit                  : Leave the program",
        ],
    )


def handle_find(host):
    while True:
        panel(
            "Find Options",
            [
                "1. Find by name",
                "2. Find by type",
                "3. Find by size",
                "4. Back to main menu",
            ],
        )

        option = prompt("Choose option (1-4)")

        if option == "1":
            search_path = prompt("Search path (default: current directory)") or "."
            name_pattern = prompt("Enter name pattern")
            if not name_pattern:
                warn("Name pattern cannot be empty.")
                continue
            run_ssh(host, f"find {q(search_path)} -name {q(name_pattern)}")

        elif option == "2":
            search_path = prompt("Search path (default: current directory)") or "."
            file_type = (prompt("Enter type (f=file, d=directory)") or "").lower().strip()[:1]

            if file_type not in {"f", "d", "l", "b", "c", "p", "s"}:
                warn("Invalid type. Use one of: f d l b c p s")
                continue

            run_ssh(host, f"find {q(search_path)} -type {file_type}")

        elif option == "3":
            search_path = prompt("Search path (default: current directory)") or "."
            size = prompt("Enter size (e.g., +100M, -1G)")
            if not size:
                warn("Size cannot be empty.")
                continue
            run_ssh(host, f"find {q(search_path)} -size {q(size)}")

        elif option == "4":
            break

        else:
            warn("Invalid option. Please choose 1-4.")


def handle_navigation(host):
    while True:
        panel(
            "Navigation Options",
            [
                "1. Go to specific path",
                "2. Find and go to folder by name",
                "3. Go to home directory",
                "4. Go back to previous directory",
                "5. Show current directory",
                "6. Back to main menu",
            ],
        )

        option = prompt("Choose option (1-6)")

        if option == "1":
            path = prompt("Enter the directory path")
            if not path:
                warn("Path cannot be empty.")
                continue

            result = run_ssh(host, f"cd {q(path)} && pwd && ls")
            if result == 0:
                success(f"Navigation successful: {path}")

        elif option == "2":
            folder_name = prompt("Enter folder name to search for")
            search_path = prompt("Search starting from (default: /)") or "/"

            if not folder_name:
                warn("Folder name cannot be empty.")
                continue

            info(f"Searching for folder '{folder_name}'...")
            run_ssh(host, f"find {q(search_path)} -type d -name {q(folder_name)} 2>/dev/null | head -10")

            specific_path = prompt("Enter one path from above results (or leave blank to cancel)")
            if specific_path:
                result = run_ssh(host, f"cd {q(specific_path)} && pwd && ls")
                if result == 0:
                    success(f"Navigation successful: {specific_path}")
            else:
                info("Navigation cancelled.")

        elif option == "3":
            run_ssh(host, "cd ~ && pwd && ls")

        elif option == "4":
            warn("Note: each SSH command starts a fresh shell; 'cd -' may not persist as expected.")
            run_ssh(host, "cd - && pwd")

        elif option == "5":
            run_ssh(host, "pwd")

        elif option == "6":
            break

        else:
            warn("Invalid option. Please choose 1-6.")


def handle_group(host):
    while True:
        panel(
            "Group Management",
            [
                "1. Add group",
                "2. Delete group",
                "3. List groups",
                "4. Show group members",
                "5. Add user to group",
                "6. Remove user from group",
                "7. Back to main menu",
            ],
        )

        option = prompt("Choose option (1-7)")

        if option == "1":
            group_name = prompt("Group name to create")
            if group_name:
                run_ssh(host, f"sudo groupadd {q(group_name)}")
                success(f"Group '{group_name}' created.")

        elif option == "2":
            group_name = prompt("Group name to delete")
            if group_name:
                run_ssh(host, f"sudo groupdel {q(group_name)}")
                success(f"Group '{group_name}' deleted.")

        elif option == "3":
            run_ssh(host, "cat /etc/group")

        elif option == "4":
            group_name = prompt("Group name")
            if group_name:
                run_ssh(host, f"getent group {q(group_name)}")

        elif option == "5":
            user = prompt("Username")
            group = prompt("Group name")

            if user and group:
                run_ssh(host, f"sudo usermod -aG {q(group)} {q(user)}")
                success(f"User '{user}' added to group '{group}'.")

        elif option == "6":
            user = prompt("Username")
            group = prompt("Group name")

            if user and group:
                run_ssh(host, f"sudo gpasswd -d {q(user)} {q(group)}")
                success(f"User '{user}' removed from group '{group}'.")

        elif option == "7":
            break

        else:
            warn("Invalid option. Please choose 1-7.")


def handle_scp(host):
    while True:
        panel(
            "SCP File Transfer",
            [
                "1. Upload file to remote server",
                "2. Download file from remote server",
                "3. Copy between remote servers",
                "4. Back to main menu",
            ],
        )

        option = prompt("Choose option (1-4)")

        if option == "1":
            local_file = prompt("Local file path")
            remote_path = prompt("Remote destination path")

            if local_file and remote_path:
                run_scp([local_file, f"{host}:{remote_path}"])

        elif option == "2":
            remote_file = prompt("Remote file path")
            local_path = prompt("Local destination path")

            if remote_file and local_path:
                run_scp([f"{host}:{remote_file}", local_path])

        elif option == "3":
            source_server = prompt("Source server (user@ip)")
            source_file = prompt("Source file path")
            dest_server = prompt("Destination server (user@ip)")
            dest_path = prompt("Destination path")

            if source_server and source_file and dest_server and dest_path:
                run_scp([f"{source_server}:{source_file}", f"{dest_server}:{dest_path}"])

        elif option == "4":
            break

        else:
            warn("Invalid option. Please choose 1-4.")


def handle_docker(host):
    while True:
        panel(
            "Docker Command Options",
            [
                "1. list images           2. list containers      3. add image",
                "4. create container      5. start container      6. attach container",
                "7. stop container        8. remove container     9. remove all containers",
                "10. remove image         11. commit container    12. make dockerfile",
                "13. build image          14. navigate             15. back to main menu",
            ],
        )

        docker_cmd = prompt("Choose a Docker command (1-15)").lower().strip()

        if docker_cmd == "1" or "list images" in docker_cmd:
            run_ssh(host, "sudo docker images")

        elif docker_cmd == "2" or "list containers" in docker_cmd:
            run_ssh(host, "sudo docker ps -a")

        elif docker_cmd == "3" or "add image" in docker_cmd:
            image = prompt("Enter image name (e.g., ubuntu)")
            if image:
                run_ssh(host, f"sudo docker pull {q(image)}")

        elif docker_cmd == "4" or "create container" in docker_cmd:
            image = prompt("Enter image name")
            name = prompt("Container name")
            if image and name:
                run_ssh(host, f"sudo docker run -dit --name {q(name)} {q(image)}")
                success(f"Container '{name}' created.")

        elif docker_cmd == "5" or "start container" in docker_cmd:
            container = prompt("Enter container name")
            if container:
                run_ssh(host, f"sudo docker start {q(container)}")

        elif docker_cmd == "6" or "attach container" in docker_cmd:
            container = prompt("Container name to attach")
            if container:
                run_ssh(host, f"sudo docker attach {q(container)}", tty=True)

        elif docker_cmd == "7" or "stop container" in docker_cmd:
            container = prompt("Container to stop")
            if container:
                run_ssh(host, f"sudo docker stop {q(container)}")

        elif docker_cmd == "8" or "remove container" in docker_cmd:
            container = prompt("Container to remove")
            if container:
                run_ssh(host, f"sudo docker rm {q(container)}")

        elif docker_cmd == "9" or "remove all containers" in docker_cmd:
            run_ssh(host, "sudo docker rm $(sudo docker ps -aq)")

        elif docker_cmd == "10" or "remove image" in docker_cmd:
            image = prompt("Image to delete")
            if image:
                run_ssh(host, f"sudo docker rmi {q(image)}")

        elif docker_cmd == "11" or "commit" in docker_cmd:
            container_id = prompt("Container name or ID to commit")
            new_image_name = prompt("New image name (e.g., myimage:v1)")

            if container_id and new_image_name:
                run_ssh(host, f"sudo docker commit {q(container_id)} {q(new_image_name)}")
                success(f"Container {container_id} committed as image {new_image_name}.")

        elif docker_cmd == "12" or "make dockerfile" in docker_cmd:
            path = prompt("Directory path to create Dockerfile (default: .)") or "."
            content = read_multiline("END")

            if path != ".":
                run_ssh(host, f"mkdir -p {q(path)}")

            remote_target = "Dockerfile" if path == "." else f"{path.rstrip('/')}/Dockerfile"
            result = write_remote_file(host, remote_target, content)
            if result == 0:
                success(f"Dockerfile created at {remote_target}")

        elif docker_cmd == "13" or "build image" in docker_cmd:
            dockerfile_path = prompt("Directory path containing Dockerfile")
            image_name = prompt("Name for new image (e.g., myapp:latest)")

            if dockerfile_path and image_name:
                run_ssh(host, f"sudo docker build -t {q(image_name)} {q(dockerfile_path)}")
                success(f"Image '{image_name}' built successfully.")

        elif docker_cmd == "14" or "navigate" in docker_cmd:
            path = prompt("Directory to switch to")
            if path:
                run_ssh(host, f"cd {q(path)} && pwd && ls")

        elif docker_cmd == "15" or "back" in docker_cmd:
            break

        else:
            warn("Invalid Docker command. Please choose 1-15.")


def main():
    enable_windows_ansi()
    show_intro()

    username = prompt("Enter your username")
    ip_address = prompt("Enter part of your IP address")

    if not username or not ip_address:
        fail("Username and IP address are required.")
        return

    host = f"{username}@{ip_address}"
    success(f"Connected target set to: {host}")
    info("Type 'help' anytime for command details.")

    while True:
        show_quick_menu()
        choice = prompt("What do you want Linux to perform").lower()

        if not choice:
            warn("No command entered. Try again.")
            continue

        if "help" in choice:
            show_help()

        elif "exit" in choice:
            success("Goodbye!")
            break

        elif "date" in choice:
            run_ssh(host, "date")

        elif "calendar" in choice or "calender" in choice:
            run_ssh(host, "cal")

        elif "ip" in choice:
            run_ssh(host, "ifconfig || ip a")

        elif "list" in choice and "permissions" not in choice:
            run_ssh(host, "ls")

        elif "file with permissions" in choice:
            target_file = prompt("Enter filename")
            if target_file:
                run_ssh(host, f"ls -l {q(target_file)}")

        elif "add user" in choice:
            new_user = prompt("New user name")
            if new_user:
                run_ssh(host, f"sudo useradd {q(new_user)}")
                run_ssh(host, f"sudo passwd {q(new_user)}", tty=True)

        elif "delete user" in choice:
            del_user = prompt("Username to delete")
            if del_user:
                run_ssh(host, f"sudo userdel {q(del_user)}")

        elif "install" in choice:
            pkg = prompt("Enter package name")
            if pkg:
                run_ssh(host, f"sudo yum install -y {q(pkg)} || sudo dnf install -y {q(pkg)} || sudo apt-get install -y {q(pkg)}")

        elif "read" in choice:
            target_file = prompt("Enter filename")
            if target_file:
                run_ssh(host, f"cat {q(target_file)}")

        elif "create" in choice and "container" not in choice and "dockerfile" not in choice:
            new_file = prompt("Enter filename")
            if new_file:
                run_ssh(host, f"touch {q(new_file)}")

        elif "write" in choice:
            target_file = prompt("Filename to write into")
            content = prompt("Content to write")
            if target_file:
                run_ssh(host, f"printf '%s\\n' {q(content)} >> {q(target_file)}")

        elif "delete file" in choice:
            del_file = prompt("Enter filename")
            if del_file:
                run_ssh(host, f"rm {q(del_file)}")

        elif "top line" in choice:
            file_name = prompt("Filename")
            lines = prompt("Number of lines to read") or "10"

            if not lines.isdigit():
                warn("Line count must be a positive integer.")
                continue

            if file_name:
                run_ssh(host, f"head -n {lines} {q(file_name)}")

        elif has_token(choice, "scp"):
            handle_scp(host)

        elif "copy" in choice or has_token(choice, "cp"):
            source = prompt("Source file/directory")
            destination = prompt("Destination")
            recursive = prompt("Copy recursively? (y/n)").lower()

            if source and destination:
                if recursive == "y":
                    run_ssh(host, f"cp -r {q(source)} {q(destination)}")
                else:
                    run_ssh(host, f"cp {q(source)} {q(destination)}")
                success(f"Copied {source} to {destination}")

        elif "move" in choice or has_token(choice, "mv"):
            source = prompt("Source file/directory")
            destination = prompt("Destination")
            if source and destination:
                run_ssh(host, f"mv {q(source)} {q(destination)}")
                success(f"Moved {source} to {destination}")

        elif "find" in choice:
            handle_find(host)

        elif "locate" in choice:
            filename = prompt("Enter filename to locate")
            if filename:
                info("Updating locate database first...")
                run_ssh(host, "sudo updatedb")
                run_ssh(host, f"locate {q(filename)}")

        elif "nano" in choice:
            filename = prompt("Enter filename to edit with nano")
            if filename:
                run_ssh(host, f"nano {q(filename)}", tty=True)

        elif "vim" in choice:
            filename = prompt("Enter filename to edit with vim")
            if filename:
                run_ssh(host, f"vim {q(filename)}", tty=True)

        elif "go to" in choice or "navigate" in choice:
            handle_navigation(host)

        elif "new folder" in choice or "new directory" in choice:
            dir_name = prompt("Directory name to create")
            parents = prompt("Create parent directories if needed? (y/n)").lower()

            if dir_name:
                if parents == "y":
                    run_ssh(host, f"mkdir -p {q(dir_name)}")
                else:
                    run_ssh(host, f"mkdir {q(dir_name)}")
                success(f"Directory '{dir_name}' created.")

        elif "delete folder" in choice or "delete directory" in choice or "rmdir" in choice:
            dir_name = prompt("Directory name to delete")
            force_delete = prompt("Force delete (remove non-empty directory)? (y/n)").lower()

            if not dir_name:
                warn("Directory name cannot be empty.")
                continue

            if force_delete == "y":
                confirm = prompt(f"Permanently delete '{dir_name}' and all contents? (yes/no)").lower()
                if confirm == "yes":
                    run_ssh(host, f"rm -rf {q(dir_name)}")
                    success(f"Directory '{dir_name}' and all contents deleted.")
                else:
                    info("Operation cancelled.")
            else:
                run_ssh(host, f"rmdir {q(dir_name)}")
                success(f"Empty directory '{dir_name}' deleted.")

        elif "group" in choice:
            handle_group(host)

        elif "switch user" in choice or has_token(choice, "su"):
            target_user = prompt("Username to switch to (default: root)") or "root"
            run_ssh(host, f"su - {q(target_user)}", tty=True)

        elif "sudo command" in choice:
            command = prompt("Enter command to run with sudo")
            if command:
                run_ssh(host, f"sudo {command}", tty=True)

        elif "permission" in choice:
            target_file = prompt("Enter filename")

            if not target_file:
                warn("Filename cannot be empty.")
                continue

            run_ssh(host, f"ls -l {q(target_file)}")

            user_type = prompt("Change for (owner/group/others)").lower()
            action = prompt("Add or remove permission").lower()
            perm = prompt("Permission to change (read/write/execute)").lower()

            ugo = {"owner": "u", "group": "g", "others": "o"}
            perms = {"read": "r", "write": "w", "execute": "x"}
            symbol = "+" if "add" in action else "-"

            if user_type in ugo and perm in perms:
                run_ssh(host, f"chmod {ugo[user_type]}{symbol}{perms[perm]} {q(target_file)}")
                success("Permission update command sent.")
            else:
                warn("Invalid permission operation.")

        elif "docker" in choice:
            handle_docker(host)

        else:
            warn("Command not recognized. Type 'help' to see available commands.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        info("Session interrupted by user.")