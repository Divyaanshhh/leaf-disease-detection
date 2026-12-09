"""LeafScope web app. Run: streamlit run streamlit_app.py"""
import html
from datetime import datetime

import altair as alt
import pandas as pd
import streamlit as st
from PIL import Image, ImageOps

from src.advice import advice_for
from src.content import GUIDE, STRINGS
from src.predict import MODELS, LeafModel, split_name

st.set_page_config(page_title="LeafScope", page_icon="🌿", layout="wide")
GREEN, MUTED = "#4ADE80", "#8FB5A0"
st.markdown("""<style>
.stApp {background:radial-gradient(900px 500px at 90% -10%,rgba(74,222,128,.18),transparent 60%),#08140F;}
header[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:1150px; padding-top:3.5rem;}
h1.brand {margin:0; font-size:2.4rem; background:linear-gradient(90deg,#fff,#86EFAC);
 -webkit-background-clip:text; background-clip:text; color:transparent;}
[data-testid="stMetric"], [class*="st-key-card"] {background:rgba(20,45,33,.75);
 border:1px solid #1F4D37; border-radius:18px; padding:18px 20px;}
</style>""", unsafe_allow_html=True)


@st.cache_resource
def load():
    return LeafModel()


def t(key):
    return STRINGS[st.session_state.get("lang_code", "en")][key]


def hero(title, text):
    st.markdown(f'<h1 class="brand">{title}</h1>', unsafe_allow_html=True)
    st.caption(text)


def read_image(source):
    return ImageOps.exif_transpose(Image.open(source)).convert("RGB")


def chart(data, x, y, height=300, fmt="%", color=GREEN):
    bars = alt.Chart(data).mark_bar(color=color, cornerRadiusEnd=6).encode(
        x=alt.X(f"{x}:Q", title=None, axis=alt.Axis(format=fmt)),
        y=alt.Y(f"{y}:N", sort=None, title=None, axis=alt.Axis(labelLimit=260)),
        tooltip=[y, alt.Tooltip(f"{x}:Q", format=".0%" if fmt == "%" else "d")])
    st.altair_chart(bars.properties(height=height, background="transparent")
                    .configure_view(strokeWidth=0)
                    .configure_axis(labelColor=MUTED, gridColor="#1F3A2C", domain=False),
                    width="stretch", theme=None)


def log_entry(name, crop, outcome):
    best = outcome["results"][0]
    st.session_state.setdefault("log", []).append({
        "Time": datetime.now().strftime("%Y-%m-%d %H:%M"), "Photo": name,
        "Plot or field": st.session_state.get("plot", ""), "Crop given": crop or "auto",
        "Plant": best["plant"], "Result": best["condition"] if outcome["sure"] else "Not sure",
        "Closest match": f"{best['plant']}: {best['condition']}",
        "Confidence %": round(best["confidence"] * 100)})


def diagnose():
    model = load()
    hero("LeafScope", t("subtitle"))
    modes = model.evaluation.get("modes", {})
    a, b = st.columns([1, 2])
    crop = a.selectbox(t("crop"), [t("auto")] + model.crops)
    crop = None if crop == t("auto") else crop
    if modes:
        b.caption(f"Choosing the crop raised real-world accuracy from "
                  f"{modes['tta']['accuracy']:.0%} to {modes['crop_tta']['accuracy']:.0%} "
                  f"in testing.")
    st.text_input("Plot or field name (optional, saved in the log)", key="plot",
                  placeholder="e.g. North field, row 3")
    upload_tab, camera_tab = st.tabs([t("upload"), t("camera")])
    upload = upload_tab.file_uploader("Leaf photo", type=["jpg", "jpeg", "png", "webp"])
    with camera_tab:
        camera = st.camera_input("Take a photo") if st.toggle("Turn on camera") else None
    source = camera or upload
    if not source:
        st.info(t("tip"))
        return
    try:
        image = read_image(source)
    except OSError:
        st.error("That file couldn't be read as an image.")
        return
    outcome = model.predict(image, crop=crop)
    best = outcome["results"][0]

    left, right = st.columns(2)
    left.image(image, caption=t("your_photo"), width="stretch")
    right.image(model.heatmap(image, best["index"]), caption=t("heatmap"), width="stretch")

    left, right = st.columns(2)
    with left, st.container(key="card_result"):
        if outcome["sure"]:
            st.subheader(f"{best['plant']}: {best['condition']}")
            st.progress(best["confidence"], f"{t('confidence')} {best['confidence']:.0%}")
        else:
            st.subheader(f"🤔 {t('not_sure')}")
            st.warning(t("not_sure_hint"))
        st.markdown(f"**{t('closest')}**")
        for r in outcome["results"]:
            st.write(f"{r['plant']}: {r['condition']} ({r['confidence']:.0%})")
        if st.button(t("add_log"), key=f"log_{source.name}"):
            log_entry(getattr(source, "name", "camera"), crop, outcome)
            st.toast(t("added"))
    with right, st.container(key="card_advice"):
        st.subheader(t("what_to_do"))
        if outcome["sure"]:
            for line in advice_for(best["class"], st.session_state.get("lang_code", "en")):
                st.markdown(f"- {line}")
        else:
            st.write(t("no_advice"))
        st.caption(t("disclaimer"))


