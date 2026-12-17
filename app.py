from pathlib import Path
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, dash_table

ROOT = Path(__file__).resolve().parent
CREAM, LIGHT, BLUE = '#F5EEDD', '#84B3CE', '#16587B'
WHITE = '#FFFCF5'
PAGES = {'overview':'Overview','preprocessing':'Data Preprocessing','eda':'Exploratory Data Analysis','classification':'Classification','association':'Association Rules'}

def locate(names):
    for name in names:
        for folder in (ROOT, ROOT/'data', ROOT/'results', ROOT/'outputs', ROOT.parent/'data'):
            p = folder/name
            if p.is_file(): return p
        matches = sorted(ROOT.rglob(name))
        if matches: return matches[0]
    return None

def read(names):
    p = locate(names)
    if p is None: return pd.DataFrame(), None
    try: return pd.read_csv(p, sep=None, engine='python'), p
    except Exception: return pd.DataFrame(), p

raw, raw_path = read(['student-por.csv'])
df, data_path = read(['student_clean.csv'])
if df.empty: df, data_path = raw.copy(), raw_path
if 'Performance' not in df and 'G3' in df:
    df['Performance'] = (pd.to_numeric(df.G3, errors='coerce') >= 10).where(pd.to_numeric(df.G3, errors='coerce').notna()).astype('Int64')
if 'Performance' in df:
    df['Outcome'] = df.Performance.astype(str).str.strip().str.lower().map({'1':'Pass','1.0':'Pass','pass':'Pass','0':'Fail','0.0':'Fail','fail':'Fail'})
models, model_path = read(['classification_model_comparison.csv','classification_results.csv','model_results.csv','model_comparison.csv','classification_metrics.csv','model_metrics.csv','classification_comparison.csv'])
performance_rules, performance_path = read(['performance_rules.csv'])
pass_rules, pass_path = read(['pass_rules.csv'])
fail_rules, fail_path = read(['fail_rules.csv'])
rules, rule_path = read(['association_rules.csv','rules.csv','apriori_rules.csv','top_rules.csv'])
items, item_path = read(['frequent_itemsets.csv','apriori_itemsets.csv'])

app = Dash(__name__, title='Student Performance | Data Mining')
server = app.server
app.index_string = '''<!DOCTYPE html><html><head>{%metas%}<title>{%title%}</title>{%favicon%}{%css%}<style>
*{box-sizing:border-box}body{margin:0;background:#F5EEDD;color:#16587B;font-family:Inter,Segoe UI,Arial,sans-serif} .shell{display:flex;min-height:100vh;padding:24px;gap:24px;max-width:1700px;margin:auto}.sidebar{width:248px;flex-shrink:0;background:#16587B;color:#F5EEDD;border-radius:24px;padding:24px 16px;position:sticky;top:24px;height:calc(100vh - 48px);overflow:auto;display:flex;flex-direction:column}.brand{font-size:24px;font-weight:800;letter-spacing:-1px;margin:12px 8px 6px}.sub{font-size:12px;opacity:.8;margin:0 8px 28px;line-height:1.6}.nav{display:block;padding:15px 12px;margin:5px 0;border-radius:12px;color:#F5EEDD;text-decoration:none;font-size:14px;font-weight:600}.nav:hover{background:#ffffff20}.nav.active{background:#F5EEDD;color:#16587B}.main{flex:1;min-width:0}.header{display:flex;justify-content:space-between;align-items:center;gap:14px;margin:4px 0 22px}.header h1{font-size:30px;margin:4px 0;letter-spacing:-1px}.muted{font-size:13px;color:#527487;line-height:1.6}.eyebrow{font-size:11px;font-weight:800;letter-spacing:2px;text-transform:uppercase}.cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:15px;margin:18px 0}.metric{background:#16587B;color:#F5EEDD;border-radius:17px;padding:20px;min-height:128px;box-shadow:0 5px 15px #16587b13}.metric:nth-child(even){background:#84B3CE;color:#123f58}.metric strong{display:block;font-size:34px;margin:12px 0 4px;letter-spacing:-1px}.metric small{font-size:12px;opacity:.85}.panel{background:#FFFCF5;border:1px solid #16587b13;border-radius:18px;padding:20px;margin-bottom:16px;box-shadow:0 4px 16px #16587b09;min-width:0}.panel h3{margin:0 0 10px;font-size:17px}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.filter{min-width:170px}.foot{margin-top:auto;padding:20px 8px 0;font-size:12px;opacity:.8}.notice{padding:16px;background:#84B3CE30;border-radius:12px;line-height:1.6}.Select-control{border-radius:10px!important}.dash-table-container{overflow:auto} @media(max-width:1000px){.cards{grid-template-columns:repeat(2,1fr)}.grid{grid-template-columns:1fr}.sidebar{width:205px}} @media(max-width:680px){.shell{display:block;padding:12px}.sidebar{position:static;width:100%;height:auto;margin-bottom:16px}.nav{display:inline-block;margin:2px;font-size:12px}.sub,.foot{display:none}.header{flex-wrap:wrap}.header h1{font-size:24px}.metric strong{font-size:26px}.panel{padding:12px}}
.chart{display:block;width:100%;flex-shrink:0}.panel:has(.chart){height:auto;min-height:400px;overflow:visible}.grid{align-items:start;grid-auto-rows:auto}.chart .js-plotly-plot,.chart .plot-container{height:100%!important;width:100%} </style></head><body>{%app_entry%}<footer>{%config%}{%scripts%}{%renderer%}</footer></body></html>'''

