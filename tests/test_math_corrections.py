from sympy import E, Piecewise, S, log
from sympy.calculus.util import continuous_domain

from algorythm import (
    calculate_domain_and_border_limits,
    dérivabilité,
    main,
    x,
)
from double_functions import (
    Piecewise_dérivabilité,
    calculate_domain_and_border_limits2,
    continuité,
    get_piecewise_function_info,
)


def test_horizontal_tangent_is_found_when_derivative_domain_excludes_zero():
    response = dérivabilité(x * log(x), continuous_domain(x * log(x), x, S.Reals))
    assert any("tangente horizontale" in line and str(1 / E) in line for line in response)
    assert any("décroissante" in line for line in response)


def test_single_function_limit_approaches_left_endpoint_from_inside():
    response, limits, _ = calculate_domain_and_border_limits("log(x)")
    assert limits["limit_at_0"] == -S.Infinity
    assert any("limite à droite en 0" in line for line in response)


def test_union_domain_limits_include_both_infinities_without_crashing():
    response, limits, _ = calculate_domain_and_border_limits("1/x")
    assert limits["limit_at_-oo"] == 0
    assert limits["limit_at_oo"] == 0
    assert any("limite en -oo" in line for line in response)
    assert any("limite en oo" in line for line in response)
    calculate_domain_and_border_limits("log(x)/(x-1)")


def test_piecewise_limit_code_handles_union_domains_at_infinity():
    response, limits = calculate_domain_and_border_limits2(1 / x, continuous_domain(1 / x, x, S.Reals))
    assert limits["limit_at_-oo"] == 0
    assert limits["limit_at_oo"] == 0
    assert any("limite en oo" in line for line in response)


def test_piecewise_continuity_checks_actual_limits_and_boundary_value():
    jump = Piecewise((x, x <= 0), (x + 1, True))
    assert "n'est pas continue" in continuité(jump, 0)[-1]


def test_piecewise_differentiability_checks_derivative_limits():
    corner = Piecewise((x**2, x <= 0), (-x, True))
    assert continuité(corner, 0)[-1].startswith("la fonction est continue")
    assert "n'est pas dérivable" in Piecewise_dérivabilité(corner, 0)[-1]


def test_piecewise_conditions_respect_selected_endpoint_inclusion():
    expr, *_ = get_piecewise_function_info("x", -1, 0, "x+1", 0, 1, "]a,b[", "[a,b]")
    assert expr.subs(x, 0) == 1


def test_single_function_response_includes_continuity():
    assert "continuité" in main("x**2")
