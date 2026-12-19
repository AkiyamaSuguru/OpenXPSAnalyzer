# SPDX-FileCopyrightText: 2026 Jie Ma
# SPDX-License-Identifier: AGPL-3.0-only

from __future__ import annotations

from types import SimpleNamespace

import flet as ft
import pandas as pd

from xps_app.app import XPSAnalyzerApp
from xps_app.models import Spectrum
from xps_app.ui_charts import build_interactive_spectrum_chart


def test_interactive_chart_has_reversed_energy_and_hover_data(
    fitted_frame: pd.DataFrame,
) -> None:
    spectrum = Spectrum.from_dataframe("C 1s", fitted_frame)

    control = build_interactive_spectrum_chart(spectrum)
    chart = control.controls[0]

    assert chart.interactive is True
    assert chart.min_x == 0.0
    assert chart.max_x == 12.0
    assert len(chart.data_series) == 5
    assert len(chart.bottom_axis.labels) == 6
    assert chart.bottom_axis.labels[0].value == 0.0
    tooltip = chart.data_series[0].points[0].tooltip.text
    assert tooltip.startswith("Raw data:")
    assert "292.000 eV" in tooltip
    assert "·" in tooltip


def test_interactive_chart_can_hide_legend(fitted_frame: pd.DataFrame) -> None:
    spectrum = Spectrum.from_dataframe("C 1s", fitted_frame)

    control = build_interactive_spectrum_chart(spectrum, show_legend=False)

    assert len(control.controls) == 1


def test_web_selection_event_value_is_synchronized() -> None:
    dropdown = ft.Dropdown(value="head")
    segment = ft.SegmentedButton(
        segments=[ft.Segment(value="interactive"), ft.Segment(value="publication")],
        selected=["interactive"],
    )

    XPSAnalyzerApp._sync_event_value(SimpleNamespace(control=dropdown, data="all"))
    XPSAnalyzerApp._sync_event_value(SimpleNamespace(control=segment, data=["publication"]))

    assert dropdown.value == "all"
    assert segment.selected == ["publication"]


def test_disclaimer_dialog_states_no_warranty_and_remembers_choice() -> None:
    from xps_app.app import DISCLAIMER_PARAGRAPHS

    app = object.__new__(XPSAnalyzerApp)

    startup = app._build_disclaimer_dialog(startup=True, hidden=False)
    manual = app._build_disclaimer_dialog(startup=False, hidden=True)

    texts = [
        control.value
        for control in startup.content.content.controls
        if isinstance(control, ft.Text)
    ]
    assert texts[: len(DISCLAIMER_PARAGRAPHS)] == list(DISCLAIMER_PARAGRAPHS)
    assert any("不附带任何明示或暗示的保证" in text for text in texts)
    assert any("自行核对" in text for text in texts)
    checkbox = startup.content.content.controls[-1]
    assert isinstance(checkbox, ft.Checkbox) and checkbox.value is False
    assert manual.content.content.controls[-1].value is True
    assert startup.actions[0].content == "我已了解，开始使用"
    assert manual.actions[0].content == "我已了解"
    assert startup.modal is True


def test_disclaimer_shows_at_startup_when_setting_cannot_be_read() -> None:
    import asyncio

    shown: list[ft.AlertDialog] = []
    app = object.__new__(XPSAnalyzerApp)
    app.page = SimpleNamespace(show_dialog=shown.append)

    asyncio.run(app._show_disclaimer_at_startup())

    assert len(shown) == 1
    assert shown[0].actions[0].content == "我已了解，开始使用"
