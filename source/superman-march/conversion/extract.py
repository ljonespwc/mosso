from pathlib import Path
import re,json

ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'source/superman-march/reference/braille-orch-superman-march.brf'
letters=str.maketrans('abcdefghij','1234567890')
sections=[]; section=None; part=None
for line_no,line in enumerate(SRC.read_text().splitlines(),1):
    heading=re.fullmatch(r'\s{5,}7?#([a-j]+)7?\s*',line)
    if heading and 0 < int(heading[1].translate(letters)) <= 124:
        section={'bar':int(heading[1].translate(letters)),'line':line_no,'parts':{}}
        sections.append(section);part=None
    elif section is not None:
        match=re.match(r"^>((?:picc|fl|ob|cl|bcl|bsn|hn|tpt|tbn|btbn|tuba|timp|trgl|cym|glk|vib|sdr|hp|pno|vln|vla|vc|db)[0-9]*)'(.*)$",line)
        if match:
            part=match[1]
            if part in section['parts']:raise ValueError((line_no,part))
            section['parts'][part]={'line':line_no,'raw':match[2]}
        elif part and line.startswith('  ') and line.strip() and not line.lstrip().startswith(','):
            section['parts'][part]['raw']+='\n'+line.strip()
        else:part=None
for i,section in enumerate(sections):
    section['count']=(sections[i+1]['bar']-section['bar']) if i+1<len(sections) else 1
(Path(__file__).parent/'inventory.json').write_text(json.dumps(sections,indent=2)+'\n')
print(len(sections), 'sections;', sorted({p for s in sections for p in s['parts']}))

def cleaned(raw):
    # Temporary decoder trial only: retain raw in inventory; these marks are
    # removed from trial input, never asserted as complete musical conversion.
    s=raw.translate(str.maketrans('`{|}~','@[\\]^')).replace('"\n','').replace('\n','')
    s=re.sub(r'>7[^>]*7', '', s)
    for text in ['>senza mute>','>straight mute>','>tbn4 btbn43 soli>']:
        s=s.replace(text,'')
    s=re.sub(r">div' a#[a-j]>", '', s)
    s=re.sub(r'>9[a-z]+', '', s)
    s=re.sub(r'>[a-z]+[0-9]+>', '', s)
    # Textual directions, dynamics, wedge start/end codes and termination dots.
    s=re.sub(r">(?:[a-z]+|[34])'?",'',s)
    # Strong accent is unsupported by BMC; removing articulation does not
    # change pitches or durations in this isolated conversion trial.
    s=s.replace(';8','').replace('<l','')
    s=re.sub(r'\^[bl1]+', '', s)
    return s.strip()

if __name__=='__main__':
    for id,start,end,key,meter in [('hn1',38,46,'%', '#ab8'),('fl1',38,46,'','#ab8')]:
        lines=[key+meter]
        for sec in sections:
            if start<=sec['bar']<=end:
                raw=sec['parts'].get(id,{'raw':'m'})['raw']
                s=cleaned(raw)
                s=re.sub(r'^%*','',s)
                if '#' in s[:5]:
                    m=re.match(r'(#(?:d4|ab8))\s*',s)
                    if m:
                        if lines[-1] != key+m[1]:lines.append(key+m[1])
                        s=s[m.end():]
                lines.append('  '+s)
        lines[-1]+='<k'
        (Path(__file__).parent/(id+'-fixture.brf')).write_text('\n'.join(lines).upper()+'\n')
