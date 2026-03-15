import inspect
from collections.abc import Callable
from typing import Annotated, Any

from fastapi import APIRouter, Depends


def _route(method: str) -> Callable:
    def decorator_factory(path: str = "", **options: Any) -> Callable:
        def decorator(fn: Callable) -> Callable:
            fn.__route__ = (method, path, options)
            return fn

        return decorator

    return decorator_factory


Get, Post = _route("GET"), _route("POST")


def Controller(prefix: str, **options: Any) -> Callable[[type], type]:
    def decorator(cls: type) -> type:
        router = APIRouter(prefix=prefix, **options)
        for fn in list(vars(cls).values()):
            if not hasattr(fn, "__route__"):
                continue
            method, path, route_options = fn.__route__
            sig = inspect.signature(fn, eval_str=True)
            self_param, *rest = sig.parameters.values()
            injected = self_param.replace(
                annotation=Annotated[cls, Depends(cls)],
                kind=inspect.Parameter.KEYWORD_ONLY,
            )
            rest = [p.replace(kind=inspect.Parameter.KEYWORD_ONLY) for p in rest]
            fn.__signature__ = sig.replace(parameters=[injected, *rest])
            router.add_api_route(path, fn, methods=[method], **route_options)
        cls.router = router
        return cls

    return decorator
