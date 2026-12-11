
"""Process and SSH orchestration for the Tkinter lab dashboard.

The controller launches existing application scripts without modifying
their TCP business logic. Remote mode requires SSH key authentication.
"""

from __future__ import annotations

import queue
import shlex
import subprocess
import sys
import threading
from pathlib import Path
from typing import TextIO


class LabController:
    """Manage local processes and remote laboratory operations."""

    REMOTE_ROLES = {
        "serveur": {
            "script": "src/tcp_server.py",
            "pidfile": ".tcp_lab_server.pid",
            "logfile": "logs/server.log",
        },
        "client": {
            "script": "src/tcp_client.py",
            "pidfile": ".tcp_lab_client.pid",
            "logfile": "logs/client.log",
        },
    }

    LOCAL_PROCESSES = ("client", "serveur", "fin-rst")

    def __init__(
        self,
        project_root: Path,
        event_queue: queue.Queue[str],
    ) -> None:
        """Initialize the controller.

        Args:
            project_root: Absolute path to the project root.
            event_queue: Queue used to send messages to the GUI.
        """
        self.project_root = Path(project_root).resolve()
        self.events = event_queue
        self.processes: dict[str, subprocess.Popen[str]] = {}
        self._lock = threading.Lock()

        if not self.project_root.is_dir():
            raise ValueError(
                f"Répertoire du projet introuvable : {self.project_root}"
            )

    def emit(self, message: str) -> None:
        """Send a message to the GUI event queue."""
        self.events.put(message)

    def _read_output(
        self,
        name: str,
        process: subprocess.Popen[str],
    ) -> None:
        """Read process output in a background thread."""
        try:
            if process.stdout is not None:
                self._consume_output(name, process.stdout)
        finally:
            code = process.wait()

            self.emit(
                f"[{name}] Processus terminé (code {code})."
            )

            with self._lock:
                if self.processes.get(name) is process:
                    self.processes.pop(name, None)

    def _consume_output(
        self,
        name: str,
        output: TextIO,
    ) -> None:
        """Forward process output to the GUI."""
        for line in output:
            self.emit(f"[{name}] {line.rstrip()}")

    def start_local(
        self,
        name: str,
        script: str,
        args: list[str],
    ) -> None:
        """Start an existing Python script locally."""
        script_path = (
            self.project_root / "src" / script
        ).resolve()

        if not script_path.is_file():
            self.emit(
                f"[{name}] Script introuvable : {script_path}"
            )
            return

        with self._lock:
            current = self.processes.get(name)

            if current and current.poll() is None:
                self.emit(f"[{name}] Déjà en cours.")
                return

            command = [
                sys.executable,
                "-u",
                str(script_path),
                *args,
            ]

            self.emit(
                f"[{name}] Démarrage : {shlex.join(command)}"
            )

            try:
                process = subprocess.Popen(
                    command,
                    cwd=self.project_root,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    bufsize=1,
                )
            except OSError as exc:
                self.emit(
                    f"[{name}] Impossible de démarrer : {exc}"
                )
                return

            self.processes[name] = process

        threading.Thread(
            target=self._read_output,
            args=(name, process),
            daemon=True,
        ).start()

    def stop_local(self, name: str) -> None:
        """Stop a local process."""
        with self._lock:
            process = self.processes.get(name)

        if process is None or process.poll() is not None:
            self.emit(f"[{name}] Aucun processus actif.")
            return

        self.emit(f"[{name}] Arrêt demandé.")

        try:
            process.terminate()
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.emit(
                f"[{name}] Arrêt forcé du processus."
            )
            process.kill()
            process.wait()
        except OSError as exc:
            self.emit(f"[{name}] Erreur lors de l'arrêt : {exc}")

    def stop_all_local(self) -> None:
        """Stop all managed local processes."""
        for name in self.LOCAL_PROCESSES:
            self.stop_local(name)

    def start_local_server(
        self,
        host: str,
        port: int,
    ) -> None:
        """Start the existing TCP server."""
        self.start_local(
            "serveur",
            "tcp_server.py",
            [
                "--host",
                host,
                "--port",
                str(port),
            ],
        )

    def start_local_client(
        self,
        host: str,
        port: int,
        interval: float,
    ) -> None:
        """Start the existing TCP client."""
        self.start_local(
            "client",
            "tcp_client.py",
            [
                "--host",
                host,
                "--port",
                str(port),
                "--interval",
                str(interval),
            ],
        )

    def run_local_fin_rst(self) -> None:
        """Run the existing local FIN/RST demonstration."""
        mode = (
            "both"
            if sys.platform.startswith("linux")
            else "fin"
        )

        self.start_local(
            "fin-rst",
            "fin_rst_simulator.py",
            ["--mode", mode],
        )

        if mode == "fin":
            self.emit(
                "[INFO] Sur macOS/Windows, seule la démonstration "
                "FIN est lancée. La démonstration RST locale "
                "existante est prévue pour Linux."
            )

    # ---------------------------------------------------------
    # SSH operations
    # ---------------------------------------------------------

    @staticmethod
    def _remote_command(
        target: str,
        command: str,
        timeout: int = 12,
    ) -> subprocess.CompletedProcess[str]:
        """Execute a command on a remote machine using SSH."""
        return subprocess.run(
            [
                "ssh",
                "-o",
                "BatchMode=yes",
                "-o",
                "ConnectTimeout=5",
                target,
                command,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )

    @staticmethod
    def _remote_cd(
        path: str,
        command: str,
    ) -> str:
        """Build a safely quoted remote working-directory command."""
        return (
            f"cd {shlex.quote(path)} && {command}"
        )

    @staticmethod
    def _validate_role(role: str) -> dict[str, str]:
        """Return the configuration associated with a remote role."""
        try:
            return LabController.REMOTE_ROLES[role]
        except KeyError as exc:
            raise ValueError(
                f"Rôle distant non pris en charge : {role}"
            ) from exc

    def remote_test(self, target: str) -> None:
        """Check SSH connectivity."""
        result = self._remote_command(
            target,
            "printf 'SSH_OK\\n'",
        )

        self._report_remote(
            f"Test SSH {target}",
            result,
        )

    def remote_start(
        self,
        role: str,
        target: str,
        path: str,
        host: str,
        port: int,
    ) -> None:
        """Start the TCP client or server on a remote machine."""
        config = self._validate_role(role)

        script = config["script"]
        pidfile = config["pidfile"]
        logfile = config["logfile"]

        safe_host = shlex.quote(host)
        safe_script = shlex.quote(script)
        safe_pidfile = shlex.quote(pidfile)
        safe_logfile = shlex.quote(logfile)

        if role == "serveur":
            arguments = (
                f"--host {safe_host} "
                f"--port {int(port)}"
            )
        else:
            arguments = (
                f"--host {safe_host} "
                f"--port {int(port)} "
                "--interval 2"
            )

        command = (
            "mkdir -p logs; "
            f"if [ -f {safe_pidfile} ] && "
            f"kill -0 \"$(cat {safe_pidfile})\" 2>/dev/null; "
            "then "
            "echo ALREADY_RUNNING; "
            "else "
            f"nohup python3 -u {safe_script} {arguments} "
            f"> {safe_logfile} 2>&1 < /dev/null & "
            f"echo $! > {safe_pidfile}; "
            "echo STARTED; "
            "fi"
        )

        self._run_remote_async(
            f"Démarrage {role} ({target})",
            target,
            self._remote_cd(path, command),
        )

    def remote_stop(
        self,
        role: str,
        target: str,
        path: str,
    ) -> None:
        """Stop the selected remote process."""
        config = self._validate_role(role)
        pidfile = shlex.quote(config["pidfile"])

        command = (
            f"if [ -f {pidfile} ]; then "
            f"pid=$(cat {pidfile}); "
            "kill \"$pid\" 2>/dev/null || true; "
            f"rm -f {pidfile}; "
            "echo STOP_REQUESTED; "
            "else "
            "echo NOT_RUNNING; "
            "fi"
        )

        self._run_remote_async(
            f"Arrêt {role} ({target})",
            target,
            self._remote_cd(path, command),
        )

    def remote_tail(
        self,
        role: str,
        target: str,
        path: str,
    ) -> None:
        """Retrieve the last 60 lines of a remote log."""
        config = self._validate_role(role)
        logfile = shlex.quote(config["logfile"])

        command = (
            f"if [ -f {logfile} ]; then "
            f"tail -n 60 {logfile}; "
            "else "
            "echo 'Aucun journal disponible'; "
            "fi"
        )

        self._run_remote_async(
            f"Journal {role} ({target})",
            target,
            self._remote_cd(path, command),
        )

    def remote_inject(
        self,
        target: str,
        path: str,
        client_port: int,
        sequence: int,
        interface: str,
        mode: str,
    ) -> None:
        """Execute the existing RST simulation script on machine M."""
        if mode not in ("expected", "wrong"):
            raise ValueError(
                "Mode d'injection non pris en charge."
            )

        command = (
            "sudo -n python3 -u src/rst_simulation.py "
            f"--client-port {int(client_port)} "
            f"--seq {int(sequence)} "
            f"--mode {shlex.quote(mode)} "
            f"--iface {shlex.quote(interface)} "
            "--confirm-isolated-lab --send"
        )

        self._run_remote_async(
            f"Injection RST {mode} sur M ({target})",
            target,
            self._remote_cd(path, command),
            timeout=30,
        )

    # ---------------------------------------------------------
    # Asynchronous SSH execution
    # ---------------------------------------------------------

    def _run_remote_async(
        self,
        label: str,
        target: str,
        command: str,
        timeout: int = 15,
    ) -> None:
        """Execute an SSH operation without blocking the GUI."""

        def worker() -> None:
            self.emit(
                f"[SSH] {label} : connexion..."
            )

            try:
                result = self._remote_command(
                    target,
                    command,
                    timeout=timeout,
                )

                self._report_remote(label, result)

            except (
                OSError,
                subprocess.TimeoutExpired,
            ) as exc:
                self.emit(
                    f"[SSH] {label} : erreur : {exc}"
                )

        threading.Thread(
            target=worker,
            daemon=True,
        ).start()

    def _report_remote(
        self,
        label: str,
        result: subprocess.CompletedProcess[str],
    ) -> None:
        """Forward remote command output to the GUI."""
        if result.stdout.strip():
            for line in result.stdout.rstrip().splitlines():
                self.emit(
                    f"[SSH] {label} : {line}"
                )

        if result.stderr.strip():
            for line in result.stderr.rstrip().splitlines():
                self.emit(
                    f"[SSH][stderr] {label} : {line}"
                )

        if result.returncode == 0:
            self.emit(
                f"[SSH] {label} : terminé."
            )
        else:
            self.emit(
                f"[SSH] {label} : échec "
                f"(code {result.returncode}). "
                "Vérifie SSH, les droits et le chemin du projet."
            )
