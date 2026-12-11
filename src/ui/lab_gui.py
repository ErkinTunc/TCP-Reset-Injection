
"""Interface graphique du laboratoire TCP Reset Injection.

Cette interface permet de piloter :
- une simulation TCP locale ;
- un laboratoire isolé composé de trois machines virtuelles ;
- la consultation des journaux ;
- une injection RST pédagogique depuis la machine M.

La logique réseau reste dans les scripts existants et dans LabController.
"""

from __future__ import annotations

import queue
import tkinter as tk

from pathlib import Path
from tkinter import messagebox, ttk

from src.ui.lab_controller import LabController


# ---------------------------------------------------------------------------
# Configuration générale
# ---------------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

WINDOW_TITLE = "TCP Reset Injection Lab"
WINDOW_SIZE = "1120x780"
MINIMUM_SIZE = (950, 650)

DEFAULT_SERVER = "student@10.10.0.20"
DEFAULT_CLIENT = "student@10.10.0.10"
DEFAULT_ATTACKER = "student@10.10.0.30"

DEFAULT_REMOTE_PATH = "/home/student/TCP-Reset-Injection-lab"

DEFAULT_LOCAL_HOST = "127.0.0.1"
DEFAULT_SERVER_HOST = "10.10.0.20"
DEFAULT_TCP_PORT = 9000
DEFAULT_INTERVAL = 1.0

LOG_POLL_INTERVAL = 150


# ---------------------------------------------------------------------------
# Interface principale
# ---------------------------------------------------------------------------

