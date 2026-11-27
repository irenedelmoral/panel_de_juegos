
import requests

URL = "http://127.0.0.1:5000"

# ANSI colors
RED = "\033[31m"
GREEN = "\033[32m"
BLUE = "\033[34m"
RESET = "\033[0m"


def test_get_games():
    r = requests.get(f"{URL}/games", timeout=5)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}"
    assert isinstance(r.json(), list), "Response is not a list"


def test_login():
    r = requests.post(
        f"{URL}/login",
        json={"username": "admin", "password": "123"},
        timeout=5,
    )
    assert r.status_code == 200, f"Expected 200, got {r.status_code}"
    assert "token" in r.json(), "Token missing from response"

    return {"Authorization": r.json()["token"]}


def test_login_invalid():
    r = requests.post(
        f"{URL}/login",
        json={"username": "admin", "password": "wrong"},
        timeout=5,
    )
    assert r.status_code == 401, f"Expected 401, got {r.status_code}"


def test_create_without_login():
    r = requests.post(
        f"{URL}/games",
        json={
            "title": "Zelda",
            "description": "RPG",
            "year": 1986,
            "img_url": "https://example.com/zelda.png",
        },
        timeout=5,
    )
    assert r.status_code == 401, f"Expected 401, got {r.status_code}"


def test_create_game(headers):
    r = requests.post(
        f"{URL}/games",
        headers=headers,
        json={
            "title": "Minecraft",
            "description": "Adventure and open-world game",
            "year": 2011,
            "url": "https://www.minecraft.net/",
            "img_url": "https://example.com/minecraft.png",
            "categories": ["Adventure", "Open World"],
        },
        timeout=5,
    )

    assert r.status_code == 201, f"Expected 201, got {r.status_code}"

    game = r.json()
    assert "id" in game, "Game ID missing"
    assert game["title"] == "Minecraft", "Incorrect title"
    assert set(game["categories"]) == {"Adventure", "Open World"}, (
        "Incorrect categories"
    )

    return game["id"]


def test_update_game(headers, game_id):
    r = requests.put(
        f"{URL}/games/{game_id}",
        headers=headers,
        json={
            "title": "Minecraft Updated",
            "categories": ["Adventure", "Survival"],
        },
        timeout=5,
    )

    assert r.status_code == 200, f"Expected 200, got {r.status_code}"
    assert r.json()["title"] == "Minecraft Updated", "Title not updated"
    assert set(r.json()["categories"]) == {"Adventure", "Survival"}, (
        "Categories not updated"
    )


def test_update_nonexistent_game(headers):
    r = requests.put(
        f"{URL}/games/-1",
        headers=headers,
        json={"title": "Invalid"},
        timeout=5,
    )
    assert r.status_code == 404, f"Expected 404, got {r.status_code}"


def test_delete_game(headers, game_id):
    r = requests.delete(
        f"{URL}/games/{game_id}",
        headers=headers,
        timeout=5,
    )
    assert r.status_code == 200, f"Expected 200, got {r.status_code}"

    r = requests.get(f"{URL}/games", timeout=5)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}"
    assert all(g["id"] != game_id for g in r.json()), (
        "Game still exists after deletion"
    )


def run_test(name, function, *args):
    try:
        function(*args)
        print(f"{GREEN}[PASSED]{RESET} {name}")
        return True

    except AssertionError as e:
        print(f"{RED}[FAILED]{RESET} {name}: {e}")

    except requests.RequestException as e:
        print(f"{RED}[ERROR]{RESET} {name}: Request failed: {e}")

    except Exception as e:
        print(f"{RED}[ERROR]{RESET} {name}: {type(e).__name__}: {e}")

    return False


def test():
    results = []

    # Independent tests
    results.append(run_test("GET games", test_get_games))
    results.append(run_test("Invalid login", test_login_invalid))
    results.append(
        run_test("Create without login", test_create_without_login)
    )

    # Valid login
    headers = None

    try:
        headers = test_login()
        print(f"{GREEN}[PASSED]{RESET} Valid login")
        results.append(True)

    except Exception as e:
        print(f"{RED}[FAILED]{RESET} Valid login: {e}")
        results.append(False)

    game_id = None

    if headers is not None:
        # Create game
        try:
            game_id = test_create_game(headers)
            print(f"{GREEN}[PASSED]{RESET} Create game")
            results.append(True)

        except Exception as e:
            print(f"{RED}[FAILED]{RESET} Create game: {e}")
            results.append(False)

        if game_id is not None:
            results.append(
                run_test("Update game", test_update_game, headers, game_id)
            )
            results.append(
                run_test(
                    "Update nonexistent game",
                    test_update_nonexistent_game,
                    headers,
                )
            )
            results.append(
                run_test("Delete game", test_delete_game, headers, game_id)
            )

    passed = sum(results)
    failed = len(results) - passed
    total = len(results)

    print(f"\n{BLUE}========== TEST SUMMARY =========={RESET}")
    print(f"{BLUE}Total:  {total}{RESET}")
    print(f"{GREEN}Passed: {passed}{RESET}")
    print(f"{RED}Failed: {failed}{RESET}")
    print(f"{BLUE}=================================={RESET}")


if __name__ == "__main__":
    test()