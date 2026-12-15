"""Independent read-only check of the CurrentIQ complete daily record format."""
import argparse
import csv
import hashlib
import json
import math
import statistics
import sys
from datetime import date, timedelta
from decimal import Decimal
from itertools import groupby
from pathlib import Path

HEADERS = {
    'daily': 'date,pnl,cumulative_pnl,pnl_drawdown,proof_id',
    'weekly': 'period_start,period_end,pnl,max_pnl_drawdown,proof_id',
    'monthly': 'period_start,period_end,pnl,max_pnl_drawdown,proof_id',
    'summary': 'year,period_start,period_end,pnl,max_pnl_drawdown,sharpe,proof_id',
    'stress': 'year,worst_day,worst_day_pnl,worst_month,worst_month_pnl,max_pnl_drawdown,proof_id',
}


def require(test, message):
    if not test:
        raise ValueError(message)


def rows(root, key):
    sub = 'risk' if key == 'stress' else 'core'
    path = root / 'data' / sub / (key+'.csv')
    with path.open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames == HEADERS[key].split(','), f'{key} header')
        for n, row in enumerate(reader, 2):
            require(None not in row and None not in row.values(), f'{key} row {n} width')
            proof = row.pop('proof_id')
            body = json.dumps(row, sort_keys=True, separators=(',', ':')).encode()
            require(hashlib.sha256(body).hexdigest() == proof, f'{key} proof on line {n}')
            yield row


def units(amount):
    x = Decimal(amount)
    require(x.is_finite() and x.as_tuple().exponent == -6, f'Expected six decimal places, got {amount!r}')
    return int(x*1_000_000)


def groups(a, period):
    return [list(g) for _, g in groupby(a, lambda pair: period(pair[0]))]


def months(a):
    return groups(a, lambda d: (d.year, d.month))


def total(a):
    return sum(n for _, n in a)


def drawdown(a):
    high = cum = low = 0
    for _, n in a:
        cum += n
        high = max(high, cum)
        low = min(low, cum-high)
    return low


def check_period(a, r):
    label = str(a[0][0])
    require((r['period_start'], r['period_end']) == (label, str(a[-1][0])), 'Wrong boundaries '+label)
    require(units(r['pnl']) == total(a), 'Wrong total '+label)
    require(units(r['max_pnl_drawdown']) == drawdown(a), 'Wrong drawdown '+label)
    if 'sharpe' in r:
        values = list(map(total, months(a)))
        if len(set(values)) < 2:
            require(r['sharpe'] == '', 'Undefined Sharpe should be blank '+label)
        else:
            ratio = math.sqrt(12)*statistics.mean(values)/statistics.stdev(values)
            require(abs(float(r['sharpe'])-ratio) <= 0.00050001, 'Wrong Sharpe '+label)


def check(root, start, end):
    root = root.resolve()
    require(start.day == 1 and (end+timedelta(days=1)).day == 1 and end >= start,
            'Select complete calendar months')
    a = []
    high = cum = 0
    for r in rows(root, 'daily'):
        d = date.fromisoformat(r['date'])
        require(d == start+timedelta(days=len(a)), f'Missing, repeated or out-of-order date near {d}')
        require(r['pnl'] != '', f'Unscored {d}. Review coverage. Never fill this with an assumed zero.')
        amount = units(r['pnl'])
        a.append((d, amount))
        cum += amount
        high = max(high, cum)
        require(units(r['cumulative_pnl']) == cum and units(r['pnl_drawdown']) == cum-high,
                f'Daily cumulative or drawdown mismatch {d}')
    require(a and a[-1][0] == end, 'Record does not reach the requested end date')
    years = groups(a, lambda d: d.year)
    for k, buckets in [('weekly', groups(a, lambda d: d.isocalendar()[:2])),
                       ('monthly', months(a)), ('summary', years+[a])]:
        reports = list(rows(root, k))
        require(len(reports) == len(buckets), f'{k} period count')
        for i, (g, r) in enumerate(zip(buckets, reports)):
            if k == 'summary':
                require(r['year'] == (str(g[0][0].year) if i<len(years) else 'Total'), 'Year label')
            check_period(g, r)
    stress = list(rows(root, 'stress'))
    require(len(years) == len(stress), 'Risk row count')
    for g, r in zip(years, stress):
        day, loss = min(g, key=lambda x: x[1])
        worst = min(months(g), key=total)
        require(r['year'] == str(day.year) and r['worst_day'] == str(day)
                and units(r['worst_day_pnl']) == loss and r['worst_month'] == str(worst[0][0])[:7]
                and units(r['worst_month_pnl']) == total(worst)
                and units(r['max_pnl_drawdown']) == drawdown(g), f'Annual risk {day.year}')
    expected = {'README.md'} | {p.relative_to(root).as_posix() for p in (root/'data').rglob('*') if p.is_file()}
    seen = set()
    for line in (root/'proof/records.sha256').read_text(encoding='utf-8').splitlines():
        checksum, name = line.split('  ', 1)
        path = root/name
        require(name in expected-seen and path.resolve().is_relative_to(root), 'Unexpected manifest path '+name)
        require(hashlib.sha256(path.read_bytes()).hexdigest() == checksum, 'File digest mismatch '+name)
        seen.add(name)
    require(seen == expected, 'Missing file hashes '+str(sorted(expected-seen)))
    print(f'PASS {root.name} | {len(a)} days | {len(months(a))} months | net {cum/1e6:,.2f} USD | '
          f'Sharpe {reports[-1]["sharpe"]} | drawdown {drawdown(a)/1e6:,.2f} USD')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('checkout', type=Path, nargs='?', default=Path(__file__).resolve().parents[1])
    cli.add_argument('--start', type=date.fromisoformat, default=date(2023, 1, 1))
    cli.add_argument('--end', type=date.fromisoformat, default=date(2026,11,30))
    opts = cli.parse_args()
    try:
        check(opts.checkout, opts.start, opts.end)
    except (ValueError, KeyError, OSError, ArithmeticError, csv.Error) as exc:
        sys.exit('FAIL '+str(exc))
