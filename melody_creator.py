#!/usr/bin/env python3
"""Melody creator: a local web page for making melodies that stay in a key.

Serves melody_creator.html, on this computer only unless told otherwise, keeps
each melody with its settings in a project folder of its own, and turns the
sound made in the browser into MP3 with ffmpeg. Needs nothing but Python's standard library and ffmpeg,
and openssl to make a certificate for https.
"""

import argparse
import errno
import ipaddress
import json
import os
import re
import shutil
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import unicodedata
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "0.6.45"
HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "melody_creator.html")

# The largest melody and the largest WAV taken from the page, in bytes
MAX_MELODY = 512 * 1024
MAX_WAV = 200 * 1024 * 1024

# Endings that home networks give the names of their computers. None can be bought on the internet
HOME_ENDINGS = ("", ".local", ".lan", ".home", ".home.arpa", ".internal")

# The files of a project in its folder, the melody and its undo steps, and the one for what belongs to no project
PROJECT_FILE = "project.json"
HISTORY_FILE = "history.json"
SETTINGS_FILE = "settings.json"

PROJECT_NAME = re.compile(r"[0-9a-f]{12}(-.*)?")
MELODY_PATH = re.compile(r"/api/melodies/([0-9a-f]{12})")
HISTORY_PATH = re.compile(r"/api/melodies/([0-9a-f]{12})/history")
EXPORTS_PATH = re.compile(r"/api/melodies/([0-9a-f]{12})/exports")

# The names an exported file may have: never a path, nor a hidden file
EXPORT_NAME = re.compile(r"([^./\\\0-\x1f:][^/\\\0-\x1f:]*)\.(mp3|mid)")


class Problem(Exception):
    """Something to tell the page, with the HTTP status to tell it with."""

    def __init__(self, status, text):
        super().__init__(text)
        self.status = status


def folder_title(title):
    """A melody's title as it is written in the name of its folder."""

    # Letters of every language are kept, with their marks, as Thai has vowels that are marks
    kept = "".join(c if unicodedata.category(c)[0] in "LMN" else "-" for c in str(title))

    return re.sub("-+", "-", kept).strip("-")[:60].strip("-")


def read_json(path):
    """The object in a JSON file, or None when there is none that can be read."""

    try:
        with open(path, encoding="utf-8") as f:
            content = json.load(f)
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as e:
        print("cannot read %s: %s" % (path, e), file=sys.stderr)
        return None

    return content if isinstance(content, dict) else None


def write_json(path, content):
    """Write a file whole or not at all, so a crash never harms the old one."""

    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(content, f, ensure_ascii=False, indent=1)

    os.replace(path + ".tmp", path)


