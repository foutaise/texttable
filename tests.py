#coding: utf-8

import re
import sys
from decimal import Decimal
from fractions import Fraction
from textwrap import dedent
from texttable import Texttable
import pytest

if sys.version >= '3':
    u_dedent = dedent
else:
    def u_dedent(b):
       return unicode(dedent(b), 'utf-8')

def clean(text):
    return re.sub(r'( +)$', '', text, flags=re.MULTILINE) + '\n'

@pytest.mark.parametrize('iterator', [iter, lambda rows: (row for row in rows)])
@pytest.mark.parametrize('header', [True, False])
def test_add_rows_iterator(iterator, header):
    rows = [["Name", "Age"], ["Alice", 23], ["Bob", 34]]
    expected = Texttable().add_rows(rows, header=header).draw()
    table = Texttable()
    assert table.add_rows(iterator(rows), header=header) is table
    assert table.draw() == expected

def test_add_rows_header_only_iterator():
    rows = [["Name", "Age"]]
    assert Texttable().add_rows(iter(rows)).draw() == Texttable().add_rows(rows).draw()

@pytest.mark.parametrize('rows', [[], (), iter([]), (row for row in [])])
def test_add_rows_empty(rows):
    table = Texttable()
    assert table.add_rows(rows) is table
    table.add_rows([["Name"], ["Alice"]])
    expected = Texttable().add_rows([["Name"], ["Alice"]])
    assert table.draw() == expected.draw()

def test_change_chars_after_draw():
    rows = [["Header"], ["first"], ["second"]]
    table = Texttable().add_rows(rows)
    table.draw()
    chars = ['~', '!', '*', '=']
    table.set_chars(chars)
    assert table.draw() == Texttable().set_chars(chars).add_rows(rows).draw()

def test_change_width_after_draw():
    rows = [["Header"], ["first row"], ["second row"]]
    table = Texttable().set_cols_width([12]).add_rows(rows)
    table.draw()
    for width in [5, 16]:
        table.set_cols_width([width])
        expected = Texttable().set_cols_width([width]).add_rows(rows).draw()
        assert table.draw() == expected

def test_add_row_after_draw():
    rows = [["Name"], ["a"]]
    table = Texttable(max_width=0).add_rows(rows)
    table.draw()
    table.add_row(["a longer value"])
    expected = Texttable(max_width=0).add_rows(rows + [["a longer value"]])
    assert table.draw() == expected.draw()

def test_change_header_after_draw():
    table = Texttable().add_rows([["Name"], ["a"]])
    table.draw()
    table.header(["A longer header"])
    assert table.draw() == Texttable().add_rows([["A longer header"], ["a"]]).draw()

@pytest.mark.parametrize('widths', [(0, 12), (12, 0)])
def test_change_max_width_after_draw(widths):
    rows = [["Name"], ["a much longer value"]]
    table = Texttable(max_width=widths[0]).add_rows(rows)
    table.draw()
    table.set_max_width(widths[1])
    assert table.draw() == Texttable(max_width=widths[1]).add_rows(rows).draw()

def test_explicit_width_after_draw():
    rows = [["Name"], ["a"]]
    table = Texttable().set_cols_width([5]).add_rows(rows)
    table.draw()
    table.add_row(["a longer value"])
    table.set_max_width(0)
    expected = Texttable(max_width=0).set_cols_width([5])
    expected.add_rows(rows + [["a longer value"]])
    assert table.draw() == expected.draw()

def test_texttable():
    table = Texttable()
    table.set_cols_align(["l", "r", "c"])
    table.set_cols_valign(["t", "m", "b"])
    table.add_rows([
        ["Name", "Age", "Nickname"],
        ["Mr\nXavier\nHuon", 32, "Xav'"],
        ["Mr\nBaptiste\nClement", 1, "Baby"],
        ["Mme\nLouise\nBourgeau", 28, "Lou\n \nLoue"],
    ])
    assert clean(table.draw()) == dedent('''\
        +----------+-----+----------+
        |   Name   | Age | Nickname |
        +==========+=====+==========+
        | Mr       |     |          |
        | Xavier   |  32 |          |
        | Huon     |     |   Xav'   |
        +----------+-----+----------+
        | Mr       |     |          |
        | Baptiste |   1 |          |
        | Clement  |     |   Baby   |
        +----------+-----+----------+
        | Mme      |     |   Lou    |
        | Louise   |  28 |          |
        | Bourgeau |     |   Loue   |
        +----------+-----+----------+
    ''')

