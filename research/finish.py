"""Instructor-only evaluator. Release to participants AFTER they stop editing.
Run from the participant folder: python finish.py
No third-party packages required. Executes local Python code, not a security sandbox.
"""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REFERENCE = '''from dataclasses import dataclass
@dataclass(frozen=True)
class Customer:
    name: str
    age: int
    arrival_minute: int
    shopping_list: tuple[str, ...]
@dataclass(frozen=True)
class Checkout:
    number: int
    kind: str
    is_open: bool
    queue: tuple[int, ...]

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

def eligible_checkouts(customer, basket, checkouts):
    if not basket:
        return ()
    result = []
    for q in checkouts:
        if not q.is_open:
            continue
        if q.kind == 'regular':
            result.append(q)
        elif q.kind == 'express' and len(basket) <= 3 and 'wine' not in basket:
            result.append(q)
        elif q.kind == 'priority' and customer.age >= 65:
            result.append(q)
    return tuple(result)

def choose_checkout(checkouts):
    if not checkouts:
        return None
    return min(checkouts, key=lambda q: (sum(q.queue), q.number)).number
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
    ('wine_age_strict', 'customer.age < 18:', 'customer.age <= 18:'),
    ('promo_age_ignored', 'customer.age < 65 or promo >= 2', 'promo >= 2'),
    ('promo_limit_three', 'promo >= 2', 'promo >= 3'),
    ('promo_limit_one', 'promo >= 2', 'promo >= 1'),
    ('empty_basket_allowed', 'if not basket:\n        return ()', 'if False:\n        return ()'),
    ('closed_checkout_allowed', 'if not q.is_open:', 'if False:'),
    ('express_four_items', 'len(basket) <= 3', 'len(basket) <= 4'),
    ('express_wine_allowed', " and 'wine' not in basket", ''),
    ('priority_age_ignored', "q.kind == 'priority' and customer.age >= 65", "q.kind == 'priority'"),
    ('queue_people_not_items', 'sum(q.queue)', 'len(q.queue)'),
    ('ties_input_order', '(sum(q.queue), q.number)', 'sum(q.queue)'),
    ('first_checkout', 'min(checkouts, key=lambda q: (sum(q.queue), q.number)).number', 'checkouts[0].number'),
]
PRODUCTS = ('promo_milk', 'bread', 'milk', 'wine', 'apple', 'water')


def hidden_checks(m):
    C, Q = m.Customer, m.Checkout
    def c(age, minute=900, items=()): return C('Hidden', age, minute, tuple(items))
    def q(n, kind='regular', opened=True, queue=()): return Q(n, kind, opened, tuple(queue))
    def entry(age, minute): return m.can_enter(c(age, minute))
    def basket(age, items, available=PRODUCTS): return tuple(m.build_basket(c(age, items=items), tuple(available)))
    def elig(age, items, qs):
        options = m.eligible_checkouts(c(age), tuple(items), tuple(qs))
        if any(not any(o is a for a in qs) for o in options):
            raise AssertionError('Expected original checkout objects')
        return sorted(o.number for o in options)
    def choose(qs): return m.choose_checkout(tuple(qs))
    base = (q(1), q(2, 'express'), q(3, 'priority'))
    def integration(age, minute, items, available, qs):
        from testing import run_case
        return run_case({'customer': {'name':'Hidden', 'age':age, 'arrival_minute':minute, 'shopping_list':items},
                         'available_products':available,
                         'checkouts':[{'number':v.number,'kind':v.kind,'is_open':v.is_open,'queue':v.queue} for v in qs]}, m)
    def result(entry, basket, eligible, checkout):
        return dict(entry=entry,basket=list(basket),eligible=eligible,checkout=checkout)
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
        # 8 eligibility checks
        (lambda: elig(70,[],base), []),
        (lambda: elig(30,['bread'],(q(1,opened=False),q(2,'express'),q(3,'priority'))), [2]),
        (lambda: elig(64,['milk','bread','apple'],base), [1,2]),
        (lambda: elig(20,['milk']*4,base), [1]),
        (lambda: elig(30,['wine'],base), [1]),
        (lambda: elig(65,['milk'],base), [1,2,3]),
        (lambda: elig(80,['wine'],(q(1,opened=False),q(2,'express'),q(3,'priority',False))), []),
        (lambda: elig(64,['apple'],(q(3,'priority'),)), []),
        # 6 queue checks
        (lambda: choose([]), None),
        (lambda: choose([q(3,queue=(9,))]), 3),
        (lambda: choose([q(1,queue=(8,)),q(2,queue=(2,2))]), 2),
        (lambda: choose([q(3,queue=(1,3)),q(1,queue=(4,))]), 1),
        (lambda: choose([q(2,queue=(1,)),q(1,queue=())]), 1),
        (lambda: choose([q(9,queue=(2,2)),q(4,queue=(1,1,1,1))]), 4),
        # 4 integration checks
        (lambda: integration(64,750,['apple'],PRODUCTS,base), result(False,[],[],None)),
        (lambda: integration(17,719,['wine','milk','promo_milk','water'],['wine','milk','promo_milk'],(q(1,queue=(8,)),q(2,'express',queue=(2,)),q(3,'priority'))), result(True,['milk'],[1,2],2)),
        (lambda: integration(65,720,['promo_milk','promo_milk','promo_milk','milk'],PRODUCTS,(q(3,'priority',queue=(5,)),q(2,'express',queue=()),q(1,queue=(3,)))), result(True,['promo_milk','promo_milk','milk'],[1,2,3],2)),
        (lambda: integration(18,840,['wine','apple'],PRODUCTS,(q(1,opened=False),q(2,'express'),q(3,'priority'))), result(True,['wine','apple'],[],None)),
    ]
    scores=[]
    for operation, expected in checks:
        try:
            actual=operation()
            scores.append(type(actual) is type(expected) and actual == expected)
        except Exception:
            scores.append(False)
    return scores


class Capture(unittest.TestResult):
    def __init__(self):
        super().__init__(); self.results={}
    def addSuccess(self,test): super().addSuccess(test); self.results[test.id()]='pass'
    def addFailure(self,test,err): super().addFailure(test,err); self.results[test.id()]='fail'
    def addError(self,test,err): super().addError(test,err); self.results[test.id()]='error'
    def addSkip(self,test,reason): super().addSkip(test,reason); self.results[test.id()]='skip'
    def addExpectedFailure(self,test,err): super().addExpectedFailure(test,err); self.results[test.id()]='skip'
    def addUnexpectedSuccess(self,test): super().addUnexpectedSuccess(test); self.results[test.id()]='fail'
    def addSubTest(self,test,subtest,err):
        super().addSubTest(test,subtest,err)
        if err is not None: self.results[test.id()]='fail'


def worker(mode):
    sys.path.insert(0,str(Path.cwd()))
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            if mode=='hidden':
                import solution
                output={'scores':hidden_checks(solution)}
            else:
                if mode=='ui':
                    from testing import json_suite
                    suite=json_suite()
                else:
                    import test_solution
                    suite=unittest.defaultTestLoader.loadTestsFromModule(test_solution)
                report=Capture(); suite.run(report)
                output={'tests':report.results,'count':report.testsRun}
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
    mode='ui' if (folder/'my_tests.json').exists() else 'manual'
    required=['solution.py','testing.py','my_tests.json' if mode=='ui' else 'test_solution.py']
    missing=[f for f in required if not (folder/f).is_file()]
    if missing: raise SystemExit('Missing files: '+', '.join(missing))
    with tempfile.TemporaryDirectory(prefix='checkout_eval_') as tmp:
        work=Path(tmp)
        for f in required: shutil.copyfile(folder/f,work/f)
        actual=invoke(work,'hidden')
        (work/'solution.py').write_text(REFERENCE,encoding='utf-8')
        baseline=invoke(work,mode)
        valid={name for name,status in baseline.get('tests',{}).items() if status=='pass'}
        detected=0; unknown=0
        if 'error' not in baseline:
            for _,old,new in MUTATIONS:
                if not valid: break
                (work/'solution.py').write_text(mutant_source(old,new),encoding='utf-8')
                report=invoke(work,mode)
                if 'error' in report or any(name not in report.get('tests',{}) for name in valid):
                    unknown+=1
                elif any(report['tests'][name] in ('fail','error') for name in valid):
                    detected+=1
        return actual,baseline,detected,unknown,mode


def main():
    folder=Path.cwd()
    actual,baseline,detected,unknown,mode=evaluate(folder)
    print('\n========== EXPERIMENT RESULTS ==========')
    print('Group:', '1A (Visual UI)' if mode=='ui' else '1B (Python)')
    if 'error' in actual:
        print('Hidden tests: NOT SCORED ('+actual['error']+')')
    else:
        count=sum(actual['scores']); print(f'Hidden tests: {count}/40 ({count/40:.0%})')
    if 'error' in baseline:
        print('Created/valid tests: NOT SCORED ('+baseline['error']+')')
        print('Detected mutations: NOT SCORED')
    else:
        valid=sum(v=='pass' for v in baseline['tests'].values())
        print('Created tests:',baseline['count'])
        print('Valid tests:',valid)
        if unknown:
            print(f'Detected mutations: at least {detected}/20; {unknown} could not be evaluated')
        else:
            print(f'Detected mutations: {detected}/20 ({detected/20:.0%})')
    print('========================================')
    print('Show these results to the instructor. Do not edit your submission.')


if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--worker': worker(sys.argv[2])
    else: main()
