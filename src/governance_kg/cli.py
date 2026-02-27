import typer

app = typer.Typer(help='Governance KG CLI')

@app.command()
def extract(model_card: str, dataset_card: str, out: str):
    """Parse HF-style cards and emit middle JSON."""
    raise NotImplementedError

@app.command()
def build_kg(json_path: str):
    """Import middle JSON into Neo4j."""
    raise NotImplementedError

@app.command()
def viz(json_path: str, out: str):
    """Create HTML visualization from middle JSON."""
    raise NotImplementedError

@app.command()
def run_all(config: str = 'configs/pipeline.yaml'):
    """Run extract -> build_kg -> viz using a YAML config."""
    raise NotImplementedError

if __name__ == '__main__':
    app()
