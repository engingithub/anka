"""TC168 R2. Confirm that an object cast alone does not mint a new view."""
from anka_regex_audit import Compilers, limits
from test_anka110_c32_runtime import compile_pair, require


def check(cc):
    # For the same input p, these functions lower identically. C interprets
    # (int *)p as pointing at the initial member of S. The byte ranges of
    # that member and of the complete struct have different extents.
    images = []
    for expr in ('p', '(int *)p'):
        src = ('struct S{int x;int y;};unsigned char *f(struct S *p){'
               'return (unsigned char *)' + expr + ';}\n').encode()
        image, _ = compile_pair(cc, src, expr)
        images.append(image)
    require(images[0] == images[1], 'cast lowering changed, revisit the R1 witness')
    print('Identical AOMs for whole struct and initial-member byte casts.')


if __name__ == '__main__':
    compilers = Compilers(limits())
    try:
        check(compilers)
    finally:
        compilers.close()
