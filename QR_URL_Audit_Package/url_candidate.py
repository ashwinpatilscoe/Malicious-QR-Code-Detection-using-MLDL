"""Experimental URL classifier. No network requests are made."""
from pathlib import Path
from urllib.parse import urlsplit
import joblib
import numpy as np


def normalize_url(url):
    """Match the character-model experiment's normalization for supported inputs."""
    if not isinstance(url, str):
        raise ValueError('Expected URL text')
    text = url.strip()
    if not text or any(c.isspace() for c in text):
        raise ValueError('Empty URL or embedded whitespace')
    prepared = text if text.lower().startswith(('http://', 'https://', '//')) else '//' + text
    parsed = urlsplit(prepared)
    host = (parsed.hostname or '').lower().removeprefix('www.')
    if not host or ('.' not in host and ':' not in host):
        raise ValueError('Unsupported hostname')
    # The fitted experiment omitted credentials and port values. Abstain on them.
        # Credentials still require manual review.
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Credentials require separate review")

    # Validate the port, then omit it to match training normalization.
    _ = parsed.port
    return (host + (parsed.path or '/')
            + ('?' + parsed.query if parsed.query else '')
            + ('#' + parsed.fragment if parsed.fragment else ''))


def load_candidate(path=None):
    if path is None:
        path = Path(__file__).with_name('url_character_candidate.joblib')
    return joblib.load(path)


def predict_urls(urls, bundle=None):
    if bundle is None:
        bundle = load_candidate()
    texts = [normalize_url(url) for url in urls]
    matrix = bundle['vectorizer'].transform(texts)
    model = bundle['model']
    column = list(model.classes_).index(1)
    scores = model.predict_proba(matrix)[:, column]
    return [dict(url=url, prediction='Potentially malicious' if score > 0.5 else 'Likely benign',
                 malicious_score=float(score)) for url, score in zip(urls, scores)]
