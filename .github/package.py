import hashlib, json, pathlib, re, sys, zipfile
P = pathlib.Path
src = P(sys.argv[1]) if len(sys.argv)>1 else P('SFZ/Instruments/VSCO-2')
items = [dict(name='Osiris Piano',icon='piano',folder='Osiris Piano',entry='Programs/01-natural.sfz',
              asset='osiris-v1.0.1/Osiris-Piano.zip',size=490168251,sha256='c8ebadf2da67c68b65c82b233e3d4f535a2079ade094282d16d2ef93b62988f6')]
for patch, name, icon in [('SViolinVib','Violin Vibrato','violin'),('FluteSusVib','Flute Vibrato','flute'),('Glockenspiel','Glockenspiel','bells')]:
    entry = patch+'.sfz'
    text = (src/entry).read_text().replace(chr(92),'/')
    folder = 'VSCO-2 '+name
    base, = re.findall(r'default_path=(.*)', text)
    samples = {base.strip()+n.strip() for n in re.findall(r'sample=(.*)',text)}
    assert samples
    out = P('VSCO-2-'+patch+'.zip')
    with zipfile.ZipFile(out,'w') as z:
        for file in sorted(samples|{entry,'LICENSE','README.md'}):
            assert not P(file).is_absolute() and '..' not in P(file).parts
            z.writestr(zipfile.ZipInfo(folder+'/'+file), (src/file).read_bytes())
    items.append(dict(name=name, icon=icon, folder=folder,entry=entry,asset='vsco-v1.0.0/'+out.name,
                      size=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest()))
P('catalog.json').write_text(json.dumps(items,indent=2)+'\n')
