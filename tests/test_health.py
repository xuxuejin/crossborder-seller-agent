import unittest

from fastapi.testclient import TestClient

from app.config.settings import get_settings
from app.main import create_app


class HealthCheckTests(unittest.TestCase):
    def test_health_endpoint_returns_ok(self) -> None:
        settings = get_settings()
        app = create_app(settings)

        with TestClient(app) as client:
            response = client.get("/api/v1/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})


if __name__ == "__main__":
    unittest.main()