class LabGUI:
    """Fenêtre principale du tableau de bord TCP Reset Injection."""

    def __init__(self, root: tk.Tk) -> None:
        """Initialise la fenêtre, le contrôleur et les composants graphiques."""
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry(WINDOW_SIZE)
        self.root.minsize(*MINIMUM_SIZE)

        self.event_queue: queue.Queue[str] = queue.Queue()
        self.controller = LabController(
            project_root=PROJECT_ROOT,
            event_queue=self.event_queue,
        )

        self.local_server_running = False
        self.local_client_running = False

        self._configure_style()
        self._create_menu()
        self._create_header()
        self._create_notebook()
        self._create_log_panel()
        self._create_status_bar()

        self._build_dashboard_tab()
        self._build_local_tab()
        self._build_remote_tab()
        self._build_guide_tab()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.after(LOG_POLL_INTERVAL, self._poll_logs)

    # ------------------------------------------------------------------
    # Configuration graphique
    # ------------------------------------------------------------------

    def _configure_style(self) -> None:
        """Configure les styles ttk utilisés dans l'application."""
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Title.TLabel",
            font=("Helvetica", 19, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            font=("Helvetica", 10),
        )
        style.configure(
            "Section.TLabel",
            font=("Helvetica", 12, "bold"),
        )
        style.configure(
            "Primary.TButton",
            padding=(10, 7),
        )
        style.configure(
            "Danger.TButton",
            padding=(10, 7),
        )
        style.configure(
            "TNotebook.Tab",
            padding=(14, 8),
        )

    def _create_menu(self) -> None:
        """Crée la barre de menu."""
        menu_bar = tk.Menu(self.root)

        application_menu = tk.Menu(menu_bar, tearoff=False)
        application_menu.add_command(
            label="Quitter",
            command=self._on_close,
        )

        help_menu = tk.Menu(menu_bar, tearoff=False)
        help_menu.add_command(
            label="À propos",
            command=self._show_about,
        )

        menu_bar.add_cascade(
            label="Application",
            menu=application_menu,
        )
        menu_bar.add_cascade(
            label="Aide",
            menu=help_menu,
        )

        self.root.config(menu=menu_bar)

    def _create_header(self) -> None:
        """Crée l'en-tête de l'application."""
        header = ttk.Frame(self.root, padding=(18, 12))
        header.pack(fill=tk.X)

        title = ttk.Label(
            header,
            text="TCP Reset Injection Lab",
            style="Title.TLabel",
        )
        title.pack(anchor=tk.W)

        subtitle = ttk.Label(
            header,
            text=(
                "Environnement pédagogique de simulation TCP, "
                "d'observation et d'injection RST."
            ),
            style="Subtitle.TLabel",
        )
        subtitle.pack(anchor=tk.W, pady=(4, 0))

        ttk.Separator(self.root).pack(fill=tk.X)

    def _create_notebook(self) -> None:
        """Crée les quatre onglets principaux."""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(
            fill=tk.BOTH,
            expand=True,
            padx=12,
            pady=10,
        )

        self.dashboard_tab = ttk.Frame(
            self.notebook,
            padding=14,
        )
        self.local_tab = ttk.Frame(
            self.notebook,
            padding=14,
        )
        self.remote_tab = ttk.Frame(
            self.notebook,
            padding=14,
        )
        self.guide_tab = ttk.Frame(
            self.notebook,
            padding=14,
        )

        self.notebook.add(
            self.dashboard_tab,
            text="Tableau de bord",
        )
        self.notebook.add(
            self.local_tab,
            text="Mode local",
        )
        self.notebook.add(
            self.remote_tab,
            text="Laboratoire 3 VM",
        )
        self.notebook.add(
            self.guide_tab,
            text="Guide pédagogique",
        )

    def _create_log_panel(self) -> None:
        """Crée le panneau commun d'affichage des journaux."""
        container = ttk.LabelFrame(
            self.root,
            text="Journal d'exécution",
            padding=8,
        )
        container.pack(
            fill=tk.BOTH,
            expand=False,
            padx=12,
            pady=(0, 8),
        )

        self.log_text = tk.Text(
            container,
            height=8,
            wrap=tk.WORD,
            state=tk.DISABLED,
            font=("Menlo", 9),
        )
        self.log_text.pack(
            side=tk.LEFT,
            fill=tk.BOTH,
            expand=True,
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient=tk.VERTICAL,
            command=self.log_text.yview,
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.log_text.configure(
            yscrollcommand=scrollbar.set,
        )

        actions = ttk.Frame(self.root, padding=(12, 0, 12, 8))
        actions.pack(fill=tk.X)

        ttk.Button(
            actions,
            text="Effacer les journaux",
            command=self._clear_logs,
        ).pack(side=tk.RIGHT)

    def _create_status_bar(self) -> None:
        """Crée la barre d'état en bas de la fenêtre."""
        self.status_var = tk.StringVar(
            value="Prêt",
        )

        status_bar = ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
            padding=(8, 4),
        )
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    # ------------------------------------------------------------------
    # Onglet tableau de bord
    # ------------------------------------------------------------------

    def _build_dashboard_tab(self) -> None:
        """Construit le tableau de bord principal."""
        ttk.Label(
            self.dashboard_tab,
            text="Vue générale du laboratoire",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 12))

        description = (
            "Ce tableau de bord permet de choisir le mode d'exécution "
            "et de suivre les opérations réalisées."
        )

        ttk.Label(
            self.dashboard_tab,
            text=description,
            wraplength=850,
        ).pack(anchor=tk.W, pady=(0, 18))

        cards = ttk.Frame(self.dashboard_tab)
        cards.pack(fill=tk.X, pady=8)

        self._create_dashboard_card(
            cards,
            "Mode local",
            "Exécuter le client et le serveur TCP sur cette machine.",
            "Ouvrir le mode local",
            lambda: self.notebook.select(self.local_tab),
        )

        self._create_dashboard_card(
            cards,
            "Laboratoire 3 VM",
            "Piloter les machines A, B et M par SSH.",
            "Ouvrir le laboratoire",
            lambda: self.notebook.select(self.remote_tab),
        )

        topology = ttk.LabelFrame(
            self.dashboard_tab,
            text="Topologie du laboratoire",
            padding=12,
        )
        topology.pack(fill=tk.X, pady=(20, 10))

        topology_text = (
            "A — Client TCP       10.10.0.10\n"
            "B — Serveur TCP      10.10.0.20:9000\n"
            "M — Simulateur RST   10.10.0.30\n\n"
            "Les trois machines doivent être connectées à un réseau "
            "privé isolé, sans exposition à un réseau tiers."
        )

        ttk.Label(
            topology,
            text=topology_text,
            justify=tk.LEFT,
            font=("Menlo", 10),
        ).pack(anchor=tk.W)

        warning = ttk.Label(
            self.dashboard_tab,
            text=(
                "Attention : les opérations d'injection doivent être "
                "réalisées uniquement dans le laboratoire isolé prévu "
                "pour ce TP."
            ),
            wraplength=850,
        )
        warning.pack(anchor=tk.W, pady=(15, 0))

    def _create_dashboard_card(
        self,
        parent: ttk.Frame,
        title: str,
        description: str,
        button_text: str,
        command: object,
    ) -> None:
        """Crée une carte d'accès rapide au tableau de bord."""
        card = ttk.LabelFrame(
            parent,
            text=title,
            padding=12,
        )
        card.pack(
            side=tk.LEFT,
            fill=tk.BOTH,
            expand=True,
            padx=(0, 10),
        )

        ttk.Label(
            card,
            text=description,
            wraplength=280,
            justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(0, 12))

        ttk.Button(
            card,
            text=button_text,
            command=command,
        ).pack(anchor=tk.W)

    # ------------------------------------------------------------------
    # Onglet mode local
    # ------------------------------------------------------------------

    def _build_local_tab(self) -> None:
        """Construit l'interface de simulation locale."""
        ttk.Label(
            self.local_tab,
            text="Simulation TCP locale",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 12))

        configuration = ttk.LabelFrame(
            self.local_tab,
            text="Configuration réseau",
            padding=12,
        )
        configuration.pack(fill=tk.X, pady=(0, 12))

        self.local_host_var = tk.StringVar(
            value=DEFAULT_LOCAL_HOST,
        )
        self.local_port_var = tk.StringVar(
            value=str(DEFAULT_TCP_PORT),
        )
        self.local_interval_var = tk.StringVar(
            value=str(DEFAULT_INTERVAL),
        )

        self._add_entry_row(
            configuration,
            "Adresse du serveur :",
            self.local_host_var,
            0,
        )
        self._add_entry_row(
            configuration,
            "Port TCP :",
            self.local_port_var,
            1,
        )
        self._add_entry_row(
            configuration,
            "Intervalle client (s) :",
            self.local_interval_var,
            2,
        )

        controls = ttk.LabelFrame(
            self.local_tab,
            text="Contrôle des processus",
            padding=12,
        )
        controls.pack(fill=tk.X, pady=(0, 12))

        ttk.Button(
            controls,
            text="Démarrer le serveur",
            command=self._local_start_server,
        ).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Button(
            controls,
            text="Démarrer le client",
            command=self._local_start_client,
        ).pack(side=tk.LEFT, padx=8)

        ttk.Button(
            controls,
            text="Arrêter le client",
            command=lambda: self._local_stop("client"),
        ).pack(side=tk.LEFT, padx=8)

        ttk.Button(
            controls,
            text="Arrêter le serveur",
            command=lambda: self._local_stop("server"),
        ).pack(side=tk.LEFT, padx=8)

        ttk.Button(
            controls,
            text="Tout arrêter",
            command=self._local_stop_all,
        ).pack(side=tk.LEFT, padx=8)

        self.local_status_var = tk.StringVar(
            value="Serveur : arrêté | Client : arrêté",
        )

        ttk.Label(
            self.local_tab,
            textvariable=self.local_status_var,
        ).pack(anchor=tk.W, pady=8)

        note = (
            "Le mode local sert à observer le fonctionnement de la "
            "communication TCP. Les comportements RST dépendant du "
            "système d'exploitation peuvent différer de ceux observés "
            "dans le laboratoire Linux."
        )

        ttk.Label(
            self.local_tab,
            text=note,
            wraplength=850,
        ).pack(anchor=tk.W, pady=(10, 0))

    def _local_values(self) -> tuple[str, int, float] | None:
        """Valide et retourne les paramètres de la simulation locale."""
        host = self.local_host_var.get().strip()

        try:
            port = int(self.local_port_var.get())
            interval = float(self.local_interval_var.get())
        except ValueError:
            messagebox.showerror(
                "Configuration invalide",
                "Le port et l'intervalle doivent être numériques.",
            )
            return None

        if not host:
            messagebox.showerror(
                "Configuration invalide",
                "L'adresse du serveur est obligatoire.",
            )
            return None

        if not 1 <= port <= 65535:
            messagebox.showerror(
                "Configuration invalide",
                "Le port doit être compris entre 1 et 65535.",
            )
            return None

        if interval <= 0:
            messagebox.showerror(
                "Configuration invalide",
                "L'intervalle doit être strictement positif.",
            )
            return None

        return host, port, interval

    def _local_start_server(self) -> None:
        """Démarre le serveur TCP local."""
        values = self._local_values()
        if values is None:
            return

        _, port, _ = values

        try:
            self.controller.start_local(
                name="server",
                script="tcp_server.py",
                args=[
                    "--host",
                    DEFAULT_LOCAL_HOST,
                    "--port",
                    str(port),
                ],
            )
            self.local_server_running = True
            self._update_local_status()
            self._log("Démarrage du serveur TCP local demandé.")
            self._set_status("Serveur local en cours de démarrage.")
        except (OSError, RuntimeError, ValueError) as error:
            self._show_error("Démarrage du serveur", error)

    def _local_start_client(self) -> None:
        """Démarre le client TCP local."""
        values = self._local_values()
        if values is None:
            return

        host, port, interval = values

        try:
            self.controller.start_local(
                name="client",
                script="tcp_client.py",
                args=[
                    "--host",
                    host,
                    "--port",
                    str(port),
                    "--interval",
                    str(interval),
                ],
            )
            self.local_client_running = True
            self._update_local_status()
            self._log("Démarrage du client TCP local demandé.")
            self._set_status("Client local en cours de démarrage.")
        except (OSError, RuntimeError, ValueError) as error:
            self._show_error("Démarrage du client", error)

    def _local_stop(self, name: str) -> None:
        """Arrête un processus local."""
        try:
            self.controller.stop_local(name)

            if name == "server":
                self.local_server_running = False
            elif name == "client":
                self.local_client_running = False

            self._update_local_status()
            self._log(f"Arrêt du processus local : {name}.")
            self._set_status(f"Processus {name} arrêté.")
        except (OSError, RuntimeError, ValueError) as error:
            self._show_error("Arrêt du processus", error)

    def _local_stop_all(self) -> None:
        """Arrête tous les processus locaux."""
        try:
            self.controller.stop_all_local()
            self.local_server_running = False
            self.local_client_running = False

            self._update_local_status()
            self._log("Arrêt de tous les processus locaux demandé.")
            self._set_status("Tous les processus locaux sont arrêtés.")
        except (OSError, RuntimeError, ValueError) as error:
            self._show_error("Arrêt des processus", error)

    def _update_local_status(self) -> None:
        """Actualise l'indicateur d'état des processus locaux."""
        server_status = (
            "en cours" if self.local_server_running else "arrêté"
        )
        client_status = (
            "en cours" if self.local_client_running else "arrêté"
        )

        self.local_status_var.set(
            f"Serveur : {server_status} | Client : {client_status}"
        )

    # ------------------------------------------------------------------
    # Onglet laboratoire distant
    # ------------------------------------------------------------------

    def _build_remote_tab(self) -> None:
        """Construit l'interface de pilotage des trois machines virtuelles."""
        ttk.Label(
            self.remote_tab,
            text="Laboratoire distribué — 3 machines virtuelles",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 12))

        ssh_frame = ttk.LabelFrame(
            self.remote_tab,
            text="Connexion SSH et chemins",
            padding=12,
        )
        ssh_frame.pack(fill=tk.X, pady=(0, 12))

        self.server_target_var = tk.StringVar(
            value=DEFAULT_SERVER,
        )
        self.client_target_var = tk.StringVar(
            value=DEFAULT_CLIENT,
        )
        self.attacker_target_var = tk.StringVar(
            value=DEFAULT_ATTACKER,
        )
        self.remote_path_var = tk.StringVar(
            value=DEFAULT_REMOTE_PATH,
        )

        self._add_entry_row(
            ssh_frame,
            "Machine B — serveur :",
            self.server_target_var,
            0,
        )
        self._add_entry_row(
            ssh_frame,
            "Machine A — client :",
            self.client_target_var,
            1,
        )
        self._add_entry_row(
            ssh_frame,
            "Machine M — simulateur :",
            self.attacker_target_var,
            2,
        )
        self._add_entry_row(
            ssh_frame,
            "Répertoire du projet distant :",
            self.remote_path_var,
            3,
        )

        server_frame = ttk.LabelFrame(
            self.remote_tab,
            text="Machine B — serveur TCP",
            padding=10,
        )
        server_frame.pack(fill=tk.X, pady=(0, 8))

        ttk.Button(
            server_frame,
            text="Démarrer le serveur",
            command=self._remote_start_server,
        ).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Button(
            server_frame,
            text="Arrêter le serveur",
            command=lambda: self._remote_stop("server"),
        ).pack(side=tk.LEFT, padx=8)

        ttk.Button(
            server_frame,
            text="Afficher les journaux",
            command=lambda: self._remote_logs("server"),
        ).pack(side=tk.LEFT, padx=8)

        client_frame = ttk.LabelFrame(
            self.remote_tab,
            text="Machine A — client TCP",
            padding=10,
        )
        client_frame.pack(fill=tk.X, pady=(0, 8))

        ttk.Button(
            client_frame,
            text="Démarrer le client",
            command=self._remote_start_client,
        ).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Button(
            client_frame,
            text="Arrêter le client",
            command=lambda: self._remote_stop("client"),
        ).pack(side=tk.LEFT, padx=8)

        ttk.Button(
            client_frame,
            text="Afficher les journaux",
            command=lambda: self._remote_logs("client"),
        ).pack(side=tk.LEFT, padx=8)

        injection_frame = ttk.LabelFrame(
            self.remote_tab,
            text="Machine M — injection RST pédagogique",
            padding=12,
        )
        injection_frame.pack(fill=tk.X, pady=(0, 8))

        self.client_port_var = tk.StringVar()
        self.sequence_var = tk.StringVar()
        self.interface_var = tk.StringVar(
            value="eth0",
        )
        self.injection_mode_var = tk.StringVar(
            value="expected",
        )

        self._add_entry_row(
            injection_frame,
            "Port source du client A :",
            self.client_port_var,
            0,
        )
        self._add_entry_row(
            injection_frame,
            "Numéro de séquence TCP :",
            self.sequence_var,
            1,
        )
        self._add_entry_row(
            injection_frame,
            "Interface réseau de M :",
            self.interface_var,
            2,
        )

        ttk.Label(
            injection_frame,
            text="Mode de séquence :",
        ).grid(
            row=3,
            column=0,
            sticky=tk.W,
            padx=5,
            pady=5,
        )

        mode_frame = ttk.Frame(injection_frame)
        mode_frame.grid(
            row=3,
            column=1,
            sticky=tk.W,
            padx=5,
            pady=5,
        )

        ttk.Radiobutton(
            mode_frame,
            text="Séquence attendue",
            variable=self.injection_mode_var,
            value="expected",
        ).pack(side=tk.LEFT, padx=(0, 12))

        ttk.Radiobutton(
            mode_frame,
            text="Séquence incorrecte",
            variable=self.injection_mode_var,
            value="wrong",
        ).pack(side=tk.LEFT)

        ttk.Button(
            injection_frame,
            text="Préparer l'injection RST",
            command=self._remote_inject,
        ).grid(
            row=4,
            column=1,
            sticky=tk.W,
            padx=5,
            pady=(10, 4),
        )

        ttk.Label(
            injection_frame,
            text=(
                "Utiliser uniquement les paramètres relevés pendant "
                "une capture de la session TCP du laboratoire."
            ),
            wraplength=800,
        ).grid(
            row=5,
            column=0,
            columnspan=2,
            sticky=tk.W,
            padx=5,
            pady=(6, 0),
        )

    def _ssh_values(self) -> tuple[str, str, str, str]:
        """Retourne les cibles SSH et le chemin du projet distant."""
        server = self.server_target_var.get().strip()
        client = self.client_target_var.get().strip()
        attacker = self.attacker_target_var.get().strip()
        remote_path = self.remote_path_var.get().strip()

        if not all((server, client, attacker, remote_path)):
            raise ValueError(
                "Les trois cibles SSH et le chemin distant sont obligatoires."
            )

        return server, client, attacker, remote_path

    def _remote_server_address(self) -> str:
        """Retourne l'adresse IP de la machine B."""
        return DEFAULT_SERVER_HOST

    def _remote_start_server(self) -> None:
        """Démarre le serveur TCP sur la machine B."""
        try:
            server, _, _, remote_path = self._ssh_values()

            self.controller.remote_start(
                role="server",
                target=server,
                path=remote_path,
                host=self._remote_server_address(),
                port=DEFAULT_TCP_PORT,
            )

            self._log("Commande de démarrage envoyée à la machine B.")
            self._set_status("Démarrage du serveur distant demandé.")
        except (OSError, RuntimeError, ValueError) as error:
            self._show_error("Serveur distant", error)

    def _remote_start_client(self) -> None:
        """Démarre le client TCP sur la machine A."""
        try:
            _, client, _, remote_path = self._ssh_values()

            self.controller.remote_start(
                role="client",
                target=client,
                path=remote_path,
                host=self._remote_server_address(),
                port=DEFAULT_TCP_PORT,
            )

            self._log("Commande de démarrage envoyée à la machine A.")
            self._set_status("Démarrage du client distant demandé.")
        except (OSError, RuntimeError, ValueError) as error:
            self._show_error("Client distant", error)

    def _remote_stop(self, role: str) -> None:
        """Arrête le serveur ou le client sur sa machine distante."""
        try:
            server, client, _, remote_path = self._ssh_values()

            target = server if role == "server" else client

            self.controller.remote_stop(
                role=role,
                target=target,
                path=remote_path,
            )

            self._log(f"Commande d'arrêt envoyée : {role}.")
            self._set_status(f"Arrêt distant demandé : {role}.")
        except (OSError, RuntimeError, ValueError) as error:
            self._show_error("Arrêt distant", error)

    def _remote_logs(self, role: str) -> None:
        """Demande l'affichage des journaux d'un processus distant."""
        try:
            server, client, _, remote_path = self._ssh_values()

            target = server if role == "server" else client

            self.controller.remote_tail(
                role=role,
                target=target,
                path=remote_path,
            )

            self._log(f"Consultation des journaux demandée : {role}.")
            self._set_status(f"Journaux distants demandés : {role}.")
        except (OSError, RuntimeError, ValueError) as error:
            self._show_error("Journaux distants", error)

    def _remote_inject(self) -> None:
        """Valide les paramètres puis demande une injection RST."""
        try:
            _, _, attacker, remote_path = self._ssh_values()

            client_port = int(self.client_port_var.get())
            sequence = int(self.sequence_var.get())
            interface = self.interface_var.get().strip()
            mode = self.injection_mode_var.get()

            if not 1 <= client_port <= 65535:
                raise ValueError(
                    "Le port client doit être compris entre 1 et 65535."
                )

            if sequence < 0:
                raise ValueError(
                    "Le numéro de séquence ne peut pas être négatif."
                )

            if not interface:
                raise ValueError(
                    "L'interface réseau de M est obligatoire."
                )

            if mode not in {"expected", "wrong"}:
                raise ValueError("Le mode d'injection est invalide.")

            confirmed = messagebox.askyesno(
                "Confirmation de sécurité",
                (
                    "Confirmer la demande d'injection RST ?\n\n"
                    "Cette opération doit être réalisée exclusivement "
                    "dans le réseau privé isolé du TP.\n\n"
                    f"Machine M : {attacker}\n"
                    f"Port client : {client_port}\n"
                    f"Séquence : {sequence}\n"
                    f"Interface : {interface}\n"
                    f"Mode : {mode}\n\n"
                    "Continuer ?"
                ),
                icon=messagebox.WARNING,
            )

            if not confirmed:
                self._log("Demande d'injection annulée par l'utilisateur.")
                return

            self.controller.remote_inject(
                target=attacker,
                path=remote_path,
                client_port=client_port,
                sequence=sequence,
                interface=interface,
                mode=mode,
            )

            self._log(
                "Demande d'injection RST transmise à la machine M."
            )
            self._set_status("Demande d'injection RST envoyée.")
        except (OSError, RuntimeError, ValueError) as error:
            self._show_error("Injection RST", error)

    # ------------------------------------------------------------------
    # Onglet guide pédagogique
    # ------------------------------------------------------------------

    def _build_guide_tab(self) -> None:
        """Construit le guide d'utilisation du laboratoire."""
        ttk.Label(
            self.guide_tab,
            text="Guide de manipulation",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 12))

        guide_text = (
            "1. Préparer l'environnement\n"
            "   Vérifier que les trois machines virtuelles sont démarrées "
            "et connectées au réseau privé isolé.\n\n"
            "2. Démarrer le serveur\n"
            "   Sur B (10.10.0.20), démarrer le serveur TCP sur le port 9000.\n\n"
            "3. Démarrer le client\n"
            "   Sur A (10.10.0.10), démarrer le client et vérifier "
            "l'échange des messages PING/ACK.\n\n"
            "4. Observer la connexion\n"
            "   Capturer le trafic avec Wireshark sur A ou sur un point "
            "d'observation adapté.\n\n"
            "5. Relever les informations TCP\n"
            "   Identifier le port source éphémère du client et le numéro "
            "de séquence/ACK correspondant à la session observée.\n\n"
            "6. Effectuer les essais\n"
            "   Comparer le comportement avec une séquence attendue et "
            "une séquence incorrecte, sur des sessions de test distinctes.\n\n"
            "7. Analyser les résultats\n"
            "   Vérifier si la pile TCP accepte le RST ou le rejette. "
            "La présence d'un paquet dans la capture ne prouve pas à elle "
            "seule que la connexion a été réinitialisée.\n\n"
            "Filtres Wireshark utiles\n"
            "   tcp.port == 9000\n"
            "   tcp.flags.reset == 1\n\n"
            "Pour faciliter la lecture des numéros de séquence, désactiver "
            "les numéros de séquence relatifs dans les préférences TCP "
            "de Wireshark."
        )

        guide_box = ttk.Frame(self.guide_tab)
        guide_box.pack(fill=tk.BOTH, expand=True)

        guide_scrollbar = ttk.Scrollbar(
            guide_box,
            orient=tk.VERTICAL,
        )
        guide_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        guide_content = tk.Text(
            guide_box,
            wrap=tk.WORD,
            font=("Helvetica", 10),
            padx=10,
            pady=10,
            yscrollcommand=guide_scrollbar.set,
        )
        guide_content.pack(
            side=tk.LEFT,
            fill=tk.BOTH,
            expand=True,
        )

        guide_scrollbar.configure(
            command=guide_content.yview,
        )

        guide_content.insert(tk.END, guide_text)
        guide_content.configure(state=tk.DISABLED)

        filters = ttk.LabelFrame(
            self.guide_tab,
            text="Filtres Wireshark",
            padding=10,
        )
        filters.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(
            filters,
            text="Copier tcp.port == 9000",
            command=lambda: self._copy_text("tcp.port == 9000"),
        ).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Button(
            filters,
            text="Copier tcp.flags.reset == 1",
            command=lambda: self._copy_text(
                "tcp.flags.reset == 1"
            ),
        ).pack(side=tk.LEFT, padx=8)

    # ------------------------------------------------------------------
    # Composants et utilitaires
    # ------------------------------------------------------------------

    @staticmethod
    def _add_entry_row(
        parent: ttk.Frame,
        label_text: str,
        variable: tk.StringVar,
        row: int,
    ) -> None:
        """Ajoute un libellé et un champ de saisie dans une grille."""
        ttk.Label(
            parent,
            text=label_text,
        ).grid(
            row=row,
            column=0,
            sticky=tk.W,
            padx=5,
            pady=5,
        )

        ttk.Entry(
            parent,
            textvariable=variable,
            width=42,
        ).grid(
            row=row,
            column=1,
            sticky=tk.EW,
            padx=5,
            pady=5,
        )

        parent.columnconfigure(1, weight=1)

    def _log(self, message: str) -> None:
        """Ajoute un message au journal graphique."""
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def _clear_logs(self) -> None:
        """Efface le contenu du panneau de journaux."""
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.delete("1.0", tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def _poll_logs(self) -> None:
        """Récupère les messages du contrôleur sans bloquer Tkinter."""
        try:
            while True:
                message = self.event_queue.get_nowait()
                self._log(message)
        except queue.Empty:
            pass

        if self.root.winfo_exists():
            self.root.after(
                LOG_POLL_INTERVAL,
                self._poll_logs,
            )

    def _set_status(self, message: str) -> None:
        """Actualise le texte de la barre d'état."""
        self.status_var.set(message)

    def _show_error(
        self,
        title: str,
        error: Exception,
    ) -> None:
        """Affiche une erreur et la consigne dans les journaux."""
        message = str(error)

        self._log(f"ERREUR — {title} : {message}")
        self._set_status(f"Erreur : {title}")

        messagebox.showerror(
            title,
            message,
        )

    def _copy_text(self, value: str) -> None:
        """Copie une chaîne dans le presse-papiers."""
        self.root.clipboard_clear()
        self.root.clipboard_append(value)
        self.root.update()
        self._log(f"Copié dans le presse-papiers : {value}")

    def _show_about(self) -> None:
        """Affiche les informations de l'application."""
        messagebox.showinfo(
            "À propos",
            (
                "TCP Reset Injection Lab\n\n"
                "Interface pédagogique Tkinter.\n"
                "Pilotage local et laboratoire Linux à trois machines."
            ),
        )

    def _on_close(self) -> None:
        """Demande confirmation et arrête les processus locaux."""
        confirmed = messagebox.askyesno(
            "Quitter",
            (
                "Voulez-vous quitter l'application ?\n\n"
                "Les processus locaux seront arrêtés. "
                "Les processus distants ne seront pas arrêtés "
                "automatiquement."
            ),
        )

        if not confirmed:
            return

        try:
            self.controller.stop_all_local()
        except (OSError, RuntimeError, ValueError) as error:
            self._log(f"Erreur pendant l'arrêt local : {error}")

        self.root.destroy()


# ---------------------------------------------------------------------------
# Point d'entrée
# ---------------------------------------------------------------------------

def main() -> None:
    """Démarre l'application Tkinter."""
    root = tk.Tk()
    LabGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
