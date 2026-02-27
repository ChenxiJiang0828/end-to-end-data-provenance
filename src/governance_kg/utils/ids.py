# ID helpers: doc:, sec:, claim:, model:, model_version:, dataset_version:, act:
def make_id(prefix: str, *parts: str) -> str:
    safe = [p.strip().lower().replace(' ', '_') for p in parts if p]
    return prefix + ':'.join(safe)
