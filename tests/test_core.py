import sys
from typing import Annotated

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.core.controller import Controller, Get, Post
from app.core.discovery import register_controllers
from app.core.errors import ConflictError, NotFoundError, register_error_handlers


class Body(BaseModel):
    name: str


class Greeter:
    def greet(self, name: str) -> str:
        return f"hi {name}"


@Controller("/things")
class ThingController:
    def __init__(self, greeter: Annotated[Greeter, Depends()]):
        self.greeter = greeter

    @Get("/missing")
    def missing(self):
        raise NotFoundError("no thing")

    @Get("/conflict")
    def conflict(self):
        raise ConflictError("already done")

    @Get("/{thing_id}")
    def show(self, thing_id: int):
        return {"id": thing_id}

    @Post(status_code=201)
    async def create(self, body: Body):
        return {"message": self.greeter.greet(body.name)}


@pytest.fixture
def things() -> TestClient:
    app = FastAPI()
    register_error_handlers(app)
    app.include_router(ThingController.router)
    return TestClient(app)


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_path_params_are_parsed_and_validated(things):
    assert things.get("/things/7").json() == {"id": 7}
    assert things.get("/things/abc").status_code == 422


def test_body_is_validated_and_constructor_is_injected(things):
    response = things.post("/things", json={"name": "Ana"})
    assert response.status_code == 201
    assert response.json() == {"message": "hi Ana"}
    assert things.post("/things", json={}).status_code == 422


def test_self_is_not_exposed_in_openapi(things):
    operation = things.app.openapi()["paths"]["/things/{thing_id}"]["get"]
    assert [p["name"] for p in operation["parameters"]] == ["thing_id"]


@pytest.mark.parametrize(("path", "status"), [("missing", 404), ("conflict", 409)])
def test_domain_errors_become_http_status(things, path, status):
    assert things.get(f"/things/{path}").status_code == status


def test_discovery_rejects_file_without_controller(tmp_path, monkeypatch):
    package = tmp_path / "broken_controllers"
    package.mkdir()
    (package / "__init__.py").touch()
    (package / "foo_controller.py").write_text("class Foo: pass\n")
    monkeypatch.syspath_prepend(tmp_path)

    with pytest.raises(RuntimeError, match="foo_controller"):
        register_controllers(FastAPI(), "broken_controllers")

    for name in [m for m in sys.modules if m.startswith("broken_controllers")]:
        del sys.modules[name]
