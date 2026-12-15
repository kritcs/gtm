from scripts.sprint_registry import clean, first, T, STOP
from scripts.sprint_ranks import bounds


def test_label():
    h, pos = first([(T-1,['old'],['dev']), (T,['dev','old','a'],['b','c']),
                    (T,['b'],[]), (STOP-1,['c'],[])])
    assert h == {'old':True, 'dev':False}
    assert pos == {'a','b'}
    assert clean({'pubtime':'2025-09-29T00:00:00Z'}) == ()
    assert clean({'pubtime':'2025-06-30T23:59:59Z','deps':[
        {'name':'a','package':'b','kind':'dev'}, {'name':'b','kind':'normal'}]}) == (T-1,['b'],[])


def test_bounds():
    assert bounds([1,2,3], {2,4}, {1,3}, 3) == [25,50,100]
    assert bounds([1,2,3], {4}, set(), 3) == [0,0,0]
