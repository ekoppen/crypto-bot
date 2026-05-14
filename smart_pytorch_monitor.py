# Slimme PyTorch menubalk monitor voor macOS

import json
from datetime import datetime

import psutil
import rumps

CHECK_INTERVAL = 2

# Config laden
with open("monitor_config.json") as f:
    CONFIG = json.load(f)

KEYWORDS = CONFIG["keywords"]
MONITOR_PORTS = CONFIG["ports"]
CPU_THRESHOLD = CONFIG["cpu_training_threshold"]
IGNORED_IPS = CONFIG["ignored_ips"]

LOCAL_IP_PREFIXES = [
    "127.",
    "::1",
    "192.168.",
    "10.",
]


class SmartPyTorchMonitor(rumps.App):

    def __init__(self):
        super().__init__("⚪", quit_button="Quit")

        self.last_remote = set()
        self.last_active = False

        self.timer = rumps.Timer(self.update_monitor, CHECK_INTERVAL)
        self.timer.start()

    def is_relevant(self, proc):

        try:
            cmd = " ".join(proc.cmdline()).lower()

            # Keyword match
            keyword_match = any(
                k.lower() in cmd
                for k in KEYWORDS
            )

            # Port match
            port_match = False

            try:
                for conn in proc.net_connections(kind="inet"):

                    if conn.laddr:

                        if conn.laddr.port in MONITOR_PORTS:
                            port_match = True
                            break

            except Exception:
                pass

            return keyword_match or port_match

        except Exception:
            return False

    def get_processes(self):

        results = []

        for proc in psutil.process_iter():

            try:
                if self.is_relevant(proc):
                    results.append(proc)

            except Exception:
                pass

        return results

    def get_remote_connections(self, proc):

        remotes = []

        try:
            for conn in proc.net_connections(kind="inet"):

                if conn.raddr:

                    ip = conn.raddr.ip

                    ignored = (
                        ip in IGNORED_IPS
                        or any(
                            ip.startswith(prefix)
                            for prefix in LOCAL_IP_PREFIXES
                        )
                    )

                    if not ignored:
                        remotes.append(ip)

        except Exception:
            pass

        return remotes

    def notify(self, title, msg):

        rumps.notification(
            title=title,
            subtitle="PyTorch Monitor",
            message=msg
        )

    def update_monitor(self, _):

        processes = self.get_processes()

        # Geen processen
        if not processes:

            self.title = "⚪"

            self.menu.clear()
            self.menu.add("Geen actieve PyTorch processen")

            if self.last_active:
                self.notify(
                    "PyTorch idle",
                    "Alle processen gestopt"
                )

            self.last_active = False
            self.last_remote = set()

            return

        self.last_active = True

        total_cpu = 0
        total_mem = 0
        remote_ips = set()

        self.menu.clear()

        for proc in processes:

            try:

                cpu = proc.cpu_percent(interval=None)
                mem = proc.memory_info().rss / (1024 ** 3)

                total_cpu += cpu
                total_mem += mem

                remotes = self.get_remote_connections(proc)

                remote_ips.update(remotes)

                cmd = " ".join(proc.cmdline())[:80]

                self.menu.add(
                    rumps.MenuItem(
                        f"PID {proc.pid} | CPU {cpu:.1f}% | RAM {mem:.2f} GB"
                    )
                )

                self.menu.add(
                    rumps.MenuItem(f"↳ {cmd}")
                )

                for ip in remotes:

                    self.menu.add(
                        rumps.MenuItem(f"🌐 {ip}")
                    )

                self.menu.add(rumps.separator)

            except Exception:
                pass

        # Status logica

        if total_cpu > CPU_THRESHOLD:

            self.title = "🔴"

        elif remote_ips:

            self.title = "🌐"

        else:

            self.title = "🟠"

        # Nieuwe remote verbindingen detecteren

        new_ips = remote_ips - self.last_remote

        if new_ips:

            self.notify(
                "Remote client verbonden",
                ", ".join(new_ips)
            )

        self.last_remote = remote_ips

        # Stats

        self.menu.add(
            rumps.MenuItem(
                f"Totaal CPU: {total_cpu:.1f}%"
            )
        )

        self.menu.add(
            rumps.MenuItem(
                f"Totaal RAM: {total_mem:.2f} GB"
            )
        )

        self.menu.add(
            rumps.MenuItem(
                f"Remote clients: {len(remote_ips)}"
            )
        )


if __name__ == "__main__":
    SmartPyTorchMonitor().run()