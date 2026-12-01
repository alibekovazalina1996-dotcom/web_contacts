import socket
from pathlib import Path

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"

ROUTES = {
    "/": "index.html",
    "/catalog": "catalog.html",
    "/category": "category.html",
    "/contacts": "contacts.html",
}


def read_template(file_name):
    file_path = TEMPLATES_DIR / file_name
    if not file_path.exists():
        return None
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def make_response(status, body, content_type="text/html; charset=utf-8"):
    body_bytes = body.encode("utf-8")
    headers = (
        f"HTTP/1.1 {status}\r\n"
        f"Content-Type: {content_type}\r\n"
        f"Content-Length: {len(body_bytes)}\r\n"
        f"Connection: close\r\n"
        f"\r\n"
    )
    return headers.encode("utf-8") + body_bytes


def handle_request(request_data):
    try:
        request_line = request_data.split("\r\n")[0]
        method, path, _ = request_line.split()
    except ValueError:
        return make_response("400 Bad Request", "<h1>400 Bad Request</h1>")

    path = path.split("?")[0]

    if method == "GET":
        file_name = ROUTES.get(path)
        if file_name:
            content = read_template(file_name)
            if content is not None:
                return make_response("200 OK", content)
        return make_response("404 Not Found", "<h1>404 Not Found</h1>")

    elif method == "POST":
        parts = request_data.split("\r\n\r\n", 1)
        body = parts[1] if len(parts) > 1 else ""
        print("POST data:", body)
        return make_response("200 OK", "<h1>POST received</h1>")

    return make_response("405 Method Not Allowed", "<h1>405 Method Not Allowed</h1>")


def run_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(("localhost", 8000))
    server_socket.listen(5)
    print("Server started on http://localhost:8000")

    while True:
        client_socket, _ = server_socket.accept()
        try:
            request_data = client_socket.recv(4096).decode("utf-8", errors="ignore")
            if request_data:
                response = handle_request(request_data)
                client_socket.sendall(response)
        finally:
            client_socket.close()


if __name__ == "__main__":
    run_server()