class Library:
    """The folder of projects: <id>-<title>/project.json for each melody."""

    def __init__(self, folder):
        self.folder = os.path.abspath(folder)
        self.lock = threading.Lock()

        # The folder used for each id, so that a copy made by hand is never mistaken for it
        self.names = {}
        os.makedirs(self.folder, exist_ok=True)

    def find(self, melody_id):
        """The name of the melody's folder, or None. What follows the id may be anything."""

        known = self.names.get(melody_id)

        if known and os.path.exists(os.path.join(self.folder, known, PROJECT_FILE)):
            return known

        names = [n for n in sorted(os.listdir(self.folder))
                 if PROJECT_NAME.fullmatch(n) and n[:12] == melody_id and os.path.isdir(os.path.join(self.folder, n))]

        # A folder left behind with other files in it only counts when there is no better one
        names.sort(key=lambda n: not os.path.exists(os.path.join(self.folder, n, PROJECT_FILE)))
        self.names[melody_id] = names[0] if names else None

        return self.names[melody_id]

    def all(self):
        """Every readable melody. A broken file is reported and left alone."""

        melodies = []

        with self.lock:

            for name in sorted(os.listdir(self.folder)):

                if not PROJECT_NAME.fullmatch(name):
                    continue

                melody = read_json(os.path.join(self.folder, name, PROJECT_FILE))

                if melody is None:
                    continue

                if self.find(name[:12]) != name:
                    print("left out %s: another folder has the same id" % name, file=sys.stderr)
                    continue

                melody["id"] = name[:12]
                melodies.append(melody)

        return melodies

    def save(self, melody_id, melody):
        """Write a melody into its folder, named for its title, and return the folder.

        The undo steps that came with it go into a file of their own. Without them that file is left alone.
        """

        history = melody.pop("history", None)

        with self.lock:
            name = self.find(melody_id)
            title = folder_title(melody.get("title", ""))
            wanted = melody_id + ("-" + title if title else "")

            if name is None:
                os.makedirs(os.path.join(self.folder, wanted))
                name = wanted
            elif name != wanted and not os.path.exists(os.path.join(self.folder, wanted)):

                # The old name does as well, when the folder cannot be renamed now
                try:
                    os.rename(os.path.join(self.folder, name), os.path.join(self.folder, wanted))
                    name = wanted
                except OSError as e:
                    print("cannot rename %s: %s" % (name, e), file=sys.stderr)

            self.names[melody_id] = name
            folder = os.path.join(self.folder, name)
            write_json(os.path.join(folder, PROJECT_FILE), melody)

            if isinstance(history, dict):
                write_json(os.path.join(folder, HISTORY_FILE), history)

            return folder

    def history(self, melody_id):
        """The undo steps saved with a melody, or nothing."""

        with self.lock:
            name = self.find(melody_id)

            return name and read_json(os.path.join(self.folder, name, HISTORY_FILE)) or {}

    def save_export(self, melody_id, name, content):
        """Write an exported file into the melody's folder and return its path. No earlier one is replaced."""

        match = EXPORT_NAME.fullmatch(name)

        if not match:
            raise Problem(400, "not a name for an exported file")

        with self.lock:
            project = self.find(melody_id)

            if project is None:
                raise Problem(404, "the melody has no folder")

            stem, ending = match.groups()
            number = 1

            while True:
                path = os.path.join(self.folder, project, name)

                try:
                    with open(path, "rb") as f:

                        # The same export once more needs no second file
                        if f.read() == content:
                            return path
                except FileNotFoundError:
                    break

                number += 1
                name = "%s-%d.%s" % (stem, number, ending)

            with open(path + ".tmp", "wb") as f:
                f.write(content)

            os.replace(path + ".tmp", path)

            return path

    def delete(self, melody_id):
        """Remove a melody. Exports and other files in its folder stay, and then the folder is returned."""

        with self.lock:
            name = self.find(melody_id)

            if name is None:
                return None

            folder = os.path.join(self.folder, name)

            for own in (PROJECT_FILE, HISTORY_FILE):

                try:
                    os.remove(os.path.join(folder, own))
                except FileNotFoundError:
                    pass

            if os.listdir(folder):
                return folder

            os.rmdir(folder)

            return None

    def settings(self):
        """What belongs to no single melody: the one that was open last."""

        return read_json(os.path.join(self.folder, SETTINGS_FILE)) or {}

    def save_settings(self, settings):
        """Write those settings."""

        with self.lock:
            write_json(os.path.join(self.folder, SETTINGS_FILE), settings)

    def move_in(self, old):
        """Give melodies saved by version 0.3.0 or older, <id>.json in one folder, folders of their own."""

        if not os.path.isdir(old):
            return

        moved = 0

        for name in sorted(os.listdir(old)):

            if not re.fullmatch(r"[0-9a-f]{12}\.json", name):
                continue

            melody = read_json(os.path.join(old, name))

            # One that is here already is newer. A broken one stays where it is
            if melody is None or self.find(name[:12]):
                continue

            self.save(name[:12], melody)
            os.remove(os.path.join(old, name))
            moved += 1

        if moved:
            print("melodies moved from %s into project folders: %d" % (old, moved), file=sys.stderr)


