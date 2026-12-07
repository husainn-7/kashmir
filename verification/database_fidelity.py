import json
import sqlite3
import hashlib
from pathlib import Path
from collections import Counter,defaultdict

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT / 'data/database/kashmir.db'

def dump(v):
    return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))

def sha(v):
    return hashlib.sha256(v).hexdigest()

def status(t):
    if not isinstance(t,str) or not t.strip():
        return 'EMPTY_OR_INVALID'
    if chr(65533) in t:
        return 'CORRUPTED_UNICODE'
    return 'STRUCTURALLY_USABLE_UNVERIFIED'

def main():
    conn=sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)
    conn.row_factory=sqlite3.Row
    errors=[]
    checked=0
    grades_checked=0
    files=conn.execute('SELECT * FROM source_files ORDER BY id').fetchall()
    for f in files:
        raw=(ROOT / f['relative_path']).read_bytes()
        if sha(raw)!=f['sha256']:
            errors.append(dict(file=f['relative_path'],issue='FILE_HASH_MISMATCH'))
        original=json.loads(raw.decode('utf-8-sig'))['hadiths']
        rows=conn.execute('SELECT * FROM source_records WHERE file_id=? ORDER BY source_index',(f['id'],)).fetchall()
        if len(original)!=len(rows) or len(original)!=f['record_count']:
            errors.append(dict(file=f['relative_path'],issue='COUNT_MISMATCH'))
        grades=defaultdict(list)
        for g in conn.execute('SELECT g.* FROM scholarly_grades g JOIN source_records r ON r.id=g.record_id WHERE r.file_id=? ORDER BY g.record_id,g.grade_index',(f['id'],)):
            grades[g['record_id']].append(g)
        field='arabic' if f['language']=='mul' else 'text'
        for i,r in enumerate(original):
            if i>=len(rows):
                errors.append(dict(file=f['relative_path'],index=i,issue='MISSING_RECORD'))
                continue
            row=rows[i]
            text=r.get(field)
            expected=dump(r)
            checks={'INDEX':row['source_index']==i,'JSON':row['original_json']==expected,'HASH':row['record_sha256']==sha(expected.encode('utf-8')),'TEXT':row['original_text']==(text if isinstance(text,str) else None),'STATUS':row['text_status']==status(text),'HADITH_NUMBER':row['hadith_number']==dump(r.get('hadithnumber',r.get('idInBook'))),'ARABIC_NUMBER':row['arabic_number']==dump(r.get('arabicnumber')),'REFERENCE':row['original_reference']==dump(r.get('reference',r.get('chapterId')))}
            for key,ok in checks.items():
                if not ok:
                    errors.append(dict(file=f['relative_path'],index=i,issue=key+'_MISMATCH'))
            expected_grades=r.get('grades')
            expected_grades=expected_grades if isinstance(expected_grades,list) else []
            actual_grades=grades[row['id']]
            expected_values=[(j,dump(g),g.get('name') if isinstance(g,dict) else None,g.get('grade') if isinstance(g,dict) else None) for j,g in enumerate(expected_grades)]
            actual_values=[(g['grade_index'],g['original_json'],g['scholar'],g['grade']) for g in actual_grades]
            if expected_values!=actual_values:
                errors.append(dict(file=f['relative_path'],index=i,issue='GRADING_MISMATCH'))
            grades_checked+=len(expected_grades)
            checked+=1
        print(f['relative_path'],len(rows),'records inspected',flush=True)
    integrity=conn.execute('PRAGMA integrity_check').fetchall()
    foreign=conn.execute('PRAGMA foreign_key_check').fetchall()
    total=conn.execute('SELECT COUNT(*) FROM source_records').fetchone()[0]
    grade_total=conn.execute('SELECT COUNT(*) FROM scholarly_grades').fetchone()[0]
    if checked!=total:
        errors.append(dict(issue='GLOBAL_RECORD_COUNT_MISMATCH'))
    if grades_checked!=grade_total:
        errors.append(dict(issue='GLOBAL_GRADING_COUNT_MISMATCH'))
    if [r[0] for r in integrity]!=['ok'] or foreign:
        errors.append(dict(issue='DATABASE_INTEGRITY_FAILURE'))
    report=dict(files_checked=len(files),records_checked=checked,grading_entries_checked=grades_checked,errors=errors,fidelity_status='PASSED' if not errors else 'FAILED',religious_verification='PENDING',release_status='BLOCKED')
    (ROOT / 'logs/database_fidelity.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print()
    print('KASHMIR - DATABASE FIDELITY AUDIT')
    print('Files checked:',len(files))
    print('Records checked:',checked)
    print('Grading entries checked:',grades_checked)
    print('Errors:',len(errors))
    print('Error categories:',dict(Counter(e['issue'] for e in errors)))
    print('Fidelity status:',report['fidelity_status'])
    print('Religious verification: PENDING')
    print('Production release: BLOCKED')
    conn.close()
    if errors:
        raise SystemExit(1)

if __name__=='__main__':
    main()
