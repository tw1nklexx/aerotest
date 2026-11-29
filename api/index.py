from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlencode, urlsplit

from app import API_PATHS, api_result, json_result, prepare_database

workspace = TemporaryDirectory(prefix="aeropotok-")
database = Path(workspace.name) / "traffic.sqlite3"
prepare_database(database)


def application(environ, start_response):
    params = parse_qs(environ.get("QUERY_STRING", ""))
    path = environ.get("PATH_INFO", "")
    endpoint = params.pop("endpoint", [])
    if path not in API_PATHS and endpoint:
        path = "/api/" + endpoint[0]
    status = "200 OK"
    if path not in API_PATHS:
        status = "404 Not Found"
        result = json_result({"error": "Маршрут не найден"})
    elif environ["REQUEST_METHOD"] != "GET":
        status = "405 Method Not Allowed"
        result = json_result({"error": "Поддерживается только GET"})
    else:
        try:
            result = api_result(database, urlsplit(path + "?" + urlencode(params, doseq=True)))
        except ValueError as error:
            status = "400 Bad Request"
            result = json_result({"error": str(error)})
    body, content_type, download = result
    headers = [("Content-Type", content_type), ("Content-Length", str(len(body)))]
    if download:
        headers.append(("Content-Disposition", 'attachment; filename="passenger-traffic.csv"'))
    start_response(status, headers)
    return [body]


app = application