def batch():
    model = load()
    hero("Batch scan", "Check up to 30 photos at once and download the results.")
    a, b = st.columns([1, 2])
    crop = a.selectbox("Crop for all photos", ["Auto-detect"] + model.crops)
    crop = None if crop == "Auto-detect" else crop
    files = st.file_uploader("Leaf photos", type=["jpg", "jpeg", "png", "webp"],
                             accept_multiple_files=True)
    if not files:
        st.info("Upload several leaf photos.")
        return
    if len(files) > 30:
        st.warning("Only the first 30 photos are scanned.")
        files = files[:30]
    rows, outcomes = [], []
    bar = st.progress(0.0, "Scanning...")
    for i, f in enumerate(files):
        try:
            out = model.predict(read_image(f), crop=crop)
        except OSError:
            rows.append({"Photo": f.name, "Result": "Unreadable file", "Confidence %": 0})
            continue
        best = out["results"][0]
        outcomes.append((f.name, out))
        rows.append({"Photo": f.name,
                     "Result": f"{best['plant']}: {best['condition']}" if out["sure"] else "Not sure",
                     "Closest match": f"{best['plant']}: {best['condition']}",
                     "Confidence %": round(best["confidence"] * 100)})
        bar.progress((i + 1) / len(files), f"Scanned {i + 1} of {len(files)}")
    bar.empty()
    table = pd.DataFrame(rows)
    sure = table[~table.Result.isin(["Not sure", "Unreadable file"])]
    unhealthy = sure[~sure.Result.str.endswith("Healthy")]
    a, b, c = st.columns(3)
    a.metric("Photos scanned", len(table))
    b.metric("Diseased (confident)", len(unhealthy))
    c.metric("Not sure", int((table.Result == "Not sure").sum()))
    st.dataframe(table, hide_index=True, column_config={
        "Confidence %": st.column_config.ProgressColumn(min_value=0, max_value=100,
                                                        format="%d")})
    a, b = st.columns(2)
    a.download_button("Download CSV", table.to_csv(index=False), "leafscope_batch.csv",
                      "text/csv", type="primary")
    if b.button("Add all to scouting log"):
        for name, out in outcomes:
            log_entry(name, crop, out)
        st.toast(f"Added {len(outcomes)} photos to the scouting log.")


def report_html(log):
    rows = "".join("<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in r.values())
                   + "</tr>" for r in log.to_dict("records"))
    heads = "".join(f"<th>{html.escape(c)}</th>" for c in log.columns)
    counts = log[log.Result != "Not sure"].Result.value_counts()
    summary = "".join(f"<li>{html.escape(k)}: {v}</li>" for k, v in counts.items())
    return f"""<!doctype html><meta charset="utf-8"><title>LeafScope scouting report</title>
<style>body{{font-family:sans-serif;margin:32px}}table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #ccc;padding:6px;font-size:13px;text-align:left}}th{{background:#e8f5ec}}</style>
<h1>Scouting report</h1><p>Created {datetime.now():%Y-%m-%d %H:%M}. {len(log)} photos checked
by an automated model; confirm important findings with an expert.</p><ul>{summary}</ul>
<table><tr>{heads}</tr>{rows}</table>"""


def scouting_log():
    hero("Scouting log", "Your checks from this session, with a report you can download.")
    if not st.session_state.get("log"):
        st.info("Nothing logged yet. Use “Add to scouting log” after a diagnosis.")
        return
    log = pd.DataFrame(st.session_state.log)
    sure = log[log.Result != "Not sure"]
    a, b, c = st.columns(3)
    a.metric("Photos logged", len(log))
    b.metric("Confident results", len(sure))
    c.metric("Not sure", len(log) - len(sure))
    if len(sure):
        counts = sure.Result.value_counts().rename_axis("Result").reset_index(name="Photos")
        chart(counts, "Photos", "Result", height=max(120, 40 * len(counts)), fmt="d")
    st.dataframe(log, hide_index=True)
    a, b, c = st.columns(3)
    a.download_button("Download CSV", log.to_csv(index=False), "scouting_log.csv", "text/csv")
    b.download_button("Download report (print to PDF)", report_html(log),
                      "scouting_report.html", "text/html", type="primary")
    if c.button("Clear log"):
        st.session_state.log = []
        st.rerun()
    st.caption("The log lives in this browser session and is cleared when you close the app.")


