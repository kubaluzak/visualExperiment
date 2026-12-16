"""Instructor-only evaluator. Release to participants AFTER they stop editing.
Run from a group folder: python ../research/finish2.py
Or from the repository root: python research/finish2.py 2A (or 2B).
No third-party packages required. Executes local Python code, not a security sandbox.
Saves a local report first, then optionally submits it to the configured Supabase function.
"""
import argparse
import contextlib
import io
import getpass
import math
import re
import warnings
import urllib.error
import urllib.parse
import urllib.request
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone

# Paste the Edge Function URL here. Never paste the shared password or API keys.
RESULTS_URL = "https://fkfahzydqbznywblcebq.supabase.co/functions/v1/submit-result"

REFERENCE = '''from dataclasses import dataclass
@dataclass(frozen=True)
class Order:
    name: str
    products: tuple[str, ...]

PRODUCT_WEIGHTS = {'book': 1, 'laptop': 3, 'monitor': 5, 'chair': 8, 'printer': 6, 'phone': 1}
FRAGILE_PRODUCTS = ('laptop', 'monitor', 'phone')


def calculate_weight(order):
    return sum(PRODUCT_WEIGHTS[p] for p in order.products)


def pack_boxes(order):
    boxes = []
    current = []
    weight = 0
    fragile = False
    for p in order.products:
        w = PRODUCT_WEIGHTS[p]
        is_fragile = p in FRAGILE_PRODUCTS
        if current and (weight + w > 10 or (fragile and is_fragile)):
            boxes.append(tuple(current))
            current = []
            weight = 0
            fragile = False
        current.append(p)
        weight += w
        fragile = fragile or is_fragile
    if current:
        boxes.append(tuple(current))
    return tuple(boxes)


def calculate_shipping(total_weight, boxes):
    price = 5 * len(boxes) + 2 * total_weight
    if total_weight >= 20:
        price *= 0.9
    return round(float(price), 2)
'''

MUTATIONS = [('weight_distinct_only',
  'sum(PRODUCT_WEIGHTS[p] for p in order.products)',
  'sum(PRODUCT_WEIGHTS[p] for p in set(order.products))'),
 ('weight_omit_first',
  'sum(PRODUCT_WEIGHTS[p] for p in order.products)',
  'sum(PRODUCT_WEIGHTS[p] for p in order.products[1:])'),
 ('weight_item_count', 'sum(PRODUCT_WEIGHTS[p] for p in order.products)', 'len(order.products)'),
 ('weight_wrong_book',
  'sum(PRODUCT_WEIGHTS[p] for p in order.products)',
  'sum(PRODUCT_WEIGHTS[p] + (p == "book") for p in order.products)'),
 ('capacity_exact_rejected', 'weight + w > 10', 'weight + w >= 10'),
 ('capacity_eleven', 'weight + w > 10', 'weight + w > 11'),
 ('fragile_ignored', '(fragile and is_fragile)', 'False'),
 ('fragile_isolated', '(fragile and is_fragile)', '(fragile or is_fragile)'),
 ('fragile_not_reset', '            fragile = False', '            fragile = fragile'),
 ('order_reversed', 'for p in order.products:\n        w', 'for p in reversed(order.products):\n        w'),
 ('packing_duplicates_removed',
  'for p in order.products:\n        w',
  'for p in dict.fromkeys(order.products):\n        w'),
 ('packing_last_box_missing',
  '    if current:\n        boxes.append(tuple(current))',
  '    if False:\n        boxes.append(tuple(current))'),
 ('packing_empty_box',
  '    if current:\n        boxes.append(tuple(current))',
  '    if True:\n        boxes.append(tuple(current))'),
 ('shipping_box_fee_wrong', '5 * len(boxes)', '4 * len(boxes)'),
 ('shipping_weight_fee_wrong', '2 * total_weight', '3 * total_weight'),
 ('shipping_flat_box_fee', '5 * len(boxes)', '5 * bool(boxes)'),
 ('discount_strict', 'total_weight >= 20', 'total_weight > 20'),
 ('discount_too_early', 'total_weight >= 20', 'total_weight >= 19'),
 ('discount_wrong_rate', 'price *= 0.9', 'price *= 0.8'),
 ('discount_weight_only', 'price *= 0.9', 'price -= 0.1 * 2 * total_weight')]

