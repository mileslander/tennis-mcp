import io
import urllib.error
import pytest
import mcp_tennis as server


class FakeResponse(io.BytesIO):
    """Stands in for the HTTP response: a context manager with .headers and .read(n)."""

    def __init__(self, data: bytes):
        super().__init__(data)
        self.headers = {"Content-Length": str(len(data))}


class BrokenResponse(FakeResponse):
    """A response whose connection drops partway through the download."""

    def read(self, n=-1):
        raise ConnectionResetError("dropped")


@pytest.fixture
def fake_urlopen(monkeypatch):
    """Call fake_urlopen(result): result is bytes to return, an exception to raise,
    or a response object to return as is. Returns a list that collects the
    Request objects _refresh_db sends."""
    requests = []

    def install(result):
        def fake(req, timeout=None):
            requests.append(req)
            if isinstance(result, Exception):
                raise result
            if isinstance(result, bytes):
                return FakeResponse(result)
            return result

        monkeypatch.setattr(server.urllib.request, "urlopen", fake)
        return requests

    return install


def http_error(code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(server.DB_URL, code, "error", {}, None)


def tmp_file(db_path):
    return db_path.with_suffix(".db.tmp")


def test_refresh_first_download(missing_db, fresh_state, fake_urlopen):
    fake_urlopen(b"new database bytes")

    server._refresh_db()

    assert fresh_state.status == "up_to_date"
    assert fresh_state.bytes_total == len(b"new database bytes")
    assert missing_db.read_bytes() == b"new database bytes"
    assert not tmp_file(missing_db).exists()


def test_refresh_first_download_has_no_if_modified_since(missing_db, fresh_state, fake_urlopen):
    requests = fake_urlopen(b"new database bytes")

    server._refresh_db()

    assert not requests[0].has_header("If-modified-since")


def test_refresh_existing_db_sends_if_modified_since(test_db, fresh_state, fake_urlopen):
    requests = fake_urlopen(http_error(304))

    server._refresh_db()

    assert requests[0].has_header("If-modified-since")


def test_refresh_replaces_existing_db(test_db, fresh_state, fake_urlopen):
    fake_urlopen(b"newer database bytes")

    server._refresh_db()

    assert fresh_state.status == "up_to_date"
    assert test_db.read_bytes() == b"newer database bytes"
    assert not tmp_file(test_db).exists()


def test_refresh_not_modified(test_db, fresh_state, fake_urlopen):
    original = test_db.read_bytes()
    fake_urlopen(http_error(304))

    server._refresh_db()

    assert fresh_state.status == "up_to_date"
    assert fresh_state.error is None
    assert test_db.read_bytes() == original


def test_refresh_http_error(test_db, fresh_state, fake_urlopen):
    original = test_db.read_bytes()
    fake_urlopen(http_error(500))

    server._refresh_db()

    assert fresh_state.status == "failed"
    assert fresh_state.error == "HTTP 500"
    assert test_db.read_bytes() == original


def test_refresh_network_down(missing_db, fresh_state, fake_urlopen):
    fake_urlopen(urllib.error.URLError("no network"))

    server._refresh_db()

    assert fresh_state.status == "failed"
    assert "no network" in fresh_state.error
    assert not missing_db.exists()
    assert not tmp_file(missing_db).exists()


def test_refresh_download_dies_halfway(test_db, fresh_state, fake_urlopen):
    original = test_db.read_bytes()
    fake_urlopen(BrokenResponse(b"x" * 100))

    server._refresh_db()

    assert fresh_state.status == "failed"
    assert "dropped" in fresh_state.error
    assert test_db.read_bytes() == original
    assert not tmp_file(test_db).exists()