def make_mp3(wav, title):
    """Turn WAV bytes into MP3 bytes with ffmpeg."""

    with tempfile.TemporaryDirectory(prefix="melody-") as folder:
        source = os.path.join(folder, "melody.wav")
        target = os.path.join(folder, "melody.mp3")

        with open(source, "wb") as f:
            f.write(wav)

        # A real file as the target lets ffmpeg write the right length into it
        done = subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-f", "wav", "-i", source,
             "-codec:a", "libmp3lame", "-b:a", "192k", "-metadata", "title=" + title, target],
            stderr=subprocess.PIPE, timeout=120)

        if done.returncode:
            print(done.stderr.decode("utf-8", "replace"), file=sys.stderr)
            raise Problem(500, "ffmpeg could not make the MP3, see the terminal")

        with open(target, "rb") as f:
            return f.read()


def is_loopback(address):
    """Whether an IP address is reached from this computer only."""

    return ipaddress.ip_address(address).is_loopback


def host_allowed(header, listening):
    """Whether a Host header names this computer, given the IP address listened on.

    A web site can point a name of its own at this computer, and the browser would then let
    it read the answers. It can't do that with a plain IP address or with this computer's name.
    """

    name = re.sub(r":\d+$", "", header or "").lower()

    if name in ("127.0.0.1", "localhost"):
        return True

    if is_loopback(listening):
        return name == listening

    try:
        ipaddress.IPv4Address(name)
        return True
    except ValueError:
        own = socket.gethostname().lower()
        return name in [part + ending for part in (own, own.split(".")[0]) if part for ending in HOME_ENDINGS]


def network_address():
    """This computer's IP address on the local network, or None when it has none."""

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:

        # Nothing is sent. It only finds the network card that would be used
        try:
            s.connect(("192.0.2.1", 9))
            address = s.getsockname()[0]
        except OSError:
            return None

    return None if is_loopback(address) else address


class Handler(BaseHTTPRequestHandler):
    """Answers the page's requests."""

    library = None

    # The port that answers https, when there is one
    secure_port = None
    server_version = "MelodyCreator/" + VERSION

    def log_message(self, *args):
        """Keep the terminal quiet."""

    def answer(self, status, body=b"", kind="application/json"):
        """Send one whole answer."""

        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def body(self, limit):
        """The request's body, refused when it is missing or too large."""

        try:
            size = int(self.headers.get("Content-Length", ""))
        except ValueError:
            raise Problem(411, "the length is missing")

        if not 0 < size <= limit:
            raise Problem(413, "empty or too large")

        return self.rfile.read(size)

    def check_sender(self):
        """Refuse other web sites that try to reach this program through the browser."""

        if not host_allowed(self.headers.get("Host"), self.server.server_address[0]):
            raise Problem(403, "wrong address")

        # Another site cannot set this header without being allowed to first
        if self.command != "GET" and self.headers.get("X-Melody-Creator") != "1":
            raise Problem(403, "not from the page")

    def handle_request(self):
        """Find what the request is for and answer it."""

        try:
            self.check_sender()
            self.route()
        except Problem as e:

            # What was not read of the body would be taken for a new request
            self.close_connection = True
            self.answer(e.status, json.dumps({"error": str(e)}).encode())
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True
        except (OSError, subprocess.SubprocessError) as e:
            print("problem: %s" % e, file=sys.stderr)
            self.close_connection = True
            self.answer(500, json.dumps({"error": str(e)}).encode())

    do_GET = do_PUT = do_POST = do_DELETE = handle_request

    def json_body(self):
        """The object the page sent."""

        try:
            content = json.loads(self.body(MAX_MELODY))
        except ValueError:
            raise Problem(400, "not JSON")

        if not isinstance(content, dict):
            raise Problem(400, "not an object")

        return content

    def route(self):
        """The addresses there are."""

        url = urllib.parse.urlsplit(self.path)
        what = (self.command, url.path)
        melody = MELODY_PATH.fullmatch(url.path)
        history = HISTORY_PATH.fullmatch(url.path)
        exports = EXPORTS_PATH.fullmatch(url.path)

        if what == ("GET", "/"):

            with open(PAGE, "rb") as f:
                self.answer(200, f.read(), "text/html; charset=utf-8")

        elif what == ("GET", "/api/melodies"):
            self.answer(200, json.dumps(self.library.all()).encode())

        elif what == ("GET", "/api/settings"):
            self.answer(200, json.dumps(self.library.settings()).encode())

        elif what == ("GET", "/api/https"):
            self.answer(200, json.dumps({"port": self.secure_port}).encode())

        elif what == ("PUT", "/api/settings"):
            self.library.save_settings(self.json_body())
            self.answer(200, b"{}")

        elif what == ("POST", "/api/mp3"):
            title = urllib.parse.parse_qs(url.query).get("title", ["Melody"])[0]
            title = title.replace("\0", "")[:200]
            self.answer(200, make_mp3(self.body(MAX_WAV), title), "audio/mpeg")

        elif self.command == "GET" and history:
            self.answer(200, json.dumps(self.library.history(history[1])).encode())

        elif self.command == "PUT" and melody:
            folder = self.library.save(melody[1], self.json_body())
            self.answer(200, json.dumps({"folder": folder}).encode())

        elif self.command == "DELETE" and melody:
            kept = self.library.delete(melody[1])
            self.answer(200, json.dumps({"kept": kept}).encode())

        elif self.command == "POST" and exports:
            name = urllib.parse.parse_qs(url.query).get("name", [""])[0]
            path = self.library.save_export(exports[1], name, self.body(MAX_WAV))
            self.answer(200, json.dumps({"path": path}).encode())

        else:
            raise Problem(404, "nothing here")