def metric(label,value,note=''):
    return html.Div([html.Small(label),html.Strong(value),html.Small(note)],className='metric')
def panel(title,*children): return html.Section([html.H3(title),*children],className='panel')
def cards(*children): return html.Div(children,className='cards')
def grid(*children): return html.Div(children,className='grid')
def note(message): return html.Div(message,className='notice')
def source(path): return html.P('Source: '+(path.name if path else 'Not available'),className='muted')
def table(frame,limit=100):
    if frame.empty: return note('No records available.')
    f=frame.head(limit).copy().astype(object).where(pd.notna(frame.head(limit)),None)
    return dash_table.DataTable(data=f.to_dict('records'),columns=[{'name':str(c),'id':str(c)} for c in f],page_size=8,sort_action='native',filter_action='native',style_table={'overflowX':'auto'},style_header={'backgroundColor':LIGHT,'color':BLUE,'fontWeight':'bold'},style_cell={'backgroundColor':WHITE,'color':BLUE,'textAlign':'left','padding':'10px','fontFamily':'inherit','fontSize':12,'maxWidth':300,'overflow':'hidden','textOverflow':'ellipsis'},style_data_conditional=[{'if':{'row_index':'odd'},'backgroundColor':CREAM}])
def graph(fig):
    height = 480 if any(t.type == 'heatmap' for t in fig.data) else 340
    fig.update_layout(template='plotly_white',paper_bgcolor=WHITE,plot_bgcolor=WHITE,font={'color':BLUE,'family':'Segoe UI, Arial'},margin=dict(l=40,r=20,t=25,b=45),height=height,legend_title_text='')
    return dcc.Graph(figure=fig, responsive=True, className='chart', style={'height': f'{height}px', 'minHeight': f'{height}px', 'width': '100%'}, config={'displaylogo':False,'responsive':True})
def counts(data,col):
    a=data[col].value_counts().rename_axis(col).reset_index(name='Students')
    return graph(px.bar(a,x=col,y='Students',color_discrete_sequence=[BLUE]))
def colmatch(frame,*names):
    mapping={str(c).lower().strip().replace(' ','_'):c for c in frame.columns}
    return next((mapping[n] for n in names if n in mapping),None)

app.layout=html.Div([dcc.Location(id='url'),html.Aside([html.Div('◈  STUDENT IQ',className='brand'),html.Div('STUDENT PERFORMANCE\nData Mining Project',className='sub'),html.Div(id='navigation'),html.Div('UCI Student Performance Dataset • Portuguese course',className='foot')],className='sidebar'),html.Main([html.Div([html.Div([html.Div('DATA MINING / ANALYTICS',className='eyebrow'),html.H1(id='page-title')]),html.Div([html.Div('Student outcome',className='muted'),dcc.Dropdown(id='outcome-filter',options=[{'label':x,'value':x} for x in ['All students','Pass','Fail']],value='All students',clearable=False)],id='filter-wrap',className='filter')],className='header'),html.Div(id='content')],className='main')],className='shell')

