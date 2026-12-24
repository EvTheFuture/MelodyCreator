#!/usr/bin/env python3
"""Melody creator: a local web page for making melodies that stay in a key.

Serves melody_creator.html on this computer only, keeps the melodies as JSON
files in a folder, and turns the sound made in the browser into MP3 with
ffmpeg. Needs nothing but Python's standard library and ffmpeg.
"""

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "0.2.0"
HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "melody_creator.html")

# The largest melody and the largest WAV taken from the page, in bytes
MAX_MELODY = 512 * 1024
MAX_WAV = 200 * 1024 * 1024

MELODY_PATH = re.compile(r"/api/melodies/([0-9a-f]{12})")


class Problem(Exception):
    """Something to tell the page, with the HTTP status to tell it with."""

    def __init__(self, status, text):
        super().__init__(text)
        self.status = status


class Library:
    """The folder of saved melodies, one JSON file for each."""

    def __init__(self, folder):
        self.folder = os.path.abspath(folder)
        self.lock = threading.Lock()
        os.makedirs(self.folder, exist_ok=True)

    def path(self, melody_id):
        """The file of a melody. The id has been checked by MELODY_PATH."""

        return os.path.join(self.folder, melody_id + ".json")

    def all(self):
        """Every readable melody. A broken file is reported and left alone."""

        melodies = []

        for name in sorted(os.listdir(self.folder)):

            if not re.fullmatch(r"[0-9a-f]{12}\.json", name):
                continue

            try:
                with open(os.path.join(self.folder, name), encoding="utf-8") as f:
                    melody = json.load(f)
            except (OSError, ValueError) as e:
                print("cannot read %s: %s" % (name, e), file=sys.stderr)
                continue

            if isinstance(melody, dict):
                melody["id"] = name[:-5]
                melodies.append(melody)

        return melodies

    def save(self, melody_id, melody):
        """Write a melody whole or not at all, so a crash never harms the old one."""

        with self.lock:
            temporary = self.path(melody_id) + ".tmp"

            with open(temporary, "w", encoding="utf-8") as f:
                json.dump(melody, f, ensure_ascii=False)

            os.replace(temporary, self.path(melody_id))

    def delete(self, melody_id):
        """Remove a melody. One that is gone already is no problem."""

        with self.lock:

            try:
                os.remove(self.path(melody_id))
            except FileNotFoundError:
                pass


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


class Handler(BaseHTTPRequestHandler):
    """Answers the page's requests."""

    library = None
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

        port = self.server.server_address[1]

        if self.headers.get("Host") not in ("127.0.0.1:%d" % port, "localhost:%d" % port):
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

    def route(self):
        """The addresses there are."""

        url = urllib.parse.urlsplit(self.path)
        what = (self.command, url.path)
        melody = MELODY_PATH.fullmatch(url.path)

        if what == ("GET", "/"):

            with open(PAGE, "rb") as f:
                self.answer(200, f.read(), "text/html; charset=utf-8")

        elif what == ("GET", "/api/melodies"):
            self.answer(200, json.dumps(self.library.all()).encode())

        elif what == ("POST", "/api/mp3"):
            title = urllib.parse.parse_qs(url.query).get("title", ["Melody"])[0]
            title = title.replace("\0", "")[:200]
            self.answer(200, make_mp3(self.body(MAX_WAV), title), "audio/mpeg")

        elif self.command == "PUT" and melody:

            try:
                content = json.loads(self.body(MAX_MELODY))
            except ValueError:
                raise Problem(400, "not JSON")

            if not isinstance(content, dict):
                raise Problem(400, "not a melody")

            self.library.save(melody[1], content)
            self.answer(200, b"{}")

        elif self.command == "DELETE" and melody:
            self.library.delete(melody[1])
            self.answer(200, b"{}")

        else:
            raise Problem(404, "nothing here")


class Server(ThreadingHTTPServer):
    """Threads that do not hold the program up when it is stopped."""

    daemon_threads = True


def open_server(first_port):
    """A server on the first free port from the wanted one."""

    for port in list(range(first_port, min(first_port + 20, 65536))) + [0]:

        try:
            return Server(("127.0.0.1", port), Handler)
        except OSError:
            continue

    sys.exit("No free port from %d on" % first_port)


def main():
    """Command line entry point."""

    p = argparse.ArgumentParser(description="Make melodies that stay in a key, in the browser")
    p.add_argument("--version", action="version", version="%(prog)s " + VERSION)
    p.add_argument("--melodies", default=os.path.join(HERE, "melodies"), metavar="DIR",
                   help="the folder the melodies are saved in (default: melodies, next to this program)")
    p.add_argument("--port", type=int, default=8775,
                   help="port to serve on (default 8775, the next free one if taken)")
    p.add_argument("--no-browser", action="store_true", help="only print the address, open no browser")
    args = p.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is needed. On Alpine: doas apk add ffmpeg")

    if not os.path.exists(PAGE):
        sys.exit("melody_creator.html must be next to melody_creator.py")

    Handler.library = Library(args.melodies)
    server = open_server(args.port)
    url = "http://127.0.0.1:%d/" % server.server_address[1]
    print("Melody creator is at %s\nmelodies in %s\nCtrl+C here stops it" % (url, Handler.library.folder),
          file=sys.stderr)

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
