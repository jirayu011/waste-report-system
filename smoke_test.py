from app import app
from services.cache import cache


def assert_ok(client, path):
    response = client.get(path)
    assert response.status_code == 200, f"{path} returned {response.status_code}"
    return response


def main():
    with app.test_client() as client:
        cache.clear()
        assert_ok(client, "/api/health")
        assert_ok(client, "/dashboard/")
        assert_ok(client, "/daily/")
        monthly = assert_ok(client, "/api/monthly")
        assert isinstance(monthly.json["records"], list)
        for row in monthly.json["records"]:
            assert "store" in row
            assert "date" not in row
        assert_ok(client, "/monthly/")
    print("Smoke test passed")


if __name__ == "__main__":
    main()
