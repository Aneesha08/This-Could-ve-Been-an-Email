#!/usr/bin/env python3
"""Local web server for the Meeting Productivity Analyzer UI."""

from __future__ import annotations

import cgi
import json
import mimetypes
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

from meeting_productivity_analyzer import build_report_from_text, transcribe_audio


ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
PORT = 8765


class MeetingHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = unquote(self.path.split("?", 1)[0])
        if path in {"/", "/meeting_analyzer"}:
            path = "/meeting_analyzer.html"
        file_path = (ROOT / path.lstrip("/")).resolve()
        if not str(file_path).startswith(str(ROOT)) or not file_path.exists() or file_path.is_dir():
            self.send_error(404, "Not found")
            return
        content_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        data = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        route = self.path.split("?", 1)[0]
        if route == "/api/analyze-audio":
            self.handle_audio_analysis()
            return
        if route != "/api/analyze":
            self.send_error(404, "Not found")
            return
        try:
            payload = self.read_json()
            transcript = self.coerce_text(payload.get("transcript", ""))
            report = build_report_from_text(
                transcript=transcript,
                roles=payload.get("roles") or {},
                meeting_type=str(payload.get("meeting_type", "goal-oriented")),
                meeting_id=str(payload.get("meeting_id", "meeting")),
            )
            self.send_json(200, report)
        except Exception as exc:
            self.send_json(400, {"error": str(exc)})

    def handle_audio_analysis(self) -> None:
        try:
            fields = self.read_multipart()
            audio_item = self.multipart_field(fields, "audio")
            if audio_item is None or not getattr(audio_item, "filename", ""):
                self.send_json(400, {"error": "No audio file was uploaded."})
                return

            suffix = Path(audio_item.filename).suffix or ".audio"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
                temp_path = Path(temp.name)
                temp.write(audio_item.file.read())

            try:
                transcript = transcribe_audio(temp_path)
            except SystemExit as exc:
                self.send_json(400, {"error": str(exc)})
                return
            finally:
                temp_path.unlink(missing_ok=True)

            roles = self.parse_json_field(self.multipart_field(fields, "roles"), {})
            if not isinstance(roles, dict):
                roles = {}
            meeting_type = self.field_value(self.multipart_field(fields, "meeting_type"), "goal-oriented")
            meeting_id = self.field_value(self.multipart_field(fields, "meeting_id"), Path(audio_item.filename).stem)
            report = build_report_from_text(
                transcript=transcript,
                roles=roles,
                meeting_type=meeting_type,
                meeting_id=meeting_id,
            )
            report["transcript"] = transcript
            report["audio_filename"] = audio_item.filename
            self.send_json(200, report)
        except Exception as exc:
            self.send_json(400, {"error": str(exc)})

    def read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def read_multipart(self) -> cgi.FieldStorage:
        content_type = self.headers.get("Content-Type", "")
        if "multipart/form-data" not in content_type:
            raise ValueError("Expected multipart/form-data.")
        environ = {
            "REQUEST_METHOD": "POST",
            "CONTENT_TYPE": content_type,
            "CONTENT_LENGTH": self.headers.get("Content-Length", "0"),
        }
        return cgi.FieldStorage(fp=self.rfile, headers=self.headers, environ=environ)

    def multipart_field(self, fields: cgi.FieldStorage, name: str) -> object | None:
        if name not in fields:
            return None
        field = fields[name]
        if isinstance(field, list):
            return field[0] if field else None
        return field

    def field_value(self, field: object, default: str = "") -> str:
        value = getattr(field, "value", None)
        if value is None:
            return default
        return str(value)

    def parse_json_field(self, field: object, default: object) -> object:
        value = getattr(field, "value", None)
        if value is None:
            return default
        return json.loads(str(value))

    def coerce_text(self, value: object) -> str:
        if isinstance(value, str):
            return value
        if isinstance(value, dict) and "value" in value:
            nested = value.get("value")
            return nested if isinstance(nested, str) else str(nested or "")
        return str(value or "")

    def send_json(self, status: int, data: dict) -> None:
        body = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        print(f"{self.address_string()} - {format % args}")


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), MeetingHandler)
    print(f"Meeting Productivity Analyzer running at http://{HOST}:{PORT}/")
    server.serve_forever()


if __name__ == "__main__":
    main()
