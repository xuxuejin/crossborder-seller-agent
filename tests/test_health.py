import unittest

from fastapi.testclient import TestClient

from app.config.settings import Settings
from app.main import create_app


class HealthCheckTests(unittest.TestCase):
    def test_liveness_returns_ok(self) -> None:

        settings = Settings(database_url="mysql+aiomysql://test:test@127.0.0.1/test")
        app = create_app(settings)

        with TestClient(app) as client:
            response = client.get("/health/live")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})


if __name__ == "__main__":
    unittest.main()