HIDDEN_METADATA = [('Weight', 'Empty order'),
 ('Weight', 'Single book'),
 ('Weight', 'Single chair'),
 ('Weight', 'All six products'),
 ('Weight', 'Repeated laptop'),
 ('Weight', 'Mixed repeats'),
 ('Weight', 'Different equal weights'),
 ('Weight', 'Larger order'),
 ('Capacity', 'Empty order'),
 ('Capacity', 'Single item'),
 ('Capacity', 'Exact 10 kg'),
 ('Capacity', '11 kg split'),
 ('Capacity', 'Repeated heavy products'),
 ('Capacity', 'Never revisit closed boxes'),
 ('Capacity', 'Keep product order'),
 ('Capacity', 'Multiple exact boxes'),
 ('Fragile', 'Two light fragile products'),
 ('Fragile', 'Fragile with normal items'),
 ('Fragile', 'Split despite spare capacity'),
 ('Fragile', 'Fragile at exact weight'),
 ('Fragile', 'Reset after capacity split'),
 ('Fragile', 'Reset after fragile split'),
 ('Fragile', 'Repeated normal items allowed'),
 ('Fragile', 'No backfilling after fragile split'),
 ('Shipping', 'Empty order'),
 ('Shipping', 'One light item'),
 ('Shipping', 'Full box'),
 ('Shipping', 'Two boxes 11 kg'),
 ('Shipping', '19 kg no discount'),
 ('Shipping', '20 kg discount'),
 ('Shipping', '21 kg three boxes'),
 ('Shipping', '25 kg three boxes'),
 ('Shipping', 'Three boxes light fragile'),
 ('Shipping', 'Four heavy boxes'),
 ('Shipping', 'Two 5 kg fragile items'),
 ('Shipping', 'Large order discount'),
 ('Integration', 'Empty order'),
 ('Integration', 'Capacity and order'),
 ('Integration', 'Fragile and discount'),
 ('Integration', 'Repeated light fragile')]

