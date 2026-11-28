import streamlit as st
import pandas as pd
import csv, io
from coverage_report import report
from draw_analytics import frequencies
from dashboard_backup import create_backup
from lottery import DATA,GAMES,FIELDS,SOURCES,save,sync
st.set_page_config(page_title='Lottery Intelligence',layout='wide')
st.title('Lottery Intelligence | CodePhrex')
st.caption('Historical research — local archive')
with st.sidebar:
    st.header('Archive protection')
    if st.button('Create database backup', disabled=not (DATA/'draws.sqlite').is_file()):
        try:
            path = create_backup(DATA)
            st.success(f'Backup saved: {path.name}')
        except Exception as e:
            st.error(f'Backup failed: {e}')
game=st.selectbox('Game',GAMES)
if st.button('Sync national sources'):
    for g in SOURCES:
        try: st.success(f'{g}: {sync(g)} source records processed')
        except Exception as e: st.error(f'{g}: {e}')
upload=st.file_uploader('Import normalized historical CSV',type='csv')
if upload and st.button('Import'):
    try:
        reader=csv.DictReader(io.StringIO(upload.getvalue().decode('utf-8-sig')))
        save([tuple(row[k] for k in FIELDS) for row in reader])
        st.success('Imported')
    except Exception as e: st.error(str(e))
p=DATA/(game+'.csv')
if p.exists():
    df=pd.read_csv(p,dtype=str,keep_default_na=False)
    st.metric('Archived drawings',len(df))
    st.dataframe(df,use_container_width=True)
    with st.expander('Descriptive frequency analysis'):
        try:
            stats = frequencies(game, df.to_dict('records'))
            for label, counts in [('Main numbers / digits', stats['main']), ('Bonus balls', stats['bonus'])] + [(f'Digit position {i}', c) for i, c in stats['positions'].items()]:
                if counts:
                    st.subheader(label)
                    st.bar_chart(pd.Series(counts, name='Occurrences').sort_index())
            st.caption('Historical counts only; not a prediction of future draws.')
        except ValueError as e:
            st.error(str(e))
    st.download_button('Export game CSV',p.read_bytes(),p.name,'text/csv')
else: st.info('No local archive yet.')
if (DATA/'master.csv').exists(): st.download_button('Export master CSV',(DATA/'master.csv').read_bytes(),'master.csv','text/csv')
with st.expander('Historical coverage audit'):
    st.caption('Supply a verified schedule for this date window; split windows when rules change.')
    start = st.date_input('Audit start')
    end = st.date_input('Audit end')
    days = st.multiselect('Verified drawing weekdays', list(range(7)), format_func=lambda d: ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][d])
    sessions = st.multiselect('Verified sessions', ['midday','evening'])
    if days and sessions:
        try:
            result, csv_text = report(df.to_dict('records') if p.exists() else [], game, start.isoformat(), end.isoformat(), days, sessions)
            st.metric('Expected drawings observed', f"{result['observed']} / {result['expected']}")
            st.write({k: len(result[k]) for k in ('missing','unexpected','duplicates')})
            st.download_button('Export coverage issues', csv_text, 'coverage-issues.csv', 'text/csv')
        except ValueError as e:
            st.error(str(e))
st.caption('Michigan automatic retrieval and full historical coverage are pending.')