@app.callback(Output('navigation','children'),Output('page-title','children'),Output('filter-wrap','style'),Output('content','children'),Input('url','pathname'),Input('outcome-filter','value'))
def render(path,outcome):
    page=(path or '/').strip('/') or 'overview'
    if page not in PAGES: page='overview'
    nav=[dcc.Link(('▰  ' if k==page else '◇  ')+v,href='/'+k,className='nav active' if k==page else 'nav') for k,v in PAGES.items()]
    filtered=df if outcome=='All students' or 'Outcome' not in df else df[df.Outcome==outcome]
    d=filtered
    if page in ('overview','eda','preprocessing') and df.empty:
        content=panel('Dataset required',note('Place student_clean.csv or student-por.csv in the project data folder, then restart the app. No sample results are fabricated.'))
    elif page=='overview':
        passed=int((d.Outcome=='Pass').sum()) if 'Outcome' in d else None
        failed=int((d.Outcome=='Fail').sum()) if 'Outcome' in d else None
        rate=f'{passed/(passed+failed):.1%}' if passed is not None and passed+failed else 'N/A'
        charts=[]
        if 'Outcome' in d: charts.append(panel('Performance distribution',graph(px.pie(d.dropna(subset=['Outcome']),names='Outcome',hole=.65,color='Outcome',color_discrete_map={'Pass':BLUE,'Fail':LIGHT}))))
        if 'G3' in d: charts.append(panel('Final grade distribution',graph(px.histogram(d,x='G3',color_discrete_sequence=[BLUE],nbins=21))))
        if 'studytime' in d: charts.append(panel('Study time',counts(d,'studytime')))
        if 'school' in d: charts.append(panel('Students by school',counts(d,'school')))
        content=[cards(metric('Total students',len(d),'Selected records'),metric('Passed',passed if passed is not None else 'N/A'),metric('Failed',failed if failed is not None else 'N/A'),metric('Pass rate',rate,'Known outcomes')),grid(*charts),panel('Dataset preview',source(data_path),table(d,100))]
    elif page=='preprocessing':
        base=df.drop(columns=['Outcome'],errors='ignore')
        content=[cards(metric('Raw records',len(raw) if raw_path else 'N/A'),metric('Loaded records',len(base)),metric('Missing values',int(base.isna().sum().sum())),metric('Duplicate rows',int(base.duplicated().sum()))),panel('Column audit',source(data_path),table(pd.DataFrame({'Column':base.columns,'Type':base.dtypes.astype(str).values,'Missing':base.isna().sum().values,'Unique':base.nunique().values}))),panel('Raw dataset',source(raw_path),table(raw,50))]
    elif page=='eda':
        charts=[]
        for c in ['age','sex','studytime','failures','absences','higher','internet']:
            if c in d:
                fig=px.histogram(d,x=c,color='Outcome' if 'Outcome' in d else None,barmode='group',color_discrete_sequence=[BLUE,LIGHT],color_discrete_map={'Pass':BLUE,'Fail':LIGHT})
                charts.append(panel(c.replace('_',' ').title()+' distribution',graph(fig)))
        nums=d.select_dtypes(include='number')
        if not nums.empty:
            corr=nums.corr(); charts.append(panel('Numerical correlation',graph(go.Figure(go.Heatmap(z=corr.values,x=corr.columns,y=corr.columns,zmin=-1,zmax=1,colorscale=[[0,LIGHT],[.5,WHITE],[1,BLUE]])))))
        content=[source(data_path),grid(*charts)] if charts else note('No supported EDA columns found.')
    elif page=='classification':
        m=colmatch(models,'model','model_name','classifier','algorithm'); a=colmatch(models,'accuracy','test_accuracy')
        content=[panel('Model evaluation',source(model_path),table(models) if not models.empty else note('No classification results found. Export the notebook comparison to outputs/results/classification_model_comparison.csv (Model, Accuracy, Fail Recall), then restart the app.'))]
        if m and a:
            r=colmatch(models,'fail_recall')
            if r:
                content.insert(0,panel('Fail recall comparison',graph(px.bar(models,x=m,y=r,color_discrete_sequence=[LIGHT],range_y=[0,1]))))
            plot=models.copy(); plot[a]=pd.to_numeric(plot[a],errors='coerce'); content.insert(0,panel('Accuracy comparison',graph(px.bar(plot,x=m,y=a,color_discrete_sequence=[BLUE]))))
    else:
        content=[cards(metric('Frequent itemsets',len(items) if item_path else 'N/A'),metric('Association rules',len(rules) if rule_path else 'N/A')),panel('Association rules',source(rule_path),table(rules,100) if not rules.empty else note('Export association_rules.csv with antecedents, consequents, support, confidence and lift.')),panel('Frequent itemsets',source(item_path),table(items,100))]
        s=colmatch(rules,'support'); c=colmatch(rules,'confidence'); l=colmatch(rules,'lift')
        if s and c:
            content.insert(1,panel('Support vs. confidence',graph(px.scatter(rules,x=s,y=c,color=l,hover_data=[k for k in ['antecedents','consequents'] if k in rules],color_continuous_scale=[LIGHT,BLUE]))))
        for title, frame, path in [('Performance rules',performance_rules,performance_path),('Pass rules',pass_rules,pass_path),('Fail rules',fail_rules,fail_path)]:
            if not frame.empty: content.append(panel(title,source(path),table(frame,100)))
    return nav,PAGES[page],{'display':'block' if page in ('overview','eda') else 'none'},content

if __name__=='__main__':
    app.run(debug=False,host='127.0.0.1',port=int(os.environ.get('PORT',8050)))