def hidden_checks(m):
    def order(items): return m.Order('Hidden', tuple(items))
    def weight(items): return m.calculate_weight(order(items))
    def pack(items):
        result = m.pack_boxes(order(items))
        if not isinstance(result, (tuple, list)) or not all(isinstance(b, (tuple, list)) for b in result):
            raise TypeError('Expected nested product sequences')
        return tuple(tuple(b) for b in result)
    def shipping(total, boxes):
        value = m.calculate_shipping(total, boxes)
        if type(value) not in (int, float) or not math.isfinite(value):
            raise TypeError('Expected a finite numeric shipping cost')
        return round(float(value), 9)
    def integration(items):
        from testing import run_case
        return run_case({'order': {'name': 'Hidden', 'products': items}}, m)
    checks = [
        (lambda: weight(()), 0),
        (lambda: weight(('book',)), 1),
        (lambda: weight(('chair',)), 8),
        (lambda: weight(('book', 'laptop', 'monitor', 'chair', 'printer', 'phone')), 24),
        (lambda: weight(('laptop', 'laptop', 'laptop')), 9),
        (lambda: weight(('printer', 'book', 'printer', 'book')), 14),
        (lambda: weight(('phone', 'book')), 2),
        (lambda: weight(('chair', 'chair', 'chair', 'chair', 'chair', 'chair')), 48),
        (lambda: pack(()), ()),
        (lambda: pack(('chair',)), (('chair',),)),
        (lambda: pack(('chair', 'book', 'book')), (('chair', 'book', 'book'),)),
        (lambda: pack(('chair', 'laptop')), (('chair',), ('laptop',))),
        (lambda: pack(('printer', 'printer', 'printer')), (('printer',), ('printer',), ('printer',))),
        (lambda: pack(('chair', 'printer', 'book', 'book')), (('chair',), ('printer', 'book', 'book'))),
        (lambda: pack(('printer', 'book', 'chair')), (('printer', 'book'), ('chair',))),
        (lambda: pack(('chair', 'book', 'book', 'printer', 'book', 'book', 'book', 'book')), (('chair', 'book', 'book'), ('printer', 'book', 'book', 'book', 'book'))),
        (lambda: pack(('phone', 'phone')), (('phone',), ('phone',))),
        (lambda: pack(('book', 'laptop', 'printer')), (('book', 'laptop', 'printer'),)),
        (lambda: pack(('laptop', 'book', 'monitor', 'phone')), (('laptop', 'book'), ('monitor',), ('phone',))),
        (lambda: pack(('monitor', 'book', 'book', 'book', 'book', 'book')), (('monitor', 'book', 'book', 'book', 'book', 'book'),)),
        (lambda: pack(('laptop', 'chair', 'phone')), (('laptop',), ('chair', 'phone'))),
        (lambda: pack(('phone', 'laptop', 'book', 'printer')), (('phone',), ('laptop', 'book', 'printer'))),
        (lambda: pack(('book', 'book', 'book', 'phone', 'book')), (('book', 'book', 'book', 'phone', 'book'),)),
        (lambda: pack(('laptop', 'phone', 'printer', 'book')), (('laptop',), ('phone', 'printer', 'book'))),
        (lambda: shipping(0, ()), 0.0),
        (lambda: shipping(1, (('book',),)), 7.0),
        (lambda: shipping(10, (('chair', 'book', 'book'),)), 25.0),
        (lambda: shipping(11, (('chair',), ('laptop',))), 32.0),
        (lambda: shipping(19, (('chair', 'book', 'book'), ('chair', 'book'))), 48.0),
        (lambda: shipping(20, (('chair', 'book', 'book'), ('chair', 'book', 'book'))), 45.0),
        (lambda: shipping(21, (('chair', 'book', 'book'), ('chair', 'book', 'book'), ('book',))), 51.3),
        (lambda: shipping(25, (('chair', 'book', 'book'), ('chair', 'book', 'book'), ('monitor',))), 58.5),
        (lambda: shipping(3, (('phone',), ('phone',), ('phone',))), 21.0),
        (lambda: shipping(32, (('chair',), ('chair',), ('chair',), ('chair',))), 75.6),
        (lambda: shipping(10, (('monitor',), ('monitor',))), 30.0),
        (lambda: shipping(50, (('chair', 'book', 'book'), ('chair', 'book', 'book'), ('chair', 'book', 'book'), ('chair', 'book', 'book'), ('chair', 'book', 'book'))), 112.5),
        (lambda: integration(()), {'weight': 0, 'boxes': [], 'shipping': 0.0}),
        (lambda: integration(('monitor', 'book', 'chair', 'book')), {'weight': 15, 'boxes': [['monitor', 'book'], ['chair', 'book']], 'shipping': 40.0}),
        (lambda: integration(('laptop', 'monitor', 'chair', 'printer')), {'weight': 22, 'boxes': [['laptop'], ['monitor'], ['chair'], ['printer']], 'shipping': 57.6}),
        (lambda: integration(('phone', 'book', 'phone', 'book')), {'weight': 4, 'boxes': [['phone', 'book'], ['phone', 'book']], 'shipping': 18.0}),
    ]
    assert len(checks) == len(HIDDEN_METADATA) == 40
    records = []
    for i, ((operation, expected), (category, name)) in enumerate(zip(checks, HIDDEN_METADATA), 1):
        record = {'id': f'T{i:02d}', 'category': category, 'name': name,
                  'expected': repr(expected), 'actual': None, 'error': None}
        try:
            actual = operation()
            record['actual'] = repr(actual)[:2000]
            record['passed'] = type(actual) is type(expected) and actual == expected
        except Exception as exc:
            record['passed'] = False
            record['error'] = f'{type(exc).__name__}: {exc}'[:2000]
        records.append(record)
    return records


