import json
from http.server import BaseHTTPRequestHandler, HTTPServer


books = {}
next_id = 1


class BookAPI(BaseHTTPRequestHandler):

    def send_json(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def get_body(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length)) if length else {}

    # reads
    def do_GET(self):
        if self.path == "/books":
            return self.send_json(200, list(books.values()))

        if self.path.startswith("/books/"):
            book_id = int(self.path.split("/")[-1])
            if book_id in books:
                return self.send_json(200, books[book_id])
            return self.send_json(404, {"error": "Not found"})

    #creates
    def do_POST(self):
        global next_id
        if self.path == "/books":
            data = self.get_body()
            book = {
                "id": next_id,
                "book_name": data.get("book_name"),
                "author": data.get("author"),
                "publisher": data.get("publisher"),
            }
            books[next_id] = book
            next_id += 1
            return self.send_json(201, book)

    # updates
    def do_PUT(self):
        if self.path.startswith("/books/"):
            book_id = int(self.path.split("/")[-1])
            if book_id in books:
                data = self.get_body()
                books[book_id].update(
                    {
                        k: v
                        for k, v in data.items()
                        if k in ["book_name", "author", "publisher"]
                    }
                )
                return self.send_json(200, books[book_id])
            return self.send_json(404, {"error": "Not found"})

    # deletes
    def do_DELETE(self):
        if self.path.startswith("/books/"):
            book_id = int(self.path.split("/")[-1])
            if book_id in books:
                del books[book_id]
                return self.send_json(200, {"message": "Deleted"})
            return self.send_json(404, {"error": "Not found"})



HTTPServer(("", 5000), BookAPI).serve_forever()