def test_texttable_header():
    table = Texttable()
    table.set_deco(Texttable.HEADER)
    table.set_cols_dtype([
        't',  # text
        'f',  # float (decimal)
        'e',  # float (exponent)
        'i',  # integer
        'a',  # automatic
    ])
    table.set_cols_align(["l", "r", "r", "r", "l"])
    table.add_rows([
        ["text",    "float", "exp", "int", "auto"],
        ["abcd",    "67",    654,   89,    128.001],
        ["efghijk", 67.5434, .654,  89.6,  12800000000000000000000.00023],
        ["lmn",     5e-78,   5e-78, 89.4,  .000000000000128],
        ["opqrstu", .023,    5e+78, 92.,   12800000000000000000000],
    ])
    assert clean(table.draw()) == dedent('''\
         text     float       exp      int     auto
        ==============================================
        abcd      67.000   6.540e+02    89   128.001
        efghijk   67.543   6.540e-01    90   1.280e+22
        lmn        0.000   5.000e-78    89   0.000
        opqrstu    0.023   5.000e+78    92   1.280e+22
    ''')

@pytest.mark.parametrize('widths', [[0, 5], ['bad', 5]])
def test_invalid_widths_do_not_set_column_count(widths):
    table = Texttable()
    with pytest.raises(ValueError):
        table.set_cols_width(widths)
    table.set_cols_width([5]).add_row(["value"])
    assert table.draw() == Texttable().set_cols_width([5]).add_row(["value"]).draw()

def test_set_cols_width():
    table = Texttable()
    table.set_deco(Texttable.HEADER)
    table.set_cols_width([10, 10])
    table.add_rows([
        ["key", "value"],
        [1,     "a"],
        [2,     "b"],
    ])
    assert clean(table.draw()) == dedent('''\
           key         value
        =======================
        1            a
        2            b
    ''')

def test_exceeding_max_width():
    table = Texttable(max_width=35)
    table.set_deco(Texttable.HEADER)
    table.add_rows([
        ["key", "value"],
        [1,     "a"],
        [2,     "b"],
        [3,     "very long, very long, very long"],
    ])
    assert clean(table.draw()) == dedent('''\
        key               value
        ===================================
        1     a
        2     b
        3     very long, very long, very
              long
    ''')

def test_exceeding_max_width2():
    table = Texttable(max_width=14)
    table.add_rows([
        ["a", "b"],
        [1, "+"],
        [22, "++++++++"],
    ])
    assert clean(table.draw()) == dedent('''\
        +----+-------+
        | a  |   b   |
        +====+=======+
        | 1  | +     |
        +----+-------+
        | 22 | +++++ |
        |    | +++   |
        +----+-------+
    ''')

def test_exceeding_max_width3():
    table = Texttable()
    table.set_max_width(35)
    table.set_deco(Texttable.HEADER)
    table.add_rows([
        ["key", "value"],
        [1,     "a"],
        [2,     "b"],
        [3,     "very long, very long, very long"],
    ])
    assert clean(table.draw()) == dedent('''\
        key               value
        ===================================
        1     a
        2     b
        3     very long, very long, very
              long
    ''')

def test_exceeding_max_width4():
    table = Texttable()
    table.set_max_width(14)
    table.add_rows([
        ["a", "b"],
        [1, "+"],
        [22, "++++++++"],
    ])
    assert clean(table.draw()) == dedent('''\
        +----+-------+
        | a  |   b   |
        +====+=======+
        | 1  | +     |
        +----+-------+
        | 22 | +++++ |
        |    | +++   |
        +----+-------+
    ''')

def test_obj2unicode():
    table = Texttable()
    table.set_deco(Texttable.HEADER)
    table.add_rows([
        ["key", "value"],
        [1,     "a"],
        [2,     1],
        [3,     None],
    ])
    assert clean(table.draw()) == dedent('''\
        key   value
        ===========
        1     a
        2     1
        3     None
    ''')

def test_combining_char():
    table = Texttable()
    table.set_cols_align(["l", "r", "r"])
    table.add_rows([
        ["str", "code-point\nlength", "display\nwidth"],
        ["ā", 2, 1],
        ["a", 1, 1],
    ])
    assert clean(table.draw()) == u_dedent('''\
        +-----+------------+---------+
        | str | code-point | display |
        |     |   length   |  width  |
        +=====+============+=========+
        | ā   |          2 |       1 |
        +-----+------------+---------+
        | a   |          1 |       1 |
        +-----+------------+---------+
    ''')