class Capture(unittest.TestResult):
    def __init__(self):
        super().__init__(); self.results={}; self.details={}
    def addSuccess(self,test): super().addSuccess(test); self.results[test.id()]='pass'
    def addFailure(self,test,err): super().addFailure(test,err); self.results[test.id()]='fail'; self.details[test.id()]=self._exc_info_to_string(err,test)[-4000:]
    def addError(self,test,err): super().addError(test,err); self.results[test.id()]='error'; self.details[test.id()]=self._exc_info_to_string(err,test)[-4000:]
    def addSkip(self,test,reason): super().addSkip(test,reason); self.results[test.id()]='skip'
    def addExpectedFailure(self,test,err): super().addExpectedFailure(test,err); self.results[test.id()]='skip'
    def addUnexpectedSuccess(self,test): super().addUnexpectedSuccess(test); self.results[test.id()]='fail'
    def addSubTest(self,test,subtest,err):
        super().addSubTest(test,subtest,err)
        if err is not None:
            self.results[test.id()]='fail'
            self.details[test.id()]=self._exc_info_to_string(err,test)[-4000:]


def worker(mode):
    sys.path.insert(0,str(Path.cwd()))
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            if mode=='hidden':
                import solution
                output={'checks':hidden_checks(solution)}
            else:
                if mode=='ui':
                    from testing import json_suite
                    suite=json_suite()
                else:
                    import test_solution
                    suite=unittest.defaultTestLoader.loadTestsFromModule(test_solution)
                report=Capture(); suite.run(report)
                output={'tests':report.results,'count':report.testsRun,'details':report.details}
    except BaseException as e:
        output={'error':f'{type(e).__name__}: {e}'}
    print(json.dumps(output))


def invoke(folder, mode):
    try:
        proc=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--worker',mode],cwd=folder,
            capture_output=True,text=True,timeout=12,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
        if proc.returncode: return {'error':'Python process failed'}
        return json.loads(proc.stdout)
    except subprocess.TimeoutExpired: return {'error':'Execution timed out'}
    except Exception as e: return {'error':str(e)}


def mutant_source(old,new):
    assert REFERENCE.count(old)==1, f'Mutation must match exactly once: {old}'
    return REFERENCE.replace(old,new,1)


