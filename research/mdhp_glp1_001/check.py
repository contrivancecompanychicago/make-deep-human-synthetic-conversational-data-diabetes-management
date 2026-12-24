from pathlib import Path
import glp1,sqlite3,tempfile,json,csv
with tempfile.TemporaryDirectory() as tmp:
    here=Path(__file__).parent
    root=Path(tmp)/'study'
    repo=here/'data_repo' if (here/'data_repo').exists() else here.parents[1]
    glp1.build(root,repo,here/'inputs')
    j=json.loads((root/'snapshot/study.json').read_text())
    assert len(j['baseline'])==41 and len(j['case_review'])==43
    assert [p['age'] for p in j['inventory'] if p['name']=='Denise Carter']==[67,54]
    assert len(j['missingness'])==145 and len(j['baseline'][0])==29
    for t,rows in j.items():
        with (root/'snapshot'/(t+'.csv')).open() as f:assert len(list(csv.DictReader(f)))==len(rows)
        assert all(x['simulation_status']=='synthetic' for x in rows)
    db=root/'study.sqlite'
    with sqlite3.connect(db) as c:
        assert not c.execute('pragma foreign_key_check').fetchall()
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        assert not j['interview_responses'] and not j['simulated_outcomes']
        before=c.execute('select * from patient_profiles').fetchall()
        glp1.record_turn(db,'Case 01','diet','test','test','2026-12-24',synthetic=True)
        assert c.execute('select count(*) from interview_responses').fetchone()==(1,)
        assert c.execute('select * from patient_profiles').fetchall()==before
    try:glp1.build(root,repo,here/'inputs')
    except FileExistsError:pass
    else:raise AssertionError('overwrite')
    print('All checks passed')