def guide():
    model = load()
    hero("Disease guide", "What each condition looks like and how it spreads.")
    a, b = st.columns(2)
    crop = a.selectbox("Crop", ["All"] + model.crops)
    query = b.text_input("Search", placeholder="e.g. rust, virus, mildew")
    shown = 0
    for name in model.classes:
        plant, condition = split_name(name)
        if crop not in ("All", plant) or query.lower() not in f"{plant} {condition}".lower():
            continue
        cause, symptoms, spread = GUIDE[condition.lower()]
        shown += 1
        with st.expander(f"{plant}: {condition}"):
            st.markdown(f"**Cause:** {cause}  \n**Look for:** {symptoms}  \n**Spreads by:** {spread}")
            st.markdown("**What to do**")
            for line in advice_for(name):
                st.markdown(f"- {line}")
    if not shown:
        st.info("No match.")
    st.caption("Descriptions are general. Symptoms vary by crop, variety and weather.")


def performance():
    model = load()
    hero("How reliable is it?", "Lab photos and real-world photos are tested separately.")
    report, ev = model.report, model.evaluation
    a, b, c = st.columns(3)
    a.metric("Lab photo accuracy", f"{report['field_adapted']['lab']['accuracy']:.1%}")
    b.metric("Real-world accuracy", f"{report['field_adapted']['field']['accuracy']:.1%}")
    c.metric("Real-world, when it answers",
             f"{report['selective_field']['accuracy_when_answered']:.1%}",
             help=f"It answers {report['selective_field']['answered']:.0%} of photos "
                  "and says 'not sure' for the rest.")
    table = pd.DataFrame(
        {label: [report[key]["lab"]["accuracy"] * 100, report[key]["field"]["accuracy"] * 100]
         for key, label in (("lab_only", "Trained on lab photos only"),
                            ("field_adapted", "Adapted with real photos"))},
        index=["Lab test photos", "Real-world test photos"])
    st.bar_chart(table, stack=False, horizontal=True, color=["#64748B", GREEN])
    st.caption(f"Accuracy (%). The real-world test set is small "
               f"({report['sizes']['field_test']} photos), so expect a few points of noise.")
    if not ev:
        return
    st.subheader("Does choosing the crop help?")
    labels = {"plain": "Auto-detect", "tta": "Auto-detect + flip averaging",
              "crop": "Crop chosen", "crop_tta": "Crop chosen + flip averaging"}
    modes = pd.DataFrame([{"Mode": labels[k], "Accuracy": v["accuracy"]}
                          for k, v in ev["modes"].items()])
    chart(modes, "Accuracy", "Mode", height=190)
    st.caption("Flip averaging adds about 2 points, which is within the noise of a "
               "236-photo test set. Knowing the crop is the big gain.")
    left, right = st.columns(2)
    with left:
        st.subheader("Accuracy by condition")
        per = pd.DataFrame(ev["per_class"])
        per["Condition"] = per.plant + ": " + per.condition + " (" + per.n.astype(str) + ")"
        chart(per.sort_values("accuracy")[["Condition", "accuracy"]], "accuracy", "Condition",
              height=40 + 22 * len(per))
    with right:
        st.subheader("Most common mix-ups")
        st.dataframe(pd.DataFrame(ev["top_confusions"]).rename(columns={
            "true": "Actual", "predicted": "Model said", "count": "Photos"}), hide_index=True)
        st.caption("Many mix-ups are between similar-looking diseases of the same crop, "
                   "or the same disease on related crops.")


def supported():
    model = load()
    hero("Supported plants", "The model only knows these. Anything else can be misread.")
    table = pd.DataFrame([split_name(c) for c in model.classes], columns=["Plant", "Condition"])
    st.dataframe(table.groupby("Plant")["Condition"].agg(", ".join).reset_index(),
                 hide_index=True)


if not (MODELS / "metrics.json").exists():
    st.error("No trained model found. See the README.")
else:
    choice = st.sidebar.radio("Language / भाषा", ["English", "हिन्दी"], horizontal=True)
    st.session_state["lang_code"] = "hi" if choice == "हिन्दी" else "en"
    st.navigation([
        st.Page(diagnose, title="Diagnose", icon=":material/eco:", default=True),
        st.Page(batch, title="Batch scan", icon=":material/photo_library:", url_path="batch"),
        st.Page(scouting_log, title="Scouting log", icon=":material/assignment:", url_path="log"),
        st.Page(guide, title="Disease guide", icon=":material/menu_book:", url_path="guide"),
        st.Page(performance, title="Reliability", icon=":material/verified:", url_path="reliability"),
        st.Page(supported, title="Supported plants", icon=":material/list:", url_path="plants"),
    ]).run()
