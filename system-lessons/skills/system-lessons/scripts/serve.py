#!/usr/bin/env python3
"""Preview lessons with caching turned off, so every reload shows your latest edit.

    python serve.py [directory] [--port 4321]

Opening index.html straight from disk also works; this is for live editing.
"""
import argparse
import functools
import http.server
import sys


class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stderr.write("%s\n" % (fmt % args))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("directory", nargs="?", default=".")
    ap.add_argument("--port", type=int, default=4321)
    args = ap.parse_args()
    handler = functools.partial(NoCache, directory=args.directory)
    with http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler) as httpd:
        print(f"Serving {args.directory} at http://localhost:{args.port}/", flush=True)
        httpd.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
