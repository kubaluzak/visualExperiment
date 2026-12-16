"""Instructor-only evaluator. Release to participants AFTER they stop editing.
Run from a group folder: python ../finish.py
Or from the repository root: python finish.py 1A (or 1B).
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
class Customer:
    name: str
    age: int
    arrival_minute: int
    shopping_list: tuple[str, ...]


def can_enter(customer):
    return not (720 <= customer.arrival_minute < 840) or customer.age >= 65

def build_basket(customer, available_products):
    basket = []
    promo = 0
    for product in customer.shopping_list:
        if product not in available_products:
            continue
        if product == 'wine' and customer.age < 18:
            continue
        if product == 'promo_milk':
            if customer.age < 65 or promo >= 2:
                continue
            promo += 1
        basket.append(product)
    return tuple(basket)

def choose_checkout(customer, basket):
    if not basket:
        return None
    if customer.age >= 65:
        return 3
    if customer.age < 18:
        return 1
    return 2
'''

# Each mutation changes exactly one behavior. No solutions are shown by the normal output.
MUTATIONS = [
    ('start_exclusive', '720 <= customer.arrival_minute', '720 < customer.arrival_minute'),
    ('end_inclusive', 'customer.arrival_minute < 840', 'customer.arrival_minute <= 840'),
    ('senior_entry_strict', 'or customer.age >= 65', 'or customer.age > 65'),
    ('age_ignored_entry', 'return not (720 <= customer.arrival_minute < 840) or customer.age >= 65', 'return True'),
    ('stock_ignored', 'if product not in available_products:', 'if False:'),
    ('order_changed', 'return tuple(basket)', 'return tuple(sorted(basket))'),
    ('duplicates_removed', 'return tuple(basket)', 'return tuple(dict.fromkeys(basket))'),
    ('wine_unrestricted', "if product == 'wine' and customer.age < 18:", 'if False:'),
    ('wine_age_strict', "if product == 'wine' and customer.age < 18:", "if product == 'wine' and customer.age <= 18:"),
    ('promo_age_ignored', 'customer.age < 65 or promo >= 2', 'promo >= 2'),
    ('promo_limit_three', 'promo >= 2', 'promo >= 3'),
    ('promo_limit_one', 'promo >= 2', 'promo >= 1'),
    ('empty_basket_allowed', 'if not basket:\n        return None', 'if False:\n        return None'),
    ('senior_wrong_checkout', 'return 3', 'return 2'),
    ('senior_age_strict', 'if customer.age >= 65:', 'if customer.age > 65:'),
    ('child_age_inclusive', 'if customer.age < 18:', 'if customer.age <= 18:'),
    ('child_wrong_checkout', 'return 1', 'return 2'),
    ('adult_wrong_checkout', 'return 2', 'return 1'),
    ('child_age_too_low', 'if customer.age < 18:', 'if customer.age < 17:'),
    ('senior_age_too_low', 'if customer.age >= 65:', 'if customer.age >= 64:'),
]
PRODUCTS = ('promo_milk', 'bread', 'milk', 'wine', 'apple', 'water')

HIDDEN_METADATA = [
    ('Entry', '12:00 age 64 denied'),
    ('Entry', '12:00 age 65 allowed'),
    ('Entry', '11:59 before restriction'),
    ('Entry', '13:59 age 64 denied'),
    ('Entry', '14:00 restriction ends'),
    ('Entry', '13:00 senior allowed'),
    ('Availability/order', 'Only available item kept'),
    ('Availability/order', 'No available products'),
    ('Availability/order', 'Original product order'),
    ('Availability/order', 'Repeated products retained'),
    ('Availability/order', 'Empty shopping list'),
    ('Wine', 'Age 17 wine skipped'),
    ('Wine', 'Age 18 wine allowed'),
    ('Wine', 'Adult repeated wine'),
    ('Wine', 'Unavailable wine skipped'),
    ('Wine', 'Age 0 wine skipped'),
    ('Promo milk', 'Age 64 promo skipped'),
    ('Promo milk', 'Age 65 promo allowed'),
    ('Promo milk', 'Maximum two promo units'),
    ('Promo milk', 'Promo limit with mixed items'),
    ('Promo milk', 'Unavailable promo skipped'),
    ('Promo milk', 'Regular milk unrestricted'),
    ('Checkout', 'Age 0 checkout 1'),
    ('Checkout', 'Age 10 checkout 1'),
    ('Checkout', 'Age 17 checkout 1'),
    ('Checkout', 'Age 18 checkout 2'),
    ('Checkout', 'Age 30 checkout 2'),
    ('Checkout', 'Age 64 checkout 2'),
    ('Checkout', 'Age 65 checkout 3'),
    ('Checkout', 'Age 120 checkout 3'),
    ('Checkout', 'Empty basket age 17'),
    ('Checkout', 'Empty basket age 18'),
    ('Checkout', 'Empty basket age 65'),
    ('Checkout', 'Child multiple items'),
    ('Checkout', 'Adult multiple items'),
    ('Checkout', 'Senior mixed basket'),
    ('Integration', 'Denied entry stops shopping'),
    ('Integration', 'Mixed restrictions and stock'),
    ('Integration', 'Senior entry and promo limit'),
    ('Integration', 'Allowed entry with empty basket'),
]


def hidden_checks(m):
    C = m.Customer
    def c(age, minute=900, items=()): return C('Hidden', age, minute, tuple(items))
    def entry(age, minute): return m.can_enter(c(age, minute))
    def basket(age, items, available=PRODUCTS): return tuple(m.build_basket(c(age, items=items), tuple(available)))
    def choose(age, items): return m.choose_checkout(c(age), tuple(items))
    def integration(age, minute, items, available):
        from testing import run_case
        return run_case({'customer': {'name':'Hidden', 'age':age, 'arrival_minute':minute, 'shopping_list':items},
                         'available_products':available}, m)
    def result(entry, basket, checkout):
        return dict(entry=entry,basket=list(basket),checkout=checkout)
    checks = [
        # 6 entry checks
        (lambda: entry(64,720), False),
        (lambda: entry(65,720), True),
        (lambda: entry(20,719), True),
        (lambda: entry(64,839), False),
        (lambda: entry(18,840), True),
        (lambda: entry(80,780), True),
        # 5 availability / order checks
        (lambda: basket(30,['bread','apple','milk'],['apple']), ('apple',)),
        (lambda: basket(30,['water','milk','bread'],[]), ()),
        (lambda: basket(30,['water','bread','apple']), ('water','bread','apple')),
        (lambda: basket(30,['milk','milk','bread','milk']), ('milk','milk','bread','milk')),
        (lambda: basket(30,[]), ()),
        # 5 wine checks
        (lambda: basket(17,['wine','bread','wine']), ('bread',)),
        (lambda: basket(18,['wine']), ('wine',)),
        (lambda: basket(45,['milk','wine','wine']), ('milk','wine','wine')),
        (lambda: basket(65,['wine','apple'],['apple']), ('apple',)),
        (lambda: basket(0,['wine']), ()),
        # 6 promotional milk checks
        (lambda: basket(64,['promo_milk','milk']), ('milk',)),
        (lambda: basket(65,['promo_milk']), ('promo_milk',)),
        (lambda: basket(70,['promo_milk','promo_milk','promo_milk']), ('promo_milk','promo_milk')),
        (lambda: basket(66,['promo_milk','bread','promo_milk','milk','promo_milk']), ('promo_milk','bread','promo_milk','milk')),
        (lambda: basket(80,['promo_milk','milk','milk','milk'],['milk']), ('milk','milk','milk')),
        (lambda: basket(10,['milk','milk','milk','milk']), ('milk','milk','milk','milk')),
        # 14 checkout checks
        (lambda: choose(0,['bread']), 1),
        (lambda: choose(10,['milk']), 1),
        (lambda: choose(17,['apple']), 1),
        (lambda: choose(18,['wine']), 2),
        (lambda: choose(30,['bread']), 2),
        (lambda: choose(64,['milk']), 2),
        (lambda: choose(65,['milk']), 3),
        (lambda: choose(120,['wine']), 3),
        (lambda: choose(17,[]), None),
        (lambda: choose(18,[]), None),
        (lambda: choose(65,[]), None),
        (lambda: choose(17,['bread']*4), 1),
        (lambda: choose(30,['milk']*5), 2),
        (lambda: choose(70,['promo_milk','wine','bread']), 3),
        # 4 integration checks
        (lambda: integration(64,750,['apple'],PRODUCTS), result(False,[],None)),
        (lambda: integration(17,719,['wine','milk','promo_milk','water'],['wine','milk','promo_milk']), result(True,['milk'],1)),
        (lambda: integration(65,720,['promo_milk','promo_milk','promo_milk','milk'],PRODUCTS), result(True,['promo_milk','promo_milk','milk'],3)),
        (lambda: integration(18,840,['wine','apple'],[]), result(True,[],None)),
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
    mode = 'ui' if (folder/'my_tests.json').exists() else 'manual'
    test_file = 'my_tests.json' if mode == 'ui' else 'test_solution.py'
    required = ['solution.py', 'testing.py', test_file]
    missing = [f for f in required if not (folder/f).is_file()]
    if missing:
        raise SystemExit('Missing files: ' + ', '.join(missing))
    # Snapshot included in the local report and, if enabled, the submitted report.
    snapshot = {f: (folder/f).read_text(encoding='utf-8') for f in ('solution.py', test_file)}
    with tempfile.TemporaryDirectory(prefix='checkout_eval_') as tmp:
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
            'version': 'V7', 'task': 'supermarket',
            'group': '1A' if mode == 'ui' else '1B',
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
        if (folder/'solution.py').is_file() and (folder/'testing.py').is_file():
            return folder.resolve()
    if not target:
        groups = list(dict.fromkeys((base/group).resolve() for base in candidates
                                    for group in ('1A','1B') if (base/group/'solution.py').is_file()))
        if len(groups) == 1:
            return groups[0]
    raise SystemExit('Select a group: python finish.py 1A (or 1B), or run from your group folder.')


def print_report(report, details=False):
    h, p, m = report['hidden'], report['participant_tests'], report['mutations']
    print('\n' + '='*72)
    print(f"CHECKOUT EXPERIMENT | {report['group']} | Evaluator {report['version']}")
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
        return False, 'Set RESULTS_URL in finish.py first.'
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
    parser = argparse.ArgumentParser(description='Instructor-only checkout evaluator with optional Supabase submission')
    parser.add_argument('group', nargs='?', choices=['1A','1B'])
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
            if not isinstance(report, dict) or report.get('group') != ('1A' if (folder/'my_tests.json').exists() else '1B'):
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
