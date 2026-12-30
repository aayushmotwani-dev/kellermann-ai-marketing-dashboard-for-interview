"""Runs the dashboard without a browser: python test_app.py"""
import datetime

import pandas as pd
from streamlit.testing.v1 import AppTest

posts = pd.read_csv("kellermann_data.csv", encoding="utf-8-sig")
assert len(posts) == 180 and posts["Platform"].notna().all()


def text(app):
    return " ".join(h.proto.body for h in app.get("html"))


app = AppTest.from_file("app.py", default_timeout=45).run()
assert not app.exception, app.exception
assert "180 of 180 posts" in text(app)
assert "2.3M" in text(app)

# A filter changes the numbers
app.multiselect(key="platform").set_value(["TikTok"]).run()
tiktok = posts[posts["Platform"] == "TikTok"]
assert f"{len(tiktok)} of 180 posts" in text(app)
assert f"{tiktok['Views'].sum() / 1000:.1f}K" in text(app)

# One caption type or one post must not break any page
app.date_input(key="dates").set_value((datetime.date(2024, 1, 3), datetime.date(2024, 1, 3))).run()
assert not app.exception, app.exception
assert "1 of 180 posts" in text(app) and "only one caption type" in text(app)

# No post at all gives a hint instead of an error
app.multiselect(key="platform").set_value(["YouTube"]).run()
assert not app.exception and "No posts match" in app.warning[0].value
print("dashboard ok")
