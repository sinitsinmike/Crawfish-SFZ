"""Build independent VSCO-2 patches, retaining the original SFZ relative paths."""
from pathlib import Path
import hashlib, json, sys, zipfile

src = Path(sys.argv[1]) if len(sys.argv)>1 else Path('SFZ/Instruments/VSCO-2')
catalog = Path('catalog.json')
items = [r for r in json.loads(catalog.read_text()) if not r['asset'].startswith('vsco-v1.1.0/')]
existing = {r['entry'] for r in items}
out = Path('packages')
out.mkdir(exist_ok=True)
instruments = {
    'SViolin':'Solo Violin','ViolinEns':'Violins','ViolaEns':'Violas','CelloEns':'Cellos',
    'FHorn':'French Horn','GM-StylePerc':'GM Percussion','VSUpright1':'VS Upright 1',
    'UprightPiano':'Upright Piano','TubularBells':'Tubular Bells','TimpaniRolls':'Timpani Rolls',
    'Contrabass':'Contrabass','Bassoon':'Bassoon','Flute':'Flute','Trombone':'Trombone',
    'Trumpet':'Trumpet','Tuba':'Tuba','Clarinet':'Clarinet','Oboe':'Oboe','Piccolo':'Piccolo',
    'Organ':'Organ'}
art = {'-KS':'KS','Pizz':'Pizz.','Spic':'Spiccato','Trem':'Tremolo','Stac':'Staccato',
       'Sus':'Sustain','SusNV':'Non-vib.','Vib':'Vibrato','SusVB':'Vibrato','SusVib':'Vibrato',
       'SusVB-Quiet':'Soft Vib.','SusVib-Quiet':'Soft Vib.','Vib-Quiet':'Soft Vib.',
       'ExpVib':'Expressive','Mute':'Muted','StraightMuteSus':'Straight Mute',
       'HarmonMuteSus':'Harmon','Quiet':'Soft','QuietPedal':'Soft Pedal','Loud':'Loud','LoudPedal':'Loud Pedal','':''}
def label(stem):
    for key, name in instruments.items():
        if stem.startswith(key):
            return (name+' '+art[stem[len(key):]]).strip()
    return stem

def paths(sfz):
    base = ''
    samples = set()
    for line in sfz.read_text().splitlines():
        line = line.strip().replace(chr(92),'/')
        if line.startswith('default_path='):
            base = line.split('=',1)[1]
        if line.startswith('sample='):
            path = base+line.split('=',1)[1]
            assert path.endswith('.wav') and not Path(path).is_absolute() and '..' not in Path(path).parts
            samples.add(path)
    assert samples
    return samples

for f in sorted(src.glob('*.sfz')):
    if f.name in existing:
        continue
    samples = paths(f)
    name = label(f.stem)
    folder = 'VSCO-2 '+name
    icon = {'Strings':'violin','Brass':'flute','Woodwinds':'flute','Keys':'piano'}.get(min(samples).split('/')[0],'bells')
    archive = out/('VSCO-2-'+f.stem+'.zip')
    with zipfile.ZipFile(archive,'w') as z:
        for rel in sorted(samples|{f.name,'LICENSE','README.md'}):
            z.writestr(zipfile.ZipInfo(folder+'/'+rel),(src/rel).read_bytes())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
    items.append(dict(name=name,icon=icon,folder=folder,entry=f.name,asset='vsco-v1.1.0/'+archive.name,
                      size=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest()))
assert len(items)==len({i['folder'].casefold() for i in items})==len({i['asset'] for i in items})==76
assert {f.name for f in src.glob('*.sfz')}=={i['entry'] for i in items if i['asset'].startswith('vsco-')}
catalog.write_text(json.dumps(items,indent=2)+'\n')
print('Catalog:',len(items),'entries')
