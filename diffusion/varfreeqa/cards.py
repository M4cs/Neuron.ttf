"""Blank sheets for a visual read followed by a separate text comparison."""
import csv,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
freeze=json.loads((HERE/'freeze.json').read_text())
for split in ['calibration','held']:
    d=freeze[split]
    seed=freeze['sha256'][split+'.json']
    def code(i):return hashlib.sha256((seed+'-'+str(i)).encode()).hexdigest()[:12]
    order=sorted(range(d['n']),key=code)
    with (HERE/(split+'-visual.csv')).open('w',encoding='utf8',newline='') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow(['blind_id','first_visible_subject','second_visible_subject','visible_action','visible_place','pose_and_contact','occlusion_and_lighting','other_visible_details','uncertainty'])
        for i in order:w.writerow([code(i)]+['']*8)
    with (HERE/(split+'-ratings.csv')).open('w',encoding='utf8',newline='') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow(['blind_id','row_zero_based','first_subject','second_subject','action_or_relation','setting','other_supported_count','other_requested_count','contradiction','negative_result','routing_notes','visual_notes'])
        for i in order:w.writerow([code(i),i]+['']*10)
print('Blank blinded viewing cards and manual rating keys created.')