class Server(ThreadingHTTPServer):
    """Threads that do not hold the program up when it is stopped."""

    daemon_threads = True

    def handle_error(self, request, client_address):
        """Leave out browsers that hang up, as they do until the certificate is accepted."""

        if not isinstance(sys.exc_info()[1], (ssl.SSLError, ConnectionError)):
            super().handle_error(request, client_address)


def make_certificate(folder, address):
    """The path of a certificate for an address of this computer, with its key. Made when there is none that lasts."""

    path = os.path.join(folder, address + ".pem")

    # One that ends within a day is made anew
    if os.path.exists(path) and not subprocess.run(
            ["openssl", "x509", "-in", path, "-noout", "-checkend", "86400"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        return path

    os.makedirs(folder, mode=0o700, exist_ok=True)

    # The settings are in a file, as older versions of openssl have no option for the names
    with tempfile.TemporaryDirectory(prefix="melody-") as work:
        settings, key, certificate = (os.path.join(work, name) for name in ("settings", "key", "certificate"))

        with open(settings, "w", encoding="ascii") as f:
            f.write("[req]\ndistinguished_name = who\nx509_extensions = more\nprompt = no\n"
                    "[who]\nCN = Melody creator\n"
                    "[more]\nbasicConstraints = critical, CA:FALSE\nextendedKeyUsage = serverAuth\n"
                    "subjectAltName = IP:%s, IP:127.0.0.1, DNS:localhost\n" % address)

        # An iPhone takes none that lasts longer than 825 days
        done = subprocess.run(
            ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-sha256", "-days", "800",
             "-config", settings, "-keyout", key, "-out", certificate],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

        if done.returncode:
            sys.exit("openssl could not make a certificate:\n" + done.stderr.decode("utf-8", "replace"))

        # Nobody else on this computer may read the key
        with open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="ascii") as f:

            for part in (key, certificate):

                with open(part, encoding="ascii") as g:
                    f.write(g.read())

    return path


def with_https(server, certificate):
    """Make a server answer https only."""

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certificate)

    # The greeting is left to the thread of each request, so that a slow one does not hold up the others
    server.socket = context.wrap_socket(server.socket, server_side=True, do_handshake_on_connect=False)