def evaluate(folder):
    mode = 'ui' if folder.name == '2A' else 'manual'
    test_file = 'my_tests.json' if mode == 'ui' else 'test_solution.py'
    required = ['solution.py', 'testing.py', test_file]
    missing = [f for f in required if not (folder/f).is_file()]
    if missing:
        raise SystemExit('Missing files: ' + ', '.join(missing))
    # Snapshot included in the local report and, if enabled, the submitted report.
    snapshot = {f: (folder/f).read_text(encoding='utf-8') for f in ('solution.py', test_file)}
    with tempfile.TemporaryDirectory(prefix='warehouse_eval_') as tmp:
        work = Path(tmp)
        for f in required:
            shutil.copyfile(folder/f, work/f)
        actual = invoke(work, 'hidden')
        participant = invoke(work, mode)
        (work/'solution.py').write_text(REFERENCE, encoding='utf-8')
        baseline = invoke(work, mode)
        valid = {name for name, status in baseline.get('tests', {}).items() if status == 'pass'}
        mutations = []
        for i, (name, old, new) in enumerate(MUTATIONS, 1):
            record = {'id': f'M{i:02d}', 'name': name, 'status': 'MISSED', 'detected_by': []}
            if 'error' in baseline:
                record.update(status='UNSCORED', error=baseline['error'])
            elif valid:
                (work/'solution.py').write_text(mutant_source(old, new), encoding='utf-8')
                report = invoke(work, mode)
                if 'error' in report or any(n not in report.get('tests', {}) for n in valid):
                    record.update(status='UNSCORED', error=report.get('error', 'Missing test results'))
                else:
                    hits = sorted(n for n in valid if report['tests'][n] in ('fail', 'error'))
                    if hits:
                        record.update(status='DETECTED', detected_by=hits)
            mutations.append(record)
        checks = actual.get('checks', [])
        categories = {}
        for check in checks:
            cat = categories.setdefault(check['category'], {'passed': 0, 'total': 0})
            cat['total'] += 1
            cat['passed'] += int(check['passed'])
        return {
            'version': 'V7', 'task': 'warehouse',
            'group': '2A' if mode == 'ui' else '2B',
            'timestamp_utc': datetime.now(timezone.utc).isoformat(),
            'hidden': {'passed': sum(c['passed'] for c in checks) if 'error' not in actual else None,
                       'total': 40, 'categories': categories, **actual},
            'participant_tests': {'created': baseline.get('count'),
                                  'valid': len(valid) if 'error' not in baseline else None,
                                  'on_own_solution': participant, 'on_reference': baseline},
            'mutations': {'detected': sum(m['status']=='DETECTED' for m in mutations) if 'error' not in baseline else None,
                          'unscored': sum(m['status']=='UNSCORED' for m in mutations),
                          'total': 20, 'checks': mutations},
            'snapshot': snapshot,
        }


def resolve_group(target):
    cwd = Path.cwd()
    root = Path(__file__).resolve().parent
    if target:
        candidates = [cwd/target, root/target, root.parent/target]
    else:
        candidates = [cwd, root, root.parent]
    for folder in candidates:
        if folder.name in ('2A', '2B') and (folder/'solution.py').is_file() and (folder/'testing.py').is_file():
            return folder.resolve()
    if not target:
        groups = list(dict.fromkeys((base/group).resolve() for base in candidates
                                    for group in ('2A','2B') if (base/group/'solution.py').is_file()))
        if len(groups) == 1:
            return groups[0]
    raise SystemExit('Select a group: python research/finish2.py 2A (or 2B), or run from your group folder.')


