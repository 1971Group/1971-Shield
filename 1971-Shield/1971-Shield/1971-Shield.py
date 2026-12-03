import os
import sys
import time
import random
import webbrowser
from collections import deque, Counter
from datetime import datetime

try:
    import psutil
except ImportError:
    print("Missing dependency: psutil")
    print("Install with: py -m pip install psutil")
    input("Press Enter to close...")
    raise

CREDITS = "ķola"
GITHUB_URL = "https://github.com/1971Group"

LOG_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "1971.log"
)

KILL_ALL_SHELLS = True

SUSPICIOUS_KEYWORDS = [
    "irm", "iex", "downloadstring", "webclient",
    "invoke-expression", "frombase64", "-enc", "-e",
    "net.webclient", "system.net.webclient",
    "start-bitstransfer", "certutil", "bitsadmin",
    "wget", "curl", "wmic", "regsvr32",
    "mshta", "rundll32", "catbox",
]

LOGO = [
    r" ,--. ,---. ,-----. ,--.     ,---.  ,--.     ,--.       ,--.   ,--. ",
    r"/   || o   \'--,  //   |    '   .-' |  ,---. `--' ,---. |  | ,-|  | ",
    r"`|  |`..'  | .'  / `|  |    `.  `-. |  .-.  |,--.| .-. :|  |' .-. | ",
    r" |  | .'  / /   /   |  |    .-'    ||  | |  ||  |\   --.|  |\ `-' | ",
    r" `--' `--'  `--'    `--'    `-----' `--' `--'`--' `----'`--' `---' ",
]

GRAD = [240, 245, 250, 255, 250, 245, 240]
TAGLINE = "BLOCKS ALL HIJACKING & TAMPERING"
NOISE = "#$%&@/\\|01<>?!"
W = 64

BLACK = 232
DARK_GRAY = 238
GRAY = 244
LIGHT_GRAY = 250
WHITE = 255

RED = 196
ORANGE = 208
YELLOW = 226
GREEN = 82
CYAN = 51

RST = "\033[0m"
BOLD = "\033[1m"
HIDE = "\033[?25l"
SHOW = "\033[?25h"
HOME = "\033[H"
CLR = "\033[2J"
EOL = "\033[K"
EOS = "\033[J"


def fg(n):
    return f"\033[38;5;{n}m"


def now():
    return datetime.now().strftime("%H:%M:%S")


def logo_rows(reveal=None, corrupt=0.0, flash=False, shake=0):
    pad = " " * shake
    rows = []

    for i, line in enumerate(LOGO):
        col = 255 if flash else GRAD[i % len(GRAD)]
        s = ""

        for c, ch in enumerate(line):
            if ch == " ":
                s += " "
            elif reveal is not None:
                if c < reveal:
                    s += fg(col) + BOLD + ch
                elif c < reveal + 6:
                    s += fg(random.choice([240, 240, 255, 255]))
                    s += random.choice(NOISE)
                else:
                    s += " "
            elif corrupt and random.random() < corrupt:
                s += fg(random.choice([15, 255, 244]))
                s += random.choice(NOISE)
            else:
                s += fg(col) + BOLD + ch

        rows.append(pad + s + RST)

    return rows


def paint(lines):
    sys.stdout.write(
        HOME + "".join(line + EOL + "\n" for line in lines) + EOS
    )
    sys.stdout.flush()


def intro():
    os.system("cls" if os.name == "nt" else "clear")
    sys.stdout.write(HIDE)

    for _ in range(8):
        paint(
            [""]
            + [
                fg(random.choice([232, 240, 244]))
                + "".join(random.choice(NOISE + "   ") for _ in range(42))
                + RST
                for _ in range(5)
            ]
        )
        time.sleep(0.05)

    for step in range(0, 46, 2):
        paint([""] + logo_rows(reveal=step))
        time.sleep(0.02)

    for _ in range(7):
        paint(
            [""]
            + logo_rows(
                corrupt=0.3,
                flash=random.random() < 0.4,
                shake=random.randint(0, 3)
            )
        )
        time.sleep(0.05)

    paint([""] + logo_rows())

    for i in range(0, 41, 2):
        bar = fg(255) + "#" * i + fg(238) + "." * (40 - i) + RST

        sys.stdout.write(
            f"\r {fg(244)}ARMING {RST}[{bar}] "
            f"{fg(255)}{i * 100 // 40:>3}%{RST}"
        )
        sys.stdout.flush()
        time.sleep(0.03)

    print(f"\n\n {BOLD}{fg(255)}ARMED.{RST}")
    time.sleep(0.8)


