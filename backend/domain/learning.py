from hashlib import sha256
from math import exp
import json

import numpy as np
from sklearn.linear_model import PoissonRegressor
from sklearn.metrics import mean_poisson_deviance

COVERAGE = 0.9

def features(row):
    return [int(row['feed']=='cradle'), row['gutter']]

def exposure(row):
    return row['last']-row['first']+1

def poisson_quantile(probability, mean):
    if mean<=0:
        return 0
    if mean>600:
        raise ValueError('合并余量过大，请拆小预约页段')
    term = exp(-mean)
    total = term
    pages = 0
    while total<probability:
        pages += 1
        term *= mean/pages
        total += term
    return pages

def plan_pages(segments):
    known = sum(segment['known'] for segment in segments)
    reserve = sum(segment['reserve'] for segment in segments)
    return known+poisson_quantile(COVERAGE, reserve)

def calculate(data):
    rows = data['history']
    train, test = rows[:-6], rows[-6:]
    weights = np.asarray([exposure(row) for row in train])
    counts = np.asarray([len(row['faults']) for row in train])
    model = PoissonRegressor(alpha=.015,max_iter=200).fit(
        [features(row) for row in train], counts/weights, sample_weight=weights)
    test_exposures = np.asarray([exposure(row) for row in test])
    test_counts = [len(row['faults']) for row in test]
    segments = []
    for check in data['checks']:
        forecast = float(model.predict([features(check)])[0])*exposure(check)
        known = len(check['faults'])
        segments.append({'check':check['code'],
                         'pages':sorted(item['page'] for item in check['faults']),
                         'known':known,
                         'expected':round(forecast,4),
                         'reserve':round(max(forecast-known,0),4)})
    return {'algorithm':'PoissonRegressor','coverage':COVERAGE,
            'segments':segments,
            'expected_count':round(sum(segment['expected'] for segment in segments),4),
            'planned_pages':plan_pages(segments),
            'exposure_pages':sum(exposure(check) for check in data['checks']),
            'training_segments':len(train),'holdout_segments':len(test),
            'holdout_mean_poisson_deviance':round(mean_poisson_deviance(
                test_counts,model.predict([features(row) for row in test])*test_exposures),5),
            'constant_mean_poisson_deviance':round(mean_poisson_deviance(
                test_counts,counts.sum()/weights.sum()*test_exposures),5),
            'input_hash':sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()}