def print_report(report, details=False):
    h, p, m = report['hidden'], report['participant_tests'], report['mutations']
    print('\n' + '='*72)
    print(f"WAREHOUSE EXPERIMENT | {report['group']} | Evaluator {report['version']}")
    print(f"ID: {report['participant_id'] or 'not entered'} | Time: {str(report['minutes'])+' min' if report['minutes'] is not None else 'record separately'}")
    print(f"Hidden tests : {h['passed']}/40 ({h['passed']/40:.0%})" if h['passed'] is not None else 'Hidden tests : NOT SCORED - '+h['error'])
    print(f"Own tests    : {p['created']} created | {p['valid']} valid on reference" if p['valid'] is not None else 'Own tests    : NOT SCORED - '+p['on_reference']['error'])
    own = p['on_own_solution']
    if 'error' not in own:
        print(f"Own solution : {sum(v=='pass' for v in own['tests'].values())}/{own['count']} own tests passed")
    else:
        print('Own solution : NOT SCORED - '+own['error'])
    if m['detected'] is None:
        print('Mutations    : NOT SCORED')
    elif m['unscored']:
        print(f"Mutations    : at least {m['detected']}/20 | {m['unscored']} unscored")
    else:
        print(f"Mutations    : {m['detected']}/20 ({m['detected']/20:.0%})")
    print('-'*72)
    print('HIDDEN CHECKS  (+ pass, - fail)')
    for category, values in h['categories'].items():
        checks = [c for c in h['checks'] if c['category']==category]
        marks = ' '.join('+' if c['passed'] else '-' for c in checks)
        print(f"{category:20} {values['passed']:2}/{values['total']:<2} {checks[0]['id']}-{checks[-1]['id']}: {marks}")
    if h.get('checks'):
        failed = [c['id'] for c in h['checks'] if not c['passed']]
        print('Failed IDs: ' + (', '.join(failed) if failed else 'none'))
    print('-'*72)
    print('MUTATIONS  (+ detected, - missed, ? unscored)')
    symbols = {'DETECTED': '+', 'MISSED': '-', 'UNSCORED': '?'}
    for i in range(0,20,10):
        print('  '.join(c['id']+symbols[c['status']] for c in m['checks'][i:i+10]))
    print('-'*72)
    print('OWN TESTS  (reference / own solution)')
    ref = p['on_reference'].get('tests', {})
    own_tests = own.get('tests', {})
    statuses = {'pass': '+', 'fail': '-', 'error': 'E', 'skip': 'S'}
    names = sorted(set(ref) | set(own_tests))
    if not names:
        print('No test results available.' if 'error' in p['on_reference'] or 'error' in own else 'No tests created.')
    for i in range(0,len(names),8):
        print('  '.join(f"P{j+1:02d}:{statuses.get(ref.get(n),'?')}/{statuses.get(own_tests.get(n),'?')}" for j,n in enumerate(names[i:i+8],i)))
    print('Legend: + pass, - fail, E error, S skipped, ? unavailable')
    if m['detected']:
        print('Detected mutation IDs: ' + ', '.join(c['id'] for c in m['checks'] if c['status']=='DETECTED'))
    print('Local report: results.json')
    print('='*72)
    if details:
        print('\nFAILED HIDDEN CHECKS')
        for c in h.get('checks', []):
            if not c['passed']:
                print(f"{c['id']} {c['name']}: expected {c['expected']}; actual {c['error'] or c['actual']}")
        print('\nMUTATION DETAILS')
        for c in m['checks']:
            print(f"{c['id']} {c['name']}: {c['status']}" + (f" | by {', '.join(c['detected_by'])}" if c['detected_by'] else ''))
        print('\nOWN TEST IDENTIFIERS')
        for i,n in enumerate(names,1):
            print(f"P{i:02d} {n}: reference={ref.get(n,'?')}; own={own_tests.get(n,'?')}")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Never forward a password or report to a redirected URL."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def configured_url():
    try:
        u = urllib.parse.urlsplit(RESULTS_URL)
        return (
            u.scheme == 'https' and bool(u.hostname)
            and u.hostname != 'your-project.supabase.co'
            and not u.username and not u.password
            and not u.query and not u.fragment
            and u.path == '/functions/v1/submit-results'
        )
    except ValueError:
        return False


def valid_id(value):
    return isinstance(value, str) and re.fullmatch(r'[A-Z0-9_-]{1,30}', value) is not None


