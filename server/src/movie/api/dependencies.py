from fastapi import Request

from bootstrap import AppContainer


def get_container(request: Request) -> AppContainer:
    return request.app.state.container
