"""Verify the bundled files with Python 3 and Pillow. No game installation required."""
from pathlib import Path
import csv, hashlib, json
from PIL import Image,ImageChops
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'measurements.json').read_text())
def rgb(p):
    with Image.open(p) as im:return im.convert('RGB')
def count(a,b):
    assert a.size==b.size
    diff=ImageChops.difference(a,b).tobytes()
    return sum(bool(r or g or b) for r,g,b in zip(diff[0::3],diff[1::3],diff[2::3]))
for key,entry in data['singleplayer'].items():
    with (root/entry['trace']).open() as f: rows=list(csv.DictReader(f))
    assert len(rows)==entry['export']['frames_written']==145
    assert [int(r['frame']) for r in rows]==list(range(len(rows)))
    assert [int(r['frame']) for r in rows if r['request']=='1']==list(range(23,119))
    assert {r['signal']:int(r['frame']) for r in rows if r['signal']}==entry['signals']
    for name,i in entry['frames'].items():
        p=root/f'{key}-{name}.png'
        assert rgb(p).size==(960,540)
        assert hashlib.sha256(p.read_bytes()).hexdigest()==rows[i]['png_sha256']
    with Image.open(root/f'{key}-encounter.gif') as gif:
        assert gif.n_frames==145
        for i in range(gif.n_frames):
            gif.seek(i)
            gif.load()
            assert gif.info['duration']==50
    print(key,'game frames and GIF OK')
for key,entry in data['fixed_scene_gpu'].items():
    imgs=[rgb(root/'fixed'/f'{key}-{s}.png') for s in ('before','active','dropped')]
    a,b,c=imgs
    if key=='off':ref=imgs
    assert a.size==(320,180)
    assert count(a,b)==entry['changed_pixels_active']>0
    assert count(a,c)==entry['changed_pixels_after_drop']==0
    assert [count(x,y) for x,y in zip(imgs,ref)]==entry['changed_vs_off']
    for im in imgs:assert im.crop((95,42,103,50)).getextrema()==((255,255),)*3
    if key=='order':
        assert [[im.getpixel((x,80))[0] for x in range(96,103)] for im in imgs]==entry['edge_red_y80_x96_to_102']
    print(key,count(a,b),'changed, zero after drop, all marker pixels white')


