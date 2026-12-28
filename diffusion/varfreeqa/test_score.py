"""Synthetic fixtures only. No model predictions are read."""
from score import GOLD,score
import copy
def reference():
    return [dict(text=r['text'],subjects=r['subjects'][:],verb=r['verb'],place=r['place'],abstain=r['negative']) for r in GOLD]
clean=reference()
check=score(clean)
assert check['overall']['all_requested']['exact']==170 and check['overall']['whole_frame']['exact']==170
assert check['overall']['subject_slots']['n']==277
assert check['pairs']['semantic_changes']==0 and check['pairs']['exact']['both']==20
assert check['negative']['abstain']==30
blank=score([{**r,'abstain':True} for r in clean])
assert blank['overall']['any_useful']['missing']==170 and blank['pairs']['both_abstain']==20
assert len(blank['masked_nonempty_rows'])==170
alter=reference()
alter[0]['subjects'].reverse()
alter[2]['subjects'][1]='roadster'
alter[6]['subjects']=['rabbit']
alter[52]['subjects']=['toad']
alter[55]['subjects'].append('cat')
alter[64]['subjects'][1]='automobile'
alter[198].update(abstain=False,subjects=['teacup'])
alter[199].update(abstain=False)
trial=score(alter)
a=trial['positive_rows']
assert a[0]['subjects_ordered']=='wrong' and a[0]['subjects_unordered']=='exact'
assert a[2]['second']=='approx' and a[2]['all_requested']=='approx'
assert a[6]['second']==a[52]['subjects_unordered']=='missing'
assert a[55]['whole_frame']=='wrong' and a[55]['all_requested']=='exact'
assert a[64]['all_requested']=='exact'
assert trial['negative']['false_positive']==2 and trial['negative']['nonempty_rows']==[198]
assert trial['pairs']['semantic_changes']==3 and trial['pairs']['exact']['second_only']==3
assert trial['pairs']['relaxed']['second_only']==2
alter[0]['text']='different text'
try:score(alter)
except ValueError:pass
else:raise AssertionError('Misaligned prediction accepted')
print('Scorer passed synthetic perfect, blank, mismatch, approximation, duplicate-subject and paired controls.')
