"""MDHP-GLP1-001 v0.1 | Synthetic research only. No real records or clinical inference.
Run python glp1.py NEW_FOLDER [--repo ROOT] [--inputs DIR] or import the functions.
"""
import argparse,csv,json,re,sqlite3
from pathlib import Path
from datetime import date
from contextlib import closing

FIELDS='patient_id age sex race_ethnicity community_area diabetes_status obesity_status height_cm weight_kg bmi fasting_glucose_mg_dl hba1c_percent glp1_medication_status medication_history dietary_fiber_g_day protein_g_day daily_water_ml appetite_score satiety_score gastrointestinal_symptoms food_insecurity_status monthly_food_budget_usd monthly_supplement_budget_usd gummy_acceptance_score flavor_preference supplement_adherence interview_date data_source simulation_status'.split()
TOPICS=['diet','diabetes','medications','appetite_satiety','gi_symptoms','shopping_transport','affordability','supplements','flavor_texture','willingness']
SCENARIOS=['Usual dietary habits','Nutritional gummy scenario','Prescribed GLP-1 medication scenario','Prescribed GLP-1 medication and nutritional gummy scenario']
TABLES={
'patient_profiles':'patient_id cohort original_id name age sex gender_label race_ethnicity community_area area_id source_history',
'medical_history':'patient_id diabetes_status obesity_status height_cm weight_kg bmi fasting_glucose_mg_dl hba1c_percent gastrointestinal_symptoms',
'dietary_assessments':'patient_id dietary_fiber_g_day protein_g_day daily_water_ml appetite_score satiety_score food_insecurity_status monthly_food_budget_usd',
'medication_history':'patient_id glp1_medication_status medication_history',
'interview_responses':'response_id patient_id interview_date topic question answer',
'gummy_preferences':'patient_id monthly_supplement_budget_usd gummy_acceptance_score flavor_preference texture_preference supplement_adherence',
'simulated_study_groups':'group_id scenario',
'simulated_outcomes':'patient_id group_id track endpoint value unit assumption_id',
'assumptions':'assumption_id patient_id track description',
'track_b':'ingredient exposure_unit response_endpoint evidence_reference review_state',
'case_review':'candidate_id reason raw_profile',
'context_sources':'resource use_limit'}
NUM=set('height_cm weight_kg bmi fasting_glucose_mg_dl hba1c_percent dietary_fiber_g_day protein_g_day daily_water_ml appetite_score satiety_score monthly_food_budget_usd monthly_supplement_budget_usd gummy_acceptance_score value'.split())
def add(c,t,src,**d):
    d.update(data_source=src,simulation_status='synthetic')
    assert set(d)<=set(TABLES[t].split()+['data_source','simulation_status'])
    c.execute(f"INSERT INTO {t} ({','.join(d)}) VALUES ({','.join('?' for _ in d)})",tuple(d.values()))