def submit_report(report):
    """Return (success, message). Never store or print the shared password."""
    if not configured_url():
        return False, 'Set RESULTS_URL in finish2.py first.'
    if not valid_id(report.get('participant_id')):
        return False, 'Missing or invalid participant ID.'
    print('Submission includes scores, test details, solution and own tests.')
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', getpass.GetPassWarning)
            password = getpass.getpass('Experiment password: ')
    except (EOFError, KeyboardInterrupt, OSError, getpass.GetPassWarning):
        return False, 'Password entry cancelled or hidden input unavailable.'
    if not password:
        return False, 'No password entered.'
    try:
        data = json.dumps({'password': password, 'report': report},
                          ensure_ascii=False, allow_nan=False).encode('utf-8')
        if len(data) > 1000000:
            return False, 'Report exceeds server limit (1 MB).'
        request = urllib.request.Request(
            RESULTS_URL, data=data,
            headers={'Content-Type': 'application/json', 'Accept': 'application/json'},
            method='POST'
        )
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=20) as response:
            result = json.loads(response.read(65536).decode('utf-8'))
            if response.status == 200 and isinstance(result, dict) and result.get('success') is True:
                return True, 'Results successfully submitted to Supabase.'
            return False, 'Server did not confirm the submission.'
    except urllib.error.HTTPError as exc:
        messages = {
            400: 'Server rejected the report format or values.',
            401: 'Unauthorized. Check the Edge Function JWT setting.',
            403: 'Invalid experiment password.',
            404: 'Edge Function not found. Check RESULTS_URL.',
            409: 'A report already exists for this participant and task. Ask the instructor to verify it.',
            413: 'Report too large.',
            429: 'Too many requests. Try again later.',
            500: 'Server/database error. Ask the instructor.'
        }
        return False, messages.get(exc.code, f'HTTP {exc.code}: submission not confirmed.')
    except (urllib.error.URLError, TimeoutError, OSError):
        return False, 'Connection failed or timed out. Submission not confirmed.'
    except (ValueError, TypeError):
        return False, 'Invalid report or server response.'


def main():
    parser = argparse.ArgumentParser(description='Instructor-only warehouse evaluator with optional Supabase submission')
    parser.add_argument('group', nargs='?', choices=['2A','2B'])
    parser.add_argument('--participant', help='Anonymous participant ID')
    parser.add_argument('--minutes', type=float, help='Measured completion time in minutes')
    parser.add_argument('--details', action='store_true', help='Print additional test details')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--local-only', action='store_true', help='Evaluate and save locally without upload')
    modes.add_argument('--retry-upload', action='store_true', help='Submit existing results.json without evaluating again')
    args = parser.parse_args()
    folder = resolve_group(args.group)
    path = folder/'results.json'
    if args.minutes is not None and (not math.isfinite(args.minutes) or not 0 <= args.minutes <= 1440):
        parser.error('--minutes must be between 0 and 1440')
    if args.retry_upload:
        if args.participant is not None or args.minutes is not None:
            parser.error('--retry-upload uses the original participant ID and time')
        try:
            report = json.loads(path.read_text(encoding='utf-8'))
            if not isinstance(report, dict) or report.get('group') != folder.name or report.get('task') != 'warehouse':
                raise ValueError('Wrong report group')
        except (OSError, ValueError):
            raise SystemExit('Cannot read the existing group results.json.')
        print(f'Using existing report: {path}')
    else:
        participant = args.participant
        if participant is None and not args.local_only and configured_url():
            try:
                participant = input('Anonymous participant ID (e.g. A01): ').strip()
            except (EOFError, KeyboardInterrupt):
                raise SystemExit('Participant ID entry cancelled.')
        if participant is not None:
            participant = participant.strip().upper()
            if not valid_id(participant):
                parser.error('Participant ID must contain 1-30 letters, digits, underscores or hyphens')
        report = evaluate(folder)
        report.update(participant_id=participant, minutes=args.minutes)
        # Stable mapping between console IDs and original unittest identifiers.
        tests = report['participant_tests']
        names = sorted(set(tests['on_reference'].get('tests', {})) | set(tests['on_own_solution'].get('tests', {})))
        tests['identifiers'] = {f'P{i:02d}': name for i, name in enumerate(names,1)}
        path.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False), encoding='utf-8')
        print_report(report,args.details)
        print(f'Saved locally: {path}')
    if args.local_only:
        print('[LOCAL ONLY] No upload attempted.')
    else:
        ok, message = submit_report(report)
        print(('[OK] ' if ok else '[NOT CONFIRMED] ') + message)
        if not ok:
            print('Local report preserved. After instructor approval, use --retry-upload.')
            print('Show results to the instructor. Do not edit your submission.')
            return 1
    print('Show results to the instructor. Do not edit your submission.')
    return 0


if __name__ == '__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--worker':
        worker(sys.argv[2])
    else:
        sys.exit(main())
