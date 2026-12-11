import os
H = os.path.dirname(os.path.abspath(__file__))


def patch(name, pairs):
    t = open(f'{H}/{name}').read()
    for a, b in pairs:
        assert a in t, a
        t = t.replace(a, b)
    open(f'{H}/{name}', 'w').write(t)


patch('shot1.py', [
    ("T0=vl((.022,0,.176),(.0,0,.190),m); P0=sph(T0,lerp(.215,.245,m),lerp(-40,-6,m),lerp(-3,3,m))",
     "T0=vl((.006,0,.219),(.0,0,.190),m); P0=sph(T0,lerp(.235,.245,m),lerp(-38,-6,m),lerp(9,3,m))"),
    ("(P0-T0).length-.080", "(P0-T0).length-lerp(.072,.080,m)"),
    ("lerp(5.6,9,t1),8,t2)", "lerp(8,9,t1),8,t2)"),
    ("lerp(.35,2.4,", "lerp(.75,1.9,"),
])
patch('common.py', [("(1,.50,.17,1)", "(1,.37,.085,1)")])
