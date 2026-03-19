import itertools
from collections.abc import Callable
from typing import Any

import starlette
from starlette.datastructures import URL, URLPath
from starlette.routing import NoMatchFound, Route, Router


def join_mounts(prefix: str, suffix: str) -> str:
    """Join mount prefixes and suffixes.

    Args:
        prefix: The prefix to join.
        suffix: The suffix to join.
    """
    prefixes = prefix.split(":")
    suffixes = suffix.split(":")

    for part in prefixes:
        if suffixes and suffixes[0] == part:
            suffixes.pop(0)

    return ":".join(itertools.chain(prefixes, suffixes))


class Request(starlette.requests.Request):

    def url_path_for(self, endpoint: (str | Callable[..., Any]), /, **
        path_params: Any) ->URLPath:
        """Get URL path for an endpoint.

        Args:
            endpoint: The endpoint to get the URL path for, can be name or a registered
                endpoint class.
            **path_params: URL path parameters.

        Returns:
            The URL path.
        """
        # Get the router from the app
        # The app could be a Router or a Mount, both have a router attribute
        app = self.app
        
        # Get the router
        if hasattr(app, 'router'):
            router = app.router
        else:
            router = app
        
        # Try to find the route by name
        try:
            return router.url_path_for(endpoint, **path_params)
        except NoMatchFound:
            # If not found by name, try to find by endpoint (callable)
            for route in router.routes:
                if route.endpoint is endpoint:
                    # Found a route with this endpoint
                    # Use the route's name to get the URL path
                    if route.name is not None:
                        return router.url_path_for(route.name, **path_params)
            
            # If still not found, raise NoMatchFound
            raise NoMatchFound(endpoint, path_params)

    def url_for(self, endpoint: (str | Callable[..., Any]), /, **
        path_params: Any) ->URL:
        """Get URL for an endpoint.

        Args:
            endpoint: The endpoint to get the URL for, can be name or a registered
                endpoint class.
            **path_params: URL path parameters.

        Returns:
            The URL.
        """
        # Get the URL path
        url_path = self.url_path_for(endpoint, **path_params)
        
        # Construct the full URL
        # Use the request's URL information
        return URL(
            scheme=self.url.scheme,
            host=self.url.host,
            port=self.url.port,
            path=url_path.path,
        )
