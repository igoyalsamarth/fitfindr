"""
Helper functions for routing messages between workers through the exchange.
"""


def route_to_parse(message: str) -> None:
    """Route a message to the parse worker."""
    from workers.w_parse.tasks.parse import parse

    parse.send(message)


def route_to_normalize(message: str) -> None:
    """Route a message to the normalize worker."""
    from workers.w_normalize.tasks.normalize import normalize

    normalize.send(message)


def route_to_embed(message: str) -> None:
    """Route a message to the embed worker."""
    from workers.w_embed.tasks.embed import embed

    embed.send(message)


def route_to_score(message: str) -> None:
    """Route a message to the score worker."""
    from workers.w_score.tasks.score import score

    score.send(message)


def route_to_ingest(message: str) -> None:
    """Route a message to the ingest worker."""
    from workers.w_ingest.tasks.ingest import ingest

    ingest.send(message)
