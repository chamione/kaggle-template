from kaggle_template.config import PROJECT_ROOT, load_config, resolve_paths


def test_load_config():
    cfg = load_config()
    assert cfg.random_seed == 42
    assert cfg.paths.raw == "data/raw"


def test_resolve_paths():
    cfg = load_config()
    paths = resolve_paths(cfg.paths)
    assert paths.raw == PROJECT_ROOT / "data" / "raw"
