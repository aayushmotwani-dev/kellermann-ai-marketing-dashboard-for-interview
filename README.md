# Kellermann social media dashboard

I built this dashboard in Python and Streamlit for my working student application at Kellermann GmbH, a maker of motorcycle indicators. It uses 180 simulated posts to compare platforms, products, post formats, and AI-written with human-written captions. The results describe the sample data only.

![Performance tab with key figures and views per week](docs/performance.webp)

## What it shows

Four filters apply everywhere: platform, product, campaign type and date range. The row of lights at the top shows how many of the 180 posts are selected.

| Tab | Content |
| --- | --- |
| Performance | Views, engagements and engagement rate, views per week, platforms and campaign types |
| Content and AI | AI captions against human captions, and the four post formats. Every dot is one post |
| Products | Views and engagement rate of the eight indicator lines |
| Raw data | The filtered posts as a table, with a CSV download |

The sentences above the charts are calculated from the selection, so they change with the filters.

![Engagement rate of every post with AI and human captions](docs/content.webp)

![Views and engagement rate per product](docs/products.webp)

## The data

[kellermann_data.csv](kellermann_data.csv) holds 180 simulated posts from January to June 2024.

| Field | Values |
| --- | --- |
| Platform | Instagram, TikTok, YouTube |
| Product | Atto® DF, Blisk, Jetstream®, Bullet 1000®, Dayron®, BL 1000, Rhombus S, micro S |
| Post type | Image, Reel, Story, Video |
| Campaign | Brand Story, Collab, Community, Product Launch, Seasonal Sale, Tutorial |
| Metrics | Views, likes, comments, shares, saves |
| AI caption | Yes or no |

## Run it

Requires Python 3.10 or newer.

```bash
git clone https://github.com/aayushmotwani-dev/kellermann-ai-marketing-dashboard-for-interview.git
cd kellermann-ai-marketing-dashboard-for-interview
pip install -r requirements.txt
streamlit run app.py
```

It opens at http://localhost:8501. No accounts and no other services are needed.

`python test_app.py` runs the dashboard without a browser, changes the filters and compares the figures with the CSV file.

## Files

| File | Content |
| --- | --- |
| `app.py` | The whole dashboard |
| `test_app.py` | The test |
| `static` | The Barlow typeface (SIL Open Font License) |
| `.streamlit/config.toml` | Colours and fonts |

## License

[MIT](LICENSE) for the code and the simulated data. Kellermann and the product names are trademarks of Kellermann GmbH. This is an application project and not an official product.

---

[Aayush Motwani](https://github.com/aayushmotwani-dev) · [Engineering portfolio](https://aayushmotwani.vercel.app/)
