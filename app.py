from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

CSV = Path(__file__).with_name("kellermann_data.csv")
METRICS = ["Views", "Likes", "Comments", "Shares", "Saves"]

AMBER, GREY, INK, SOFT, LINE, SURFACE = "#f2a516", "#6f7a84", "#eceeef", "#a4adb5", "#2a2f34", "#111315"
# Checked for colour-blind safety against the dark background
PLATFORM_COLORS = {"Instagram": "#d55181", "TikTok": "#3987e5", "YouTube": "#c98500"}

st.set_page_config(page_title="Kellermann | Social Media Dashboard", page_icon=":material/turn_right:", layout="wide")

st.html("""
<style>
#MainMenu, footer, [data-testid="stHeader"], [data-testid="stDecoration"] { display: none; }
.stMainBlockContainer { max-width: 1280px; padding-top: 2.2rem; padding-bottom: 4rem; }
.top { display: flex; flex-wrap: wrap; align-items: end; justify-content: space-between; gap: 1.2rem 3rem; }
.top h1 { font-size: clamp(2rem, 4vw, 3rem); line-height: 1; padding: 0; margin: 0 0 .5rem; }
.top p { margin: 0; color: #a4adb5; font-size: 1.05rem; }
.lamp { flex: 0 1 420px; min-width: 260px; }
.lamp p { margin-bottom: .5rem; color: #eceeef; font-weight: 500; }
.leds { display: flex; gap: 4px; padding: 9px 12px; border-radius: 99px; background: linear-gradient(#26292c, #0b0c0d); box-shadow: inset 0 1px 0 #44494e, inset 0 -1px 0 #000, 0 6px 14px rgb(0 0 0 / .5); }
.leds i { flex: 1; height: 10px; border-radius: 2px; background: #33291a; }
.leds i.on { background: #ffb020; box-shadow: 0 0 9px 1px rgb(255 165 20 / .75), inset 0 0 3px #fff3cf; animation: led .16s both; }
@keyframes led { from { background: #33291a; box-shadow: none; } }
dl.facts { padding: 0; }
.facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 200px), 1fr)); border-block: 1px solid #31363b; margin: .4rem 0 1rem; }
.facts > div { padding: 1rem 1.2rem 1rem 0; margin: 0; }
.facts dt { color: #a4adb5; font-weight: 400; font-size: 1rem; }
.stHtml .facts :is(div, dt, dd) { margin: 0; }
.stHtml .facts > div { padding-left: 0; }
.facts dd { font: 600 2.3rem/1.15 "Barlow Semi Condensed", Barlow, sans-serif; }
.facts small { color: #a4adb5; font-size: .92rem; }
.finding { font-size: 1.22rem; line-height: 1.5; max-width: 62ch; margin: .4rem 0 1rem; }
.finding b { color: #f2a516; font-weight: 600; }
.st-key-dates input { font-size: .82rem; padding-inline: .5rem 0; letter-spacing: -.02em; }
h3 { padding-top: 1.4rem !important; }
@media (max-width: 640px) { .st-key-filters [data-testid="stColumn"] { min-width: calc(50% - 1rem); flex: 1 1 calc(50% - 1rem); }
  .facts { grid-template-columns: 1fr 1fr; } .facts dd { font-size: 1.8rem; } }
@media (prefers-reduced-motion: reduce) { .leds i.on { animation: none; } }
</style>
""")


@st.cache_data(show_spinner=False)
def load_posts(path):
    df = pd.read_csv(path, encoding="utf-8-sig", parse_dates=["Date"]).dropna(subset=["Date"])
    df[METRICS] = df[METRICS].apply(pd.to_numeric, errors="coerce").fillna(0)
    df["Engagements"] = df[["Likes", "Comments", "Shares", "Saves"]].sum(axis=1)
    df["Rate"] = df["Engagements"] / df["Views"].where(df["Views"] > 0) * 100
    df["Caption"] = df["AI_Generated_Caption"].map({"Yes": "AI caption", "No": "Human caption"})
    return df


def short(n):
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.1f}K" if n >= 1e3 else f"{n:.0f}"


def facts(*items):
    cells = "".join(f"<div><dt>{label}</dt><dd>{value}</dd><small>{note}</small></div>" for label, value, note in items)
    st.html(f'<dl class="facts">{cells}</dl>')


def finding(text):
    st.html(f'<p class="finding">{text}</p>')


def summary(df, by):
    """One row per group. The rate is the average of the post rates, so every post counts the same."""
    return df.groupby(by).agg(Views=("Views", "sum"), Rate=("Rate", "mean"), Posts=("Views", "size"),
                              PerPost=("Views", "mean")).reset_index()