def test_combining_char2():
    table = Texttable()
    table.add_rows([
        ["a", "b", "c"],
        ["诶诶诶", "bbb", "西西西"],
    ], False)
    assert clean(table.draw()) == u_dedent('''\
        +--------+-----+--------+
        | a      | b   | c      |
        +--------+-----+--------+
        | 诶诶诶 | bbb | 西西西 |
        +--------+-----+--------+
    ''')


def test_user_dtype():
    table = Texttable()

    table.set_cols_align(["l", "r", "r"])
    table.set_cols_dtype([
        'a',  # automatic
        lambda s:str(s)+"s", # user-def
        lambda s:('%s'%s) if s>=0 else '[%s]'%(-s),  # user-def
    ])
    table.add_rows([
        ["str", "code-point\nlength", "display\nwidth"],
        ["a", 2, 1],
        ["a", 1,-3],
    ])
    assert clean(table.draw()) == u_dedent('''\
        +-----+------------+---------+
        | str | code-point | display |
        |     |   length   |  width  |
        +=====+============+=========+
        | a   |         2s |       1 |
        +-----+------------+---------+
        | a   |         1s |     [3] |
        +-----+------------+---------+
    ''')

def test_cjkwarp():
    try:
        import cjkwrap
        table = Texttable()

        table.set_cols_align(["r", "l"])
        table.add_rows([
            ["Name", 'Discuz! 6.x/7.x 全局变量防御绕过导致命令执行'],
            ["Description", '由于php5.3.x版本里php.ini的设置里request_order默认值为GP，导致Discuz! 6.x/7.x 全局变量防御绕过漏洞'],
        ], header = False)
        assert clean(table.draw()) == u_dedent('''\
            +-------------+----------------------------------------------------------------+
            |        Name | Discuz! 6.x/7.x 全局变量防御绕过导致命令执行                   |
            +-------------+----------------------------------------------------------------+
            | Description | 由于php5.3.x版本里php.ini的设置里request_order默认值为GP，导致 |
            |             | Discuz! 6.x/7.x 全局变量防御绕过漏洞                           |
            +-------------+----------------------------------------------------------------+
        ''')
    except ImportError:
        True

def test_chaining():
    table = Texttable()
    table.reset()
    table.set_max_width(50)
    table.set_chars(list('-|+='))
    table.set_deco(Texttable.BORDER)
    table.set_header_align(list('lll'))
    table.set_cols_align(list('lll'))
    table.set_cols_valign(list('mmm'))
    table.set_cols_dtype(list('ttt'))
    table.set_cols_width([3, 3, 3])
    table.set_precision(3)
    table.header(list('abc'))
    table.add_row(list('def'))
    table.add_rows([list('ghi')], False)
    s1 = table.draw()
    s2 = (Texttable()
          .reset()
          .set_max_width(50)
          .set_chars(list('-|+='))
          .set_deco(Texttable.BORDER)
          .set_header_align(list('lll'))
          .set_cols_align(list('lll'))
          .set_cols_valign(list('mmm'))
          .set_cols_dtype(list('ttt'))
          .set_cols_width([3, 3, 3])
          .set_precision(3)
          .header(list('abc'))
          .add_row(list('def'))
          .add_rows([list('ghi')], False)
          .draw())
    assert s1 == s2

def test_nan():
    table = Texttable()
    table.set_cols_align(["l"])
    table.add_rows([
        ["A NaN"],
        ["NaN"],
    ])
    assert clean(table.draw()) == u_dedent('''\
        +-------+
        | A NaN |
        +=======+
        | NaN   |
        +-------+
    ''')

def test_bool():
    table = Texttable()
    table.set_cols_align(["l", "l"])
    table.set_cols_dtype(["a", "b"])
    table.set_deco(0)
    table.add_rows([
        [True,   True],
        [False,  False],
        ["test", 0],
        [12,     "true"],
        [12,     ""],
        [34.2,   1.0],
    ], header=False)
    assert clean(table.draw()) == u_dedent('''\
        True     True
        False    False
        test     False
        12       True
        12       False
        34.200   True
    ''')

