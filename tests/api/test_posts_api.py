"""API-тести ресурсу /posts (створено командою /gen-test за правилами api-requests)."""
import allure
import pytest

from utils.data_generator import random_string


@allure.feature("API: пости")
@pytest.mark.api
class TestPostsApi:

    @allure.title("GET /posts/{post_id} повертає пост із обов'язковими полями")
    @pytest.mark.parametrize("post_id", [1, 50, 100])
    def test_get_post_by_id(self, api_client, post_id):
        response = api_client.get(f"/posts/{post_id}")
        assert response.status_code == 200
        body = response.json()
        assert body["id"] == post_id
        assert {"userId", "title", "body"} <= body.keys()

    @allure.title("GET /posts/{post_id} для неіснуючого поста повертає 404")
    @pytest.mark.parametrize("post_id", [0, 9999])
    def test_get_missing_post_returns_404(self, api_client, post_id):
        response = api_client.get(f"/posts/{post_id}")
        assert response.status_code == 404

    @allure.title("GET /posts?userId=1 повертає лише пости цього користувача")
    def test_filter_posts_by_user(self, api_client):
        response = api_client.get("/posts", params={"userId": 1})
        assert response.status_code == 200
        posts = response.json()
        assert posts, "Список постів не має бути порожнім"
        assert all(post["userId"] == 1 for post in posts)

    @allure.title("POST /posts створює пост зі згенерованими даними")
    def test_create_post(self, api_client):
        payload = {"title": random_string(12), "body": random_string(30), "userId": 1}
        response = api_client.post("/posts", json=payload)
        assert response.status_code == 201
        body = response.json()
        assert body["title"] == payload["title"]
        assert "id" in body