def show(fig, key, height, **layout):
    fig.update_layout(**{
        "height": height, "margin": dict(l=4, r=16, t=28, b=4), "paper_bgcolor": "rgba(0,0,0,0)", "plot_bgcolor": "rgba(0,0,0,0)",
        "font": dict(family="Barlow, sans-serif", size=14, color=SOFT), "showlegend": False, "dragmode": False, "bargap": .42,
        "hoverlabel": dict(bgcolor="#23272b", bordercolor="#4a5157", font=dict(color=INK, size=14)), **layout})
    fig.update_xaxes(gridcolor=LINE, zerolinecolor=LINE, fixedrange=True, automargin=True)
    fig.update_yaxes(gridcolor=LINE, zerolinecolor=LINE, fixedrange=True, automargin=True)
    st.plotly_chart(fig, width="stretch", theme=None, key=key, config={"displayModeBar": False})


def reach_and_rate(df, by, key, colors=None):
    """Views and engagement rate as two charts with the same order of rows. On a phone they stack."""
    s = summary(df, by).sort_values("Views")
    for box, field, title, text in zip(st.columns(2), ("Views", "Rate"), ("Total views", "Average engagement rate"),
                                       (s["Views"].map(short), s["Rate"].map("{:.1f}%".format))):
        fill = s[by].map(colors) if colors else [AMBER if v == s[field].max() else GREY for v in s[field]]
        fig = go.Figure(go.Bar(
            y=s[by], x=s[field], orientation="h", marker=dict(color=fill, cornerradius=4), text=text, textposition="outside",
            textfont=dict(color=INK), cliponaxis=False, customdata=s[["Views", "Rate", "Posts", "PerPost"]],
            hovertemplate="<b>%{y}</b><br>%{customdata[0]:,.0f} views<br>%{customdata[1]:.1f}% engagement rate<br>"
                          "%{customdata[2]} posts, %{customdata[3]:,.0f} views each<extra></extra>"))
        fig.update_xaxes(range=[0, s[field].max() * 1.2], showticklabels=False, showgrid=False)
        fig.update_yaxes(tickfont=dict(color=INK, size=15), ticksuffix="  ", showgrid=False)
        with box:
            st.markdown(title)
            show(fig, f"{key}_{field}", 20 + 42 * len(s), margin=dict(l=4, r=16, t=4, b=4))


def every_post(df, by, key):
    """One dot per post, so the spread is visible and not only the average."""
    st.caption("Engagement rate of each post. The amber bar marks the average.")
    groups = summary(df, by).sort_values("Rate")
    fig = go.Figure()
    for i, g in enumerate(groups.itertuples()):
        posts = df[df[by] == g[1]]
        spread = [((n * .618) % 1 - .5) * .5 for n in range(len(posts))]
        fig.add_scatter(x=posts["Rate"], y=[i + s for s in spread], mode="markers", marker=dict(size=9, color=GREY, opacity=.75, line=dict(width=1, color=SURFACE)),
                        customdata=posts[["Platform", "Product_Featured", "Views"]],
                        hovertemplate="%{customdata[0]}, %{customdata[1]}<br>%{x:.1f}% engagement rate<br>%{customdata[2]:,.0f} views<extra></extra>")
        fig.add_shape(type="line", x0=g.Rate, x1=g.Rate, y0=i - .36, y1=i + .36, line=dict(color=AMBER, width=4))
        fig.add_annotation(x=g.Rate, y=i + .36, text=f"{g.Rate:.1f}%", showarrow=False, yshift=11, font=dict(color=INK, size=15))
    fig.update_yaxes(tickvals=list(range(len(groups))), ticktext=[f"{g[1]}<br>{g.Posts} posts  " for g in groups.itertuples()],
                     tickfont=dict(color=INK, size=15), showgrid=False, zeroline=False, range=[-.6, len(groups) - .3])
    fig.update_xaxes(ticksuffix="%")
    show(fig, key, 90 + 88 * len(groups))


posts = load_posts(CSV)
head = st.container()
first, last = posts["Date"].min().date(), posts["Date"].max().date()

