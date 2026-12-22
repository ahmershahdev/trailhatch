"""Reproducible logistic preference model trained on synthetic ratings."""
from functools import lru_cache
from math import exp, log
from random import Random
from pathlib import Path
import json


def probability(weights, features):
    value = sum(w * x for w, x in zip(weights, features))
    return 1 / (1 + exp(-max(-30, min(30, value))))


def samples(seed, count):
    random = Random(seed)
    rows = []
    for _ in range(count):
        features = (1, random.choice([0, 1]), random.random(), random.random(), random.choice([0, 1]))
        expected = probability((-2.3, 2.6, 1.2, 0.9, 0.8), features)
        rows.append((features, int(random.random() < expected)))
    return rows


@lru_cache(maxsize=1)
def train():
    rows = samples(42, 1400)
    weights = [0.0] * 5
    for _ in range(300):
        gradient = [0.0] * len(weights)
        for features, label in rows:
            error = probability(weights, features) - label
            for i, feature in enumerate(features):
                gradient[i] += error * feature
        weights = [weight - 0.8 * change / len(rows) for weight, change in zip(weights, gradient)]
    return tuple(weights)


@lru_cache(maxsize=1)
def fitted_weights():
    artifact = json.loads(Path(__file__).with_name('preference-model.json').read_text(encoding='utf-8'))
    return tuple(artifact['weights'])


def rank(place, interest, available, travelers, accessibility):
    features = (1, int(interest == 'balanced' or place[1] == interest),
                1 - min(1, place[2] * travelers / max(1, available)),
                1 - min(1, place[3] / 240), int(not accessibility or place[6]))
    return probability(fitted_weights(), features)


def evaluate():
    rows = samples(71, 400)
    predictions = [probability(train(), features) for features, _ in rows]
    labels = [label for _, label in rows]
    accuracy = sum((value >= .5) == bool(label) for value, label in zip(predictions, labels)) / len(labels)
    baseline = max(sum(labels), len(labels) - sum(labels)) / len(labels)
    loss = -sum(label * log(value) + (1 - label) * log(1 - value) for value, label in zip(predictions, labels)) / len(labels)
    return {'accuracy': accuracy, 'majority_baseline': baseline, 'log_loss': loss, 'holdout': len(rows)}