@pytest.mark.parametrize('value, expected', [
    (u'9007199254740993', '9007199254740993'),
    (b'9007199254740993', '9007199254740993'),
    ('+0009007199254740993', '9007199254740993'),
    (' 9007199254740993 ', '9007199254740993'),
    ('-9007199254740993', '-9007199254740993'),
    ('123', '123'),
    ('-123', '-123'),
    ('+123', '123'),
    ('000123', '123'),
    (' 123 ', '123'),
    ('89.6', '90'),
    ('89.4', '89'),
    ('-89.6', '-90'),
    ('2.5', '2' if sys.version_info >= (3,) else '3'),
    ('3.5', '4'),
    ('1e3', '1000'),
    ('9e-1', '1'),
    ('unavailable', 'unavailable'),
    (None, 'None'),
    (sys.maxsize, str(sys.maxsize)),
    (-sys.maxsize, str(-sys.maxsize)),
    (89.6, '90'),
    (Decimal('9007199254740993'), '9007199254740993'),
    (Decimal('-9007199254740993.00'), '-9007199254740993'),
    (Decimal('89.6'), '90'),
    (Decimal('2.5'), str(int(round(2.5)))),
    (Decimal('NaN'), 'NaN'),
])

def test_integer_dtype_conversion(value, expected):
    table = Texttable(max_width=0).set_deco(0).set_cols_dtype(['i'])
    table.add_row([value])
    assert table.draw() == expected

@pytest.mark.skipif(sys.version_info < (3,), reason="round() returns a float")
@pytest.mark.parametrize('value, expected', [
    (Decimal('12345678901234567891.4'), '12345678901234567891'),
    (Decimal('-9007199254740993.6'), '-9007199254740994'),
    (Fraction(27021597764222980, 3), '9007199254740993'),
])
def test_integer_dtype_rounds_exactly(value, expected):
    table = Texttable(max_width=0).set_deco(0).set_cols_dtype(['i'])
    table.add_row([value])
    assert table.draw() == expected

@pytest.mark.parametrize('dtype, value, precision, expected', [
    ('f', 9007199254740993, 3, '9007199254740993.000'),
    ('f', -9007199254740993, 0, '-9007199254740993'),
    ('f', Decimal('12345678901234567.89'), 2, '12345678901234567.89'),
    ('f', Decimal('2.675'), 2, '2.68'),
    ('a', Decimal('2.675'), 2, '2.68'),
    ('a', Decimal('-1.115'), 2, '-1.12'),
    ('f', Decimal('1E+3'), 1, '1000.0'),
    ('f', True, 1, '1.0'),
    ('f', 2.675, 2, '2.67'),
    ('f', '2.675', 2, '2.67'),
    ('f', Decimal('NaN'), 2, 'nan'),
    ('f', Decimal('-Infinity'), 2, '-inf'),
    ('f', Decimal('1E+400'), 2, 'inf'),
])
def test_float_formatting_keeps_exact_values(dtype, value, precision, expected):
    table = Texttable(max_width=0).set_deco(0).set_cols_dtype([dtype])
    table.set_precision(precision).add_row([value])
    assert table.draw() == expected

@pytest.mark.parametrize('value, expected', [
    (float('inf'), 'inf'),
    (float('-inf'), '-inf'),
    (float('nan'), 'nan'),
    ('nan', 'nan'),
    ('1e400', '1e400'),
    (Decimal('1E+400'), '1E+400'),
    (Decimal('Infinity'), 'Infinity'),
])
def test_integer_dtype_non_finite_values(value, expected):
    table = Texttable(max_width=0).set_deco(0).set_cols_dtype(['i'])
    table.add_row([value])
    assert table.draw() == expected

@pytest.mark.parametrize('dtype', ['a', 'f', 'e'])
@pytest.mark.parametrize('value', [10 ** 400, -10 ** 400])
def test_float_dtype_huge_integers(dtype, value):
    table = Texttable(max_width=0).set_deco(0).set_cols_dtype([dtype])
    table.add_row([value])
    assert table.draw() == str(value)

@pytest.mark.parametrize('draw_first', [True, False])
def test_reset_then_more_columns(draw_first):
    table = Texttable().add_rows([["a", "b"], [1, 2]])
    if draw_first:
        table.draw()
    table.reset()
    rows = [["x", "y", "z"], [1, 2, 3]]
    table.add_rows(rows)
    assert table.draw() == Texttable().add_rows(rows).draw()
