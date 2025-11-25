import json
import asyncio
import sys
from pathlib import Path

# Add project root to Python path when running as script
# This must happen before any absolute imports from data_pipeline
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import typer
from typing import Annotated

from data_pipeline.parse.parse import ParseData

app = typer.Typer()


@app.command()
def parse(
    url: str,
):
    """
    Parse product data from a URL.

    Example:
        python -m data_pipeline.parse.parse_cli https://www.myntra.com/product/12345
        python data_pipeline/parse/parse_cli.py https://www.myntra.com/product/12345
    """

    try:
        parser = ParseData()
        result = asyncio.run(parser.parse(url))

        typer.echo(json.dumps(result, indent=2))

    except KeyboardInterrupt:
        typer.echo("\nInterrupted by user", err=True)
        raise typer.Exit(1)
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
