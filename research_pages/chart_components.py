from html import escape
import streamlit as st

TEAL = "#087E79"
LIGHT_TEAL = "#A8D3CE"
SLATE = "#15323B"
TRACK = "#EDF1F3"

CSS = """
<style>
.research-chart {
    background: #FFFFFF;
    border: 1px solid #DFE7EA;
    border-radius: 12px;
    padding: 24px;
}
.chart-title {
    font-size: 20px;
    font-weight: 700;
    color: #15323B;
    margin-bottom: 20px;
}
.chart-row {
    margin-bottom: 20px;
}
.chart-header {
    display: flex;
    justify-content: space-between;
    gap: 16px;
    margin-bottom: 8px;
}
.chart-label {
    font-size: 14px;
    font-weight: 550;
    color: #15323B;
    overflow-wrap: anywhere;
}
.chart-value {
    color: #087E79;
    font-weight: 700;
}
.chart-track {
    display: flex;
    height: 12px;
    width: 100%;
    background: #EDF1F3;
    border-radius: 20px;
    overflow: hidden;
}
.chart-note {
    font-size: 12px;
    color: #647C85;
    margin-top: 6px;
}
.chart-legend {
    font-size: 13px;
    margin-bottom: 22px;
    color: #526B73;
}
.chart-footer {
    font-size: 12px;
    color: #647C85;
    border-top: 1px solid #DFE7EA;
    padding-top: 14px;
}
</style>
"""


def safe_count(value):
    try:
        return max(0, int(value))
    except (ValueError, TypeError, OverflowError):
        return 0


def render_chart(rows, title="", footer="", stacked=False,
                 descending=True, denominator=None):

    if not rows:
        st.caption("No matching records available.")
        return

    if descending:
        rows = sorted(
            rows,
            key=lambda r: r[1] + r[2],
            reverse=True
        )

    maximum = max(
        [1, safe_count(denominator)]
        + [r[1] + r[2] for r in rows]
    )

    parts = [CSS, '<div class="research-chart">']

    if title:
        parts.append(
            f'<div class="chart-title">{escape(title)}</div>'
        )

    if stacked:
        parts.append(
            '<div class="chart-legend">'
            '<span style="color:#087E79">●</span> '
            'Urban Company experience &nbsp;&nbsp; '
            '<span style="color:#A8D3CE">●</span> '
            'Market context</div>'
        )

    for label, primary, context in rows:

        total = primary + context
        p = primary / maximum * 100
        c = context / maximum * 100

        parts.append(f"""
<div class="chart-row">
<div class="chart-header">
<div class="chart-label">{escape(str(label))}</div>
<div class="chart-value">{total:,}</div>
</div>
<div class="chart-track">
<div style="width:{p}%;background:{TEAL};"></div>
<div style="width:{c}%;background:{LIGHT_TEAL};"></div>
</div>
""")

        if stacked:
            parts.append(
                f'<div class="chart-note">'
                f'{primary:,} Urban Company · '
                f'{context:,} Context</div>'
            )

        parts.append('</div>')

    if footer:
        parts.append(
            f'<div class="chart-footer">'
            f'{escape(footer)}</div>'
        )

    parts.append('</div>')

    st.html("".join(parts))


def render_progress_chart(values, title="", footer="",
                          descending=True, denominator=None):

    rows = [
        (label, safe_count(value), 0)
        for label, value in values.items()
    ]

    render_chart(
        rows, title, footer,
        stacked=False,
        descending=descending,
        denominator=denominator
    )


def render_stacked_progress_chart(rows, title="",
                                  footer="", descending=True):

    prepared = [
        (
            row.get("label", "Unknown"),
            safe_count(row.get("urban_company", 0)),
            safe_count(row.get("context", 0))
        )
        for row in rows
    ]

    render_chart(
        prepared, title, footer,
        stacked=True,
        descending=descending
    )