def open_server(host, first_port):
    """A server on the first free port from the wanted one."""

    for port in list(range(first_port, min(first_port + 20, 65536))) + [0]:

        try:
            return Server((host, port), Handler)
        except OSError as e:

            # Another port does not help when the address is wrong
            if isinstance(e, socket.gaierror) or e.errno == errno.EADDRNOTAVAIL:
                sys.exit("Cannot listen on %s: it is not an address of this computer" % host)

    sys.exit("No free port from %d on" % first_port)


def main():
    """Command line entry point."""

    p = argparse.ArgumentParser(description="Make melodies that stay in a key, in the browser")
    p.add_argument("--version", action="version", version="%(prog)s " + VERSION)
    p.add_argument("--projects", default=os.path.join(HERE, "projects"), metavar="DIR",
                   help="the folder the project folders are saved in (default: projects, next to this program)")
    p.add_argument("--melodies", default=os.path.join(HERE, "melodies"), metavar="DIR",
                   help="a folder of melodies from version 0.3.0 or older, to move into project folders "
                        "(default: melodies, next to this program)")
    p.add_argument("--host", default="127.0.0.1", metavar="ADDRESS",
                   help="address to listen on (default 127.0.0.1, this computer only). 0.0.0.0 lets phones and "
                        "other computers on the network in, without a password")
    p.add_argument("--port", type=int, default=8775,
                   help="port to serve on (default 8775, the next free one if taken)")
    p.add_argument("--https", action="store_true",
                   help="answer https too, on a port of its own, as phones give the microphone only to https. "
                        "Done by itself with --host when openssl is there to make the certificate. "
                        "The browser warns about it once")
    p.add_argument("--no-browser", action="store_true", help="only print the address, open no browser")
    args = p.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is needed. On Alpine: doas apk add ffmpeg")

    if args.https and not shutil.which("openssl"):
        sys.exit("openssl is needed for --https. On Alpine: doas apk add openssl")

    if not os.path.exists(PAGE):
        sys.exit("melody_creator.html must be next to melody_creator.py")

    Handler.library = Library(args.projects)
    Handler.library.move_in(os.path.abspath(args.melodies))
    server = open_server(args.host, args.port)
    host, port = server.server_address
    everywhere = host == "0.0.0.0"
    url = "http://%s:%d/" % ("127.0.0.1" if everywhere else host, port)
    print("Melody creator is at %s\nprojects in %s\nCtrl+C here stops it" % (url, Handler.library.folder),
          file=sys.stderr)

    reached = network_address() if everywhere else host

    # What is open to phones is so with https as well, for their microphone
    if args.https or not is_loopback(host) and shutil.which("openssl"):
        address = reached or "127.0.0.1"
        secure = open_server(args.host, port + 1)
        with_https(secure, make_certificate(os.path.join(HERE, "certificate"), address))
        Handler.secure_port = secure.server_address[1]
        threading.Thread(target=secure.serve_forever, daemon=True).start()
        print("To hum into the microphone of a phone or another computer, open https://%s:%d/ there\n"
              "Its browser warns the first time, as the certificate is made by this computer" %
              (address, secure.server_address[1]), file=sys.stderr)
    elif not is_loopback(host):
        print("To hum into the microphone of a phone, openssl is needed. On Alpine: doas apk add openssl", file=sys.stderr)

    if not is_loopback(host):
        print("On a phone in the same network, open http://%s:%d/\n"
              "There is no password: anyone on the network can open, change and delete the melodies"
              % (reached or "<the address of this computer>", port), file=sys.stderr)

    if not args.no_browser:
        threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()

    server.serve_forever()


if __name__ == "__main__":

    # Ctrl+C and kill end with a short note instead of a traceback
    signal.signal(signal.SIGTERM, signal.default_int_handler)

    try:
        main()
    except KeyboardInterrupt:
        print("\nstopped", file=sys.stderr)
        sys.exit(130)
