from importlib import import_module
from pkgutil import iter_modules

from fastapi import FastAPI


def register_controllers(app: FastAPI, package: str) -> None:
    for info in iter_modules(import_module(package).__path__):
        module = import_module(f"{package}.{info.name}")
        found = [
            obj
            for obj in vars(module).values()
            if isinstance(obj, type) and obj.__module__ == module.__name__ and "router" in vars(obj)
        ]
        if not found:
            raise RuntimeError(f"{module.__name__}: no class decorated with @Controller")
        for controller in found:
            app.include_router(controller.router)
