"""Reproduce the provisional character model on the existing training split."""
from pathlib import Path
from urllib.parse import urlsplit
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, roc_auc_score
import sklearn


def training_text(url):
    text = url.strip()
    prepared = text if text.lower().startswith(('http://', 'https://', '//')) else '//' + text
    try:
        p = urlsplit(prepared)
        host = (p.hostname or '').lower().removeprefix('www.')
        return host + (p.path or '/') + ('?' + p.query if p.query else '') + ('#' + p.fragment if p.fragment else '')
    except ValueError:
        return url


def is_homepage(url):
    text = url.strip()
    prepared = text if text.lower().startswith(('http://', 'https://', '//')) else '//' + text
    p = urlsplit(prepared)
    return p.path in ('', '/') and not p.query and not p.fragment


def main():
    path = Path('url_audit_data.csv.gz')
    if not path.exists():
        path = Path('url_features_v3.csv')
    data = pd.read_csv(path, usecols=['url', 'target', 'split'], keep_default_na=False)
    data = data.loc[data['split'] != 'test'].copy()
    train = data['split'].eq('train').to_numpy()
    valid = data['split'].eq('validation').to_numpy()
    assert (train | valid).all()
    y = data['target'].to_numpy()
    texts = np.array([training_text(u) for u in data['url']], dtype=object)
    homepage = data['url'].map(is_homepage).to_numpy()
    vectorizer = TfidfVectorizer(analyzer='char', ngram_range=(3, 5), min_df=3,
                               max_features=250000, sublinear_tf=True, dtype=np.float32)
    print('Learning character vocabulary from training URLs...')
    X_train = vectorizer.fit_transform(texts[train])
    X_val = vectorizer.transform(texts[valid])
    weights = np.ones(train.sum())
    weights[homepage[train] & (y[train] == 0)] = 2.0
    model = SGDClassifier(loss='log_loss', alpha=1e-6, max_iter=40, tol=1e-4,
                          class_weight='balanced', random_state=42, n_jobs=4)
    model.fit(X_train, y[train], sample_weight=weights)
    scores = model.predict_proba(X_val)[:, list(model.classes_).index(1)]
    rows = []
    for name, mask in [('all', np.ones(valid.sum(), bool)), ('home', homepage[valid])]:
        actual = y[valid][mask]
        predicted = scores[mask] > 0.5
        tn, fp, fn, tp = confusion_matrix(actual, predicted, labels=[0, 1]).ravel()
        rows.append(dict(subset=name, accuracy=accuracy_score(actual, predicted),
                         auc=roc_auc_score(actual, scores[mask]), fpr=float(fp/(fp+tn)),
                         recall=float(tp/(tp+fn))))
    print(pd.DataFrame(rows).to_string(index=False))
    # A separate filename protects the supplied candidate from accidental replacement.
    joblib.dump(dict(model=model, vectorizer=vectorizer, sklearn_version=sklearn.__version__,
                     normalization='character_v1_root_slash', experimental=True),
                'url_character_retrained.joblib', compress=3)
    Path('retrained_validation.json').write_text(json.dumps(rows, indent=2))

if __name__ == '__main__':
    main()