# Nothing picked means everything, so the filters start short and stay readable
boxes = st.container(key="filters").columns(4)
picked = {
    "Platform": boxes[0].multiselect("Platform", sorted(posts["Platform"].unique()), placeholder="All platforms", key="platform"),
    "Product_Featured": boxes[1].multiselect("Product", sorted(posts["Product_Featured"].unique(), key=str.lower), placeholder="All products", key="product"),
    "Campaign": boxes[2].multiselect("Campaign type", sorted(posts["Campaign"].unique()), placeholder="All campaigns", key="campaign"),
}
span = boxes[3].date_input("Date range", (first, last), min_value=first, max_value=last, format="DD.MM.YYYY", key="dates")
start, end = span if len(span) == 2 else (span[0], last)

df = posts[posts["Date"].dt.date.between(start, end)]
for column, values in picked.items():
    if values:
        df = df[df[column].isin(values)]

lit = round(len(df) / len(posts) * 30) or (1 if len(df) else 0)
leds = "".join(f'<i class="on" style="animation-delay:{i * 18}ms"></i>' if i < lit else "<i></i>" for i in range(30))
head.html(f"""
<div class="top">
  <div><h1>Kellermann Command Center</h1><p>Campaign performance, captions and products. All {len(posts)} posts are simulated.</p></div>
  <div class="lamp"><p>{len(df)} of {len(posts)} posts selected</p><div class="leds" aria-hidden="true">{leds}</div></div>
</div>""")

if df.empty:
    st.warning("No posts match these filters. Remove one of them or widen the dates.")
    st.stop()

performance, content, products, raw = st.tabs(["Performance", "Content and AI", "Products", "Raw data"])

with performance:
    facts(("Total views", short(df["Views"].sum()), f"{df['Views'].mean():,.0f} per post"),
          ("Total engagements", short(df["Engagements"].sum()), "Likes, comments, shares and saves"),
          ("Average engagement rate", f"{df['Rate'].mean():.1f}%", "Engagements divided by views"),
          ("Posts analysed", len(df), f"{df['Date'].min():%d %b} to {df['Date'].max():%d %b %Y}"))

    by_platform = summary(df, "Platform").set_index("Platform")
    reach, rate = by_platform["Views"].idxmax(), by_platform["Rate"].idxmax()
    if len(by_platform) > 1:
        lead = f"<b>{reach}</b> brings the most views, {short(by_platform.at[reach, 'Views'])} from {by_platform.at[reach, 'Posts']} posts"
        finding(lead + (", and also the best engagement rate. More posts there are the first thing to try." if reach == rate else
                        f". <b>{rate}</b> has the better engagement rate at {by_platform.at[rate, 'Rate']:.1f}%, so its content is worth copying."))

    st.subheader("Views per week")
    weekly = df.groupby([df["Date"].dt.to_period("W").dt.start_time, "Platform"])["Views"].sum().unstack().sort_index()
    fig = go.Figure()
    for name in weekly:
        fig.add_scatter(x=weekly.index, y=weekly[name], name=name, mode="lines+markers", connectgaps=True,
                        line=dict(color=PLATFORM_COLORS.get(name, GREY), width=2), marker=dict(size=6),
                        hovertemplate="%{y:,.0f} views")
    fig.update_xaxes(hoverformat="Week of %d %b %Y", showgrid=False)
    fig.update_yaxes(tickformat="~s", rangemode="tozero")
    show(fig, "weekly", 360, showlegend=True, hovermode="x unified", legend=dict(orientation="h", y=1.12, x=0, font=dict(color=INK, size=15)))

    st.subheader("Platforms")
    reach_and_rate(df, "Platform", "platforms", PLATFORM_COLORS)
    st.subheader("Campaign types")
    reach_and_rate(df, "Campaign", "campaigns")

    st.subheader("What people do")
    kinds = df[["Likes", "Comments", "Shares", "Saves"]].sum().sort_values()
    fig = go.Figure(go.Bar(y=kinds.index, x=kinds, orientation="h", marker=dict(color=GREY, cornerradius=4), cliponaxis=False,
                           text=(kinds / kinds.sum() * 100).map("{:.0f}%".format), textposition="outside", textfont=dict(color=INK),
                           hovertemplate="<b>%{y}</b><br>%{x:,.0f}<extra></extra>"))
    fig.update_xaxes(showticklabels=False, showgrid=False, range=[0, kinds.max() * 1.12])
    fig.update_yaxes(tickfont=dict(color=INK, size=15), ticksuffix="  ")
    show(fig, "kinds", 210)

