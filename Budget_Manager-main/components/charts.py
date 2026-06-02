import plotly.express as px
import plotly.graph_objects as go

PLOTLY_COLORS = [
    "#00ffa3", "#387ed1", "#7c6cff", "#ffb020",
    "#ff4757", "#e8c547", "#00bcd4", "#ff6b9d"
]

NEON_GREEN = "#00ffa3"
PREMIUM_BLUE = "#4f8ff7"


def dark_layout(title=None, height=None):
    layout = dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Plus Jakarta Sans, Inter, sans-serif",
            color="#f8fafc",
            size=12
        ),
        margin=dict(t=45 if title else 20, b=60, l=45, r=25),
        xaxis=dict(
            gridcolor="rgba(255,255,255,0.08)",
            zerolinecolor="rgba(255,255,255,0.08)",
            tickfont=dict(color="#f8fafc"),
            title_font=dict(color="#f8fafc"),
            showline=False,
        ),
        yaxis=dict(
            gridcolor="rgba(255,255,255,0.08)",
            zerolinecolor="rgba(255,255,255,0.08)",
            tickfont=dict(color="#f8fafc"),
            title_font=dict(color="#f8fafc"),
            showline=False,
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#ffffff", size=12)
        ),
        colorway=PLOTLY_COLORS,
        hoverlabel=dict(
            bgcolor="#1e293b",
            font_size=12,
            font_family="Inter"
        ),
    )

    if title:
        layout["title"] = dict(
            text=title,
            font=dict(color="#ffffff", size=15)
        )

    if height:
        layout["height"] = height

    return layout


def light_layout(title=None, height=None):
    layout = dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Inter, DM Sans, sans-serif",
            color="#0f172a",
            size=12
        ),
        margin=dict(t=45 if title else 20, b=60, l=45, r=25),
        xaxis=dict(
            gridcolor="rgba(0,0,0,0.06)",
            tickfont=dict(color="#0f172a"),
            showline=False,
        ),
        yaxis=dict(
            gridcolor="rgba(0,0,0,0.06)",
            tickfont=dict(color="#0f172a"),
            showline=False,
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#000000", size=12)
        ),
        colorway=PLOTLY_COLORS,
    )

    if title:
        layout["title"] = dict(
            text=title,
            font=dict(color="#0f172a", size=15)
        )

    if height:
        layout["height"] = height

    return layout


def get_layout(theme="dark", **kwargs):
    return dark_layout(**kwargs) if theme == "dark" else light_layout(**kwargs)


def pie_chart(df, names, values, theme="dark", hole=0.62):
    fig = px.pie(
        df,
        names=names,
        values=values,
        hole=hole,
        color_discrete_sequence=PLOTLY_COLORS
    )

    fig.update_traces(
        textinfo="percent",
        textfont=dict(
            size=13,
            color="#ffffff" if theme == "dark" else "#000000"
        ),
        marker=dict(
            line=dict(color="rgba(15,23,42,0.8)", width=2)
        ),
        pull=[0.02] * len(df),
    )

    layout = get_layout(theme)
    layout["legend"] = dict(
        orientation="h",
        y=-0.08,
        x=0.5,
        xanchor="center",
        font=dict(
            size=12,
            color="#ffffff" if theme == "dark" else "#000000"
        )
    )

    fig.update_layout(
        **layout,
        showlegend=True,
        height=430
    )

    return fig


def bar_chart(df, x, y, color=None, theme="dark",
              barmode=None, color_map=None):

    fig = px.bar(
        df,
        x=x,
        y=y,
        color=color,
        barmode=barmode,
        color_discrete_map=color_map
    )

    fig.update_traces(
        marker_line_width=0,
        opacity=0.92
    )

    fig.update_layout(
        **get_layout(theme),
        height=420
    )

    return fig


