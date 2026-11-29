"""Streamlit multipage research laboratory; imports remain session-local."""
import csv
import io
import sqlite3
from lottery import DATA
from powerball_archive import load_powerball_archive
import pandas as pd
import streamlit as st
from powerball_research import (ERAS, era, parse_rows, frequencies, patterns,
    match_probability, repeated_probability, goodness_of_fit, audit_ticket)

st.set_page_config(page_title="Powerball Research | CodePhrex", layout="wide")
st.title("Powerball Research Laboratory")
st.caption("Historical evidence • exact probability • reproducible hypothesis testing")
st.info("Historical patterns do not change the odds of independent fair drawings.")
rules=st.selectbox("Drawing era", list(reversed(ERAS)))
n,m=ERAS[rules]
source=st.radio("Research data source",["Local SQLite archive","Upload historical CSV"],horizontal=True)
rows=[]
try:
    if source=="Local SQLite archive":
        all_rows=load_powerball_archive(DATA/"draws.sqlite")
        if not all_rows:
            st.info("No eligible archived Powerball drawings. Sync from the main page or upload your historical CSV.")
    else:
        upload=st.file_uploader("Import Powerball CSV (draw_date, n1–n6, multiplier)",type="csv")
        all_rows=parse_rows(csv.DictReader(io.StringIO(upload.getvalue().decode("utf-8-sig")))) if upload else []
        st.caption("Uploaded CSV remains session-local; the archive is not changed.")
    if all_rows:
        eligible=[row for row in all_rows if era(row[0])==rules]
        st.caption(f"{len(all_rows):,} validated records across all eras; {len(eligible):,} in selected era.")
        if eligible:
            span=st.date_input("Date window",(eligible[0][0],eligible[-1][0]),
                               min_value=eligible[0][0], max_value=eligible[-1][0],
                               key=f"research_window_{source}_{rules}_{eligible[0][0]}_{eligible[-1][0]}")
            if len(span)==2:
                rows=[row for row in eligible if span[0]<=row[0]<=span[1]]
        else:
            st.warning("No records in this drawing era.")
except (ValueError,UnicodeError,sqlite3.Error,OSError) as exc:
    st.error(f"Cannot load research data: {exc}")

overview, numbers, pattern, probability, hypothesis, historical = st.tabs(
    ["Overview","Number Intelligence","Pattern Lab","Probability Lab","Hypothesis Lab","Historical Audit"])
with overview:
    st.metric("Selected drawings",len(rows))
    st.write(f"Rules: 5 of {n} white balls + 1 of {m} Powerballs")
    if rows:
        st.dataframe(pd.DataFrame([(d,*w,r) for d,w,r in reversed(rows)],
                     columns=["Date","W1","W2","W3","W4","W5","PB"]),use_container_width=True)
with numbers:
    if rows:
        white,red=frequencies(rows,rules)
        for title,counts,expected in [("White balls",white,len(rows)*5/n),
                                      ("Powerballs",red,len(rows)/m)]:
            st.subheader(title)
            df=pd.DataFrame({"Observed":counts}).rename_axis("Number")
            df["Expected"]=expected
            df["Difference"]=df["Observed"]-expected
            st.bar_chart(df[["Observed","Expected"]])
            st.dataframe(df.sort_values("Observed",ascending=False),use_container_width=True)
    else:
        st.caption("Import and select a nonempty date window.")
with pattern:
    if rows:
        odds,pairs,sums=patterns(rows)
        st.subheader("Odd white balls per drawing")
        st.bar_chart(pd.Series({i:odds[i] for i in range(6)},name="Drawings"))
        st.subheader("Most common pairs")
        st.dataframe(pd.DataFrame([{"Pair":f"{a} + {b}","Count":c} for (a,b),c in pairs.most_common(30)]))
        st.subheader("White-ball sum distribution")
        st.bar_chart(pd.Series(sums).value_counts().sort_index())
    else:
        st.caption("Import data to examine patterns.")
with probability:
    k=st.slider("Exact white matches",0,5,5)
    condition=st.radio("Powerball match",["yes","no","any"],horizontal=True)
    count=st.number_input("Independent drawings",min_value=1,max_value=1000000,value=1)
    p=match_probability(k,condition,rules)
    a,b,c=st.columns(3)
    a.metric("Single draw",f"{p:.8%}")
    b.metric("Odds",f"1 in {1/p:,.2f}")
    c.metric("At least once",f"{repeated_probability(p,int(count)):.8%}")
    st.caption("Exact hypergeometric probability × independent Powerball probability.")
with hypothesis:
    st.write("Null hypothesis: uniform ball selection within the selected era.")
    kind=st.radio("Ball pool",["white","red"],horizontal=True)
    simulations=st.slider("Simulations",100,3000,500,100)
    seed=st.number_input("Random seed",value=42,step=1)
    if st.button("Run global frequency test",disabled=not rows):
        with st.spinner("Simulating under the null model"):
            statistic,p=goodness_of_fit(rows,rules,kind,simulations,int(seed))
        st.metric("Monte Carlo p-value",f"{p:.5f}")
        st.write({"test_statistic":statistic,"simulations":simulations,"seed":int(seed)})
        st.caption("Exploratory global test; repeated testing requires multiplicity correction. A small p-value does not demonstrate predictive power.")
with historical:
    ticket=st.multiselect("Five white balls",list(range(1,n+1)),max_selections=5)
    red=st.selectbox("Powerball",list(range(1,m+1)))
    if st.button("Audit historical matches",disabled=not rows or len(ticket)!=5):
        counts=audit_ticket(rows,ticket,red,rules)
        st.dataframe(pd.DataFrame([{"White matches":k,"Powerball matched":r,
            "Observed":counts[k,r],"Expected":len(rows)*match_probability(k,"yes" if r else "no",rules)}
            for k in range(6) for r in (False,True)]))
        st.caption("Retrospective comparison only; selection after viewing data can bias results.")