with content:
    captions = summary(df, "Caption").set_index("Caption")
    if len(captions) == 2:
        ai, human = captions.at["AI caption", "Rate"], captions.at["Human caption", "Rate"]
        finding(f"Posts with an AI caption reach <b>{ai:.1f}%</b> on average, posts with a human caption <b>{human:.1f}%</b>. "
                f"That is a gap of {abs(ai - human):.1f} points in this simulated data.")
    else:
        finding("The current filters leave only one caption type, so AI and human captions cannot be compared.")
    st.subheader("AI captions and human captions")
    every_post(df, "Caption", "captions")

    st.subheader("Post formats")
    every_post(df, "Post_Type", "formats")

    st.subheader("Format and caption together")
    combos = summary(df, ["Post_Type", "Caption"])
    best = combos.loc[combos["Rate"].idxmax()]
    finding(f"The best combination is <b>{best['Post_Type']} with {'an' if best['Caption'][0] == 'A' else 'a'} {best['Caption']}</b>: {best['Rate']:.1f}% on average from {best['Posts']} posts.")
    grid, count = (combos.pivot(index="Post_Type", columns="Caption", values=v) for v in ("Rate", "Posts"))
    fig = go.Figure(go.Heatmap(z=grid, x=grid.columns, y=grid.index, customdata=count, xgap=3, ygap=3,
                               colorscale=[[0, "#3a2c12"], [1, "#ffbf47"]], showscale=False,
                               hovertemplate="<b>%{y}, %{x}</b><br>%{z:.1f}% from %{customdata} posts<extra></extra>"))
    middle = (grid.min().min() + grid.max().max()) / 2
    for row in grid.index:
        for column in grid.columns:
            if pd.notna(v := grid.at[row, column]):
                fig.add_annotation(x=column, y=row, text=f"<b>{v:.1f}%</b>", showarrow=False, font=dict(color="#120c02" if v > middle else INK, size=16))
    fig.update_xaxes(side="top", tickfont=dict(color=INK, size=15), showgrid=False)
    fig.update_yaxes(tickfont=dict(color=INK, size=15), ticksuffix="  ", showgrid=False)
    show(fig, "grid", 70 + 58 * len(grid))

with products:
    by_product = summary(df, "Product_Featured").set_index("Product_Featured")
    total, each, liked = by_product["Views"].idxmax(), by_product["PerPost"].idxmax(), by_product["Rate"].idxmax()
    facts(("Most views in total", total, f"{short(by_product.at[total, 'Views'])} from {by_product.at[total, 'Posts']} posts"),
          ("Most views per post", each, f"{by_product.at[each, 'PerPost']:,.0f} per post"),
          ("Best engagement rate", liked, f"{by_product.at[liked, 'Rate']:.1f}% on average"))
    if total != each:
        finding(f"<b>{total}</b> leads in total views, helped by {by_product.at[total, 'Posts']} posts. Counted per post, <b>{each}</b> reaches more people.")

    st.subheader("All products")
    reach_and_rate(df, "Product_Featured", "products")

    st.subheader("Reach and response per post")
    fig = go.Figure(go.Scatter(x=by_product["PerPost"], y=by_product["Rate"], mode="markers+text", text=by_product.index, textposition="top center",
                               textfont=dict(color=INK, size=15), cliponaxis=False, customdata=by_product["Posts"],
                               marker=dict(size=15, color=[AMBER if p in (each, liked) else GREY for p in by_product.index]),
                               hovertemplate="<b>%{text}</b><br>%{x:,.0f} views per post<br>%{y:.1f}% engagement rate<br>%{customdata} posts<extra></extra>"))
    fig.update_xaxes(title="Views per post", tickformat=",.0f", nticks=6)
    fig.update_yaxes(title=dict(text="Average engagement rate", standoff=14), ticksuffix="%", nticks=6)
    show(fig, "product_map", 420, margin=dict(l=4, r=40, t=28, b=4))

with raw:
    st.subheader("All posts, most engagements first")
    table = (df.sort_values("Engagements", ascending=False)
             .rename(columns={"Product_Featured": "Product", "Post_Type": "Format", "Rate": "Engagement rate"})
             [["Date", "Platform", "Product", "Format", "Campaign", "Caption", *METRICS, "Engagements", "Engagement rate"]])
    st.dataframe(table, width="stretch", height=560, hide_index=True, column_config={
        "Date": st.column_config.DateColumn(format="DD.MM.YYYY"),
        "Engagement rate": st.column_config.NumberColumn(format="%.1f%%"),
        **{m: st.column_config.NumberColumn(format="localized") for m in [*METRICS, "Engagements"]}})
    st.download_button("Download filtered data as CSV", table.to_csv(index=False).encode("utf-8-sig"), "kellermann_filtered.csv", "text/csv", icon=":material/download:")