def line_chart(df, x, y, color=None, theme="dark"):
    fig = px.line(
        df,
        x=x,
        y=y,
        color=color,
        markers=True,
        color_discrete_sequence=PLOTLY_COLORS
    )

    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=8)
    )

    fig.update_layout(
        **get_layout(theme),
        height=420
    )

    return fig


def health_gauge(score, theme="dark"):
    color = (
        NEON_GREEN if score >= 70
        else "#ffb020" if score >= 40
        else "#ff4757"
    )

    text_color = "#ffffff" if theme == "dark" else "#000000"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number=dict(
            suffix="/100",
            font=dict(size=28, color=text_color)
        ),
        gauge=dict(
            axis=dict(range=[0, 100]),
            bar=dict(color=color),
            bgcolor="rgba(255,255,255,0.03)",
        ),
    ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=250
    )

    return fig


def goal_progress_ring(pct, theme="dark"):
    color = (
        NEON_GREEN if pct >= 75
        else PREMIUM_BLUE if pct >= 40
        else "#ffb020"
    )

    fig = go.Figure(go.Pie(
        values=[pct, max(100 - pct, 0.01)],
        hole=0.78,
        marker=dict(
            colors=[color, "rgba(255,255,255,0.08)"]
        ),
        textinfo="none",
        hoverinfo="skip",
    ))

    fig.add_annotation(
        text=f"<b>{pct:.0f}%</b>",
        x=0.5,
        y=0.5,
        font=dict(
            size=24,
            color="#ffffff" if theme == "dark" else "#000000"
        ),
        showarrow=False,
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        height=220
    )

    return fig


def spending_heatmap(expense_df, theme="dark"):
    import pandas as pd

    if expense_df.empty:
        return None

    df = expense_df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["dow"] = df["date"].dt.day_name()
    df["week"] = df["date"].dt.isocalendar().week.astype(int)

    pivot = df.pivot_table(
        index="dow",
        columns="week",
        values="amount",
        aggfunc="sum",
        fill_value=0
    )

    fig = px.imshow(
        pivot,
        color_continuous_scale="Blues",
        aspect="auto"
    )

    fig.update_layout(
        **get_layout(
            theme,
            title="Spending Heatmap",
            height=350
        )
    )

    return fig


def cashflow_chart(income_df, expense_df, theme="dark"):
    import pandas as pd

    frames = []

    if not income_df.empty:
        t = income_df.copy()
        t["date"] = pd.to_datetime(t["date"])
        t["month"] = t["date"].dt.to_period("M").astype(str)
        m = t.groupby("month")["amount"].sum().reset_index()
        m["type"] = "Income"
        frames.append(m)

    if not expense_df.empty:
        t = expense_df.copy()
        t["date"] = pd.to_datetime(t["date"])
        t["month"] = t["date"].dt.to_period("M").astype(str)
        m = t.groupby("month")["amount"].sum().reset_index()
        m["type"] = "Expense"
        frames.append(m)

    if not frames:
        return None

    combined = pd.concat(frames)

    return bar_chart(
        combined,
        "month",
        "amount",
        "type",
        theme,
        barmode="group",
        color_map={
            "Income": NEON_GREEN,
            "Expense": "#ff4757"
        }
    )


def trend_area_chart(expense_df, theme="dark"):
    import pandas as pd

    if expense_df.empty:
        return None

    df = expense_df.copy()
    df["date"] = pd.to_datetime(df["date"])

    daily = df.groupby(
        df["date"].dt.date
    )["amount"].sum().reset_index()

    daily.columns = ["date", "amount"]

    fig = px.area(
        daily,
        x="date",
        y="amount",
        color_discrete_sequence=[PREMIUM_BLUE]
    )

    fig.update_traces(
        line=dict(width=3),
        fillcolor="rgba(79,143,247,0.25)"
    )

    fig.update_layout(
        **get_layout(
            theme,
            title="Spending Trend",
            height=420
        )
    )

    return fig