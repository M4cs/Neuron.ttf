"""Repeat the 3-trial comparison with fresh processes, keeping every sample."""
from pathlib import Path
from statistics import median
import json
from verify import bench,BASE

if __name__=='__main__':
    groups=[bench(BASE) for _ in range(5)]
    assert len({q['input_sha256'] for q in groups})==1
    assert len({q['output_sha256'] for q in groups})==1
    result={'groups':groups}
    for key in ['direct_ns','simd_ns']:
        samples=[t for q in groups for t in q[key]]
        result[key]={'min':min(samples),'median':median(samples),'max':max(samples)}
        print(key,result[key])
    (BASE/'repeats.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8',newline='\n')