class _1971:
    def __init__(self):
        self.blocked = 0
        self.killed = 0
        self.scans = 0
        self.start = time.time()

        self.last_event = 0.0
        self.last_intercept = 0.0

        self.events = deque(maxlen=6)
        self.hits = Counter()
        self.handled = {}

        self.pos = 0
        self.direction = 1
        self.rain = [[" "] * (W - 2) for _ in range(2)]

        self.own_ancestors = self.get_own_ancestors()

    @staticmethod
    def get_own_ancestors():
        ancestors = set()

        try:
            proc = psutil.Process(os.getpid())

            while proc:
                ancestors.add(proc.pid)
                proc = proc.parent()

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

        return ancestors

    def seen(self, pid):
        t = time.time()

        if t - self.handled.get(pid, 0) < 3:
            return True

        self.handled[pid] = t

        if len(self.handled) > 500:
            self.handled = {
                p: ts for p, ts in self.handled.items()
                if t - ts < 10
            }

        return False

    def log(self, sev, tag, name, pid, detail):
        self.events.append(
            (now(), sev, tag, name, pid, detail)
        )

        self.last_event = time.time()

        try:
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(
                    f"{datetime.now().isoformat(timespec='seconds')} "
                    f"{sev:<4} {tag:<5} {name} "
                    f"pid={pid} {detail}\n"
                )
        except OSError:
            pass

    @staticmethod
    def parent_name(proc):
        try:
            parent = proc.parent()
            return parent.name() if parent else "?"
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return "?"

    def scan(self):
        for proc in psutil.process_iter(
            ["pid", "name", "cmdline"]
        ):
            try:
                name = (proc.info["name"] or "").lower()
                pid = proc.info["pid"]
                cmdline = proc.info["cmdline"] or []
                cmd = " ".join(cmdline)
                lower_cmd = cmd.lower()

                is_powershell = name in (
                    "powershell.exe",
                    "pwsh.exe",
                    "powershell",
                    "pwsh",
                )

                if not is_powershell:
                    continue

                if pid in self.own_ancestors:
                    continue

                if self.seen(pid):
                    continue

                parent = self.parent_name(proc)

                hit = next(
                    (
                        keyword
                        for keyword in SUSPICIOUS_KEYWORDS
                        if keyword in lower_cmd
                    ),
                    None,
                )

                if KILL_ALL_SHELLS or hit:
                    try:
                        proc.terminate()

                        try:
                            proc.wait(timeout=1)
                        except psutil.TimeoutExpired:
                            self.log(
                                "HIGH",
                                "ALERT",
                                name,
                                pid,
                                "Termination not confirmed"
                            )
                            continue

                        self.last_intercept = time.time()
                        self.blocked += 1
                        self.killed += 1

                        self.log(
                            "CRIT",
                            "BLOCK",
                            name,
                            pid,
                            f"[{hit or 'POWERSHELL'}] "
                            f"<-{parent} TERMINATED"
                        )

                        self.hits[
                            (hit or "POWERSHELL").upper()
                        ] += 1

                    except psutil.AccessDenied:
                        self.log(
                            "HIGH",
                            "ALERT",
                            name,
                            pid,
                            "Access denied"
                        )

                    except psutil.NoSuchProcess:
                        self.last_intercept = time.time()

            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess,
            ):
                continue

    def uptime(self):
        seconds = int(time.time() - self.start)

        return (
            f"{seconds // 3600:02d}:"
            f"{(seconds % 3600) // 60:02d}:"
            f"{seconds % 60:02d}"
        )

    def rain_lines(self, hot):
        out = []

        for row in self.rain:
            row.insert(
                0,
                random.choice("|:.'!")
                if random.random() < (0.5 if hot else 0.07)
                else " "
            )
            row.pop()

            out.append(
                " " + "".join(
                    (
                        fg(255 if hot else random.choice([232, 240, 248]))
                        + ch + RST
                    )
                    if ch != " "
                    else " "
                    for ch in row
                )
            )

        return out

    def scanner(self, hot):
        self.pos += self.direction * (3 if hot else 1)

        if self.pos >= W - 4:
            self.pos, self.direction = W - 4, -1
        elif self.pos <= 0:
            self.pos, self.direction = 0, 1

        s = ""

        for i in range(W - 2):
            distance = abs(i - self.pos)

            if distance == 0:
                s += fg(255) + BOLD + "#"
            elif distance <= 4:
                s += fg([255, 250, 244, 240][distance - 1]) + "="
            else:
                s += fg(236) + "-"

        return " " + s + RST

    def render(self, frame):
        t = time.time()

        hot = (t - self.last_intercept) < 3.0
        shake = random.randint(0, 2) if hot else 0
        corrupt = 0.2 if hot else (
            0.12 if random.random() < 0.03 else 0.0
        )

        sep = " " + fg(236) + "=" * (W - 2) + RST

        out = [""] + logo_rows(
            corrupt=corrupt,
            flash=hot and frame % 2 == 0,
            shake=shake
        )

        out.append(
            f" {fg(244)}{TAGLINE}  "
            f"{fg(255)}//{fg(244)} by {RST}"
            f"{BOLD}{fg(255)}{CREDITS}{RST}"
        )

        out.append(sep)
        out += self.rain_lines(hot)
        out.append(self.scanner(hot))

        if hot:
            state = f"{BOLD}{fg(196)}[ INTERCEPTED ]{RST}"
        elif frame % 16 < 12:
            state = f"{BOLD}{fg(82)}[ SCANNING ]{RST}"
        else:
            state = f"{BOLD}{fg(240)}[ SCANNING ]{RST}"

        out.append(
            f" {state}"
            f"  {fg(244)}up {fg(255)}{self.uptime()}{RST}"
            f"  {fg(244)}blocked {BOLD}{fg(196)}{self.blocked}{RST}"
            f"  {fg(244)}killed {BOLD}{fg(208)}{self.killed}{RST}"
            f"  {fg(244)}scans {BOLD}{fg(51)}{self.scans}{RST}"
        )

        out.append(sep)

        shown = list(self.events)

        for i in range(6):
            idx = i - (6 - len(shown))

            if idx < 0:
                out.append(f" {fg(236)}-{RST}")
                continue

            ts, sev, tag, name, pid, detail = shown[idx]
            age = len(shown) - 1 - idx

            severity_colors = {
                "CRIT": BOLD + fg(196),
                "HIGH": BOLD + fg(208),
                "LOW": fg(244),
            }

            sc = severity_colors.get(sev, fg(255))
            txt = fg(255) if age <= 1 else (
                fg(250) if age <= 3 else fg(242)
            )

            detail = detail[:30] + "..." if len(detail) > 33 else detail

            out.append(
                f" {fg(240)}{ts}{RST} "
                f"{sc}{sev:<4}{RST} "
                f"{fg(255)}{tag:<5}{RST} "
                f"{txt}{name:<12}{RST}"
                f"{fg(240)}{pid:<7}{RST}"
                f"{fg(244)}{detail}{RST}"
            )

        out.append(sep)

        top = (
            "  ".join(
                f"{fg(255)}{k}{fg(244)}x{v}{RST}"
                for k, v in self.hits.most_common(5)
            )
            if self.hits
            else fg(238) + "silence..." + RST
        )

        out.append(f" {fg(244)}top: {RST}{top}")

        out.append(
            f" {fg(244)}ctrl+c to stop"
            f" | kill-all: {fg(82 if KILL_ALL_SHELLS else 196)}"
            f"{'ON' if KILL_ALL_SHELLS else 'OFF'}{RST}"
        )

        paint(out)

    def run(self):
        intro()
        sys.stdout.write(CLR + HIDE)

        frame = 0

        try:
            while True:
                self.scan()
                self.scans += 1
                self.render(frame)

                frame += 1
                time.sleep(0.5)

        except KeyboardInterrupt:
            self.shutdown()

    def shutdown(self):
        sys.stdout.write(SHOW + CLR + HOME)
        print()

        for row in logo_rows():
            print(row)

        print(
            f"\n {BOLD}{fg(255)}STOPPED{RST}"
            f"  {fg(244)}blocked {fg(255)}{self.blocked}"
            f"  {fg(244)}killed {fg(255)}{self.killed}"
            f"  {fg(244)}up {fg(255)}{self.uptime()}{RST}"
        )

        print(
            f" {fg(244)}by {RST}"
            f"{BOLD}{fg(255)}{CREDITS}{RST}\n"
        )


if __name__ == "__main__":
    if os.name == "nt":
        os.system("")

    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    try:
        webbrowser.open(GITHUB_URL)
    except Exception:
        pass

    try:
        _1971().run()

    except Exception as e:
        sys.stdout.write(SHOW)
        print(f"\n{fg(255)}ERROR: {e}{RST}")
        input("\nPress Enter to close...")