from barcelona_analytics.dashboard.theme import form_pills_html


def test_form_pills_html_marks_results_and_points() -> None:
    html = form_pills_html("WDL", points=4)
    assert 'class="form-pill win"' in html
    assert 'class="form-pill draw"' in html
    assert 'class="form-pill loss"' in html
    assert "4 pts" in html