def build(target,repo,inputs=None):
    ds=Path(repo)/'dataset'
    bios=re.split(r'(?m)^Persona No\. ',(ds/'personas/personas_bios.txt').read_text())[1:]
    meta=json.loads((ds/'personas/personas_metadata.json').read_text())
    dialogs=re.split(r'\n\s*\n',(ds/'dialogues/raw_conversations.txt').read_text().strip())
    assert len(bios)==16 and len(dialogs)==256, 'Review changed dataset before import'
    target=Path(target)
    target.mkdir(parents=True,exist_ok=False)
    with closing(sqlite3.connect(target/'study.sqlite')) as c, c:
        c.execute('pragma foreign_keys=on')
        for t,cols in TABLES.items():
            defs=[]
            for i,k in enumerate((cols+' data_source simulation_status').split()):
                ty='INTEGER' if k in ('response_id','age','area_id') else 'REAL' if k in NUM else 'TEXT'
                if i==0 and t!='simulated_outcomes': ty+=' PRIMARY KEY'
                if k=='patient_id' and t!='patient_profiles':ty+=' REFERENCES patient_profiles(patient_id)'
                if t=='simulated_outcomes' and k in ('group_id','assumption_id'):
                    ty+=' NOT NULL REFERENCES '+('assumptions' if k=='assumption_id' else 'simulated_study_groups')+'('+k+')'
                if k=='simulation_status':ty+=" NOT NULL CHECK(simulation_status='synthetic')"
                defs.append(k+' '+ty)
            c.execute(f"CREATE TABLE {t} ({','.join(defs)})")
        def profile(pid,cohort,src,**values):
            for t in ('patient_profiles','medical_history','dietary_assessments','medication_history','gummy_preferences'):
                d={k:v for k,v in dict(values,cohort=cohort).items() if k in TABLES[t].split()}
                add(c,t,src,patient_id=pid,**d)
        for s in bios:
            n,g,e,name=re.match(r'(\d+) \(([^,]+), ([^,]+), (.+)\)',s).groups()
            age=int(re.search(r'(\d+)-year-old|aged (\d+)',s.splitlines()[1])[0].replace('aged ','').split('-')[0])
            med=re.findall(r'[^.!?\n]*(?:medication|insulin|medicine)[^.!?\n]*[.!?]?',s,re.I)
            height={3:180,5:157.48,6:167.64,8:182.88,9:162.56,10:175,11:163,12:187.96,13:167.64,14:163,15:177.8,16:173}.get(int(n))
            weight={3:87,5:81.6466266,11:80,14:88,16:80}.get(int(n))
            profile('NL-'+n.zfill(2),'NL','personas_bios.txt #'+n,original_id='Persona No. '+n,name=name,age=age,gender_label=g,race_ethnicity=e,diabetes_status='Type 2 diabetes',height_cm=height,weight_kg=weight,medication_history=' '.join(med).strip() or None,source_history='Persona No. '+s)
        for i,x in enumerate(meta,1):
            add(c,'case_review','personas_metadata.json',candidate_id=f'META-{i:02}',reason='Unlinked metadata variant. No stable biography key.',raw_profile=json.dumps(x,ensure_ascii=False))
        if inputs:
            root=Path(inputs)
            with (root/'focus.csv').open() as f:
                for x in csv.DictReader(f):
                    dx=x['fictional_condition_history'].lower()
                    profile(x['synthetic_id'],'Focus','Synthetic_Personas.csv + rehearsal names',original_id=x['synthetic_id'],age=int(x['age']),community_area=x['area'],area_id=int(x['area_id']),name=NAMES[int(x['synthetic_id'][-2:])-1],obesity_status='Yes' if 'obesity' in dx else None,diabetes_status='Prediabetes' if 'prediabetes' in dx else 'Type 2 diabetes' if 'type 2' in dx else None,source_history=json.dumps(x,ensure_ascii=False))
            guide=(root/'guide.md').read_text()
            for i in range(1,17):
                pid=f'SYN-CHI-{i:02}'
                notes='\n'.join(l for l in guide.splitlines() if l.startswith('**'+pid+':'))
                profile(pid,'Chicago roster','DEEP Human Chat Too study guide | group template',original_id=pid,race_ethnicity=['African American','Latinx','Southeast Asian','White'][(i-1)//4],diabetes_status='Type 2 diabetes',source_history=notes or None)
            profile('Case 01','Intake','Prior synthetic intake | Nov 30 and Dec 23',original_id='Case 01',name='Denise Carter',age=54,gender_label='woman',race_ethnicity='African American',community_area='Austin',diabetes_status='Diabetes, type unspecified',source_history='Fictional Trilogy Wellness Incorporated setting. Prior line: “Hi. I missed my last diabetes appointment, and I’m not sure who I’m supposed to call now. I’d like to get back on track.”')
        for code,title in zip('ABCD',SCENARIOS):
            add(c,'simulated_study_groups','protocol scenario only',group_id=code,scenario=title)
        for resource,limit in [('Chicago Health Atlas API','Aggregate context only. No individual attribution.'),('Temple of TRANCE','Future activity context'),('TRANCEFormation Model Notebook','Research questions only'),('MUCHA Foods and Grocery','Shopping prompts'),('Nourished','Personalization concept only')]:
            add(c,'context_sources','protocol reference only',resource=resource,use_limit=limit)
        c.execute('CREATE VIEW inventory AS SELECT p.*,m.diabetes_status,m.obesity_status FROM patient_profiles p JOIN medical_history m USING(patient_id)')
        col=[]
        for k in FIELDS:
            if k=='interview_date':col.append('(SELECT max(interview_date) FROM interview_responses r WHERE r.patient_id=p.patient_id) AS interview_date')
            else:col.append(next(a for a,t in zip('pmdug',list(TABLES)[:4]+['gummy_preferences']) if k in (TABLES[t]+' data_source simulation_status').split())+'.'+k)
        c.execute('CREATE VIEW baseline AS SELECT '+','.join(col)+' FROM patient_profiles p JOIN medical_history m USING(patient_id) JOIN dietary_assessments d USING(patient_id) JOIN medication_history u USING(patient_id) JOIN gummy_preferences g USING(patient_id)')
    export(target/'study.sqlite',target/'snapshot')

NAMES=['Patricia Williams','Robert Johnson','Denise Carter','Charles Henderson','Lorraine Jackson','Evelyn Brooks','Samuel Davis','Gloria Martinez']
def record_turn(db,pid,topic,question,answer,day,*,synthetic=False):
    if synthetic is not True or topic not in TOPICS or not all(x.strip() for x in (question,answer)):
        raise ValueError('Confirm a single fictional turn with a recognized topic')
    with closing(sqlite3.connect(Path(db).resolve().as_uri()+'?mode=rw',uri=True)) as c,c:
        c.execute('pragma foreign_keys=on')
        add(c,'interview_responses','manual rehearsal',patient_id=pid,topic=topic,question=question,answer=answer,interview_date=date.fromisoformat(day).isoformat())

def export(db,out):
    out=Path(out);out.mkdir(exist_ok=False)
    data={}
    def write(t,cols,rows):
        data[t]=rows
        with (out/(t+'.csv')).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(rows)
    with closing(sqlite3.connect(Path(db).resolve().as_uri()+'?mode=ro',uri=True)) as c:
        c.row_factory=sqlite3.Row
        for t in [*TABLES,'inventory','baseline']:
            cur=c.execute('SELECT * FROM '+t)
            write(t,[d[0] for d in cur.description],[dict(r) for r in cur])
    report=[]
    for cohort in ['All']+sorted({r['cohort'] for r in data['inventory']}):
        ids={r['patient_id'] for r in data['inventory'] if cohort in ('All',r['cohort'])}
        for k in FIELDS:
            missing=sum(r[k] is None for r in data['baseline'] if r['patient_id'] in ids)
            report.append(dict(cohort=cohort,field=k,rows=len(ids),missing=missing,present=len(ids)-missing,simulation_status='synthetic'))
    write('missingness',list(report[0]),report)
    (out/'study.json').write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('new_folder');a.add_argument('--repo',default='.');a.add_argument('--inputs',default=str(Path(__file__).parent/'inputs'))
    args=a.parse_args()
    build(args.new_folder,args.repo,args.inputs)
