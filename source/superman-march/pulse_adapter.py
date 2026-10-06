"""Superman's checked 4/4 and 12/8 notation on four shared pulses per bar.

Written MusicXML is never rewritten to fake a common meter. The existing reader
and engraving stages work in each part's written quarters; only musical event
coordinates are converted to the recording's common pulse timeline.
"""
from copy import deepcopy
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as E

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'app/tools'))
from import_musicxml import import_score as import_xml, read_score


def write(path, value):
    path.write_text(json.dumps(value, indent=2)+'\n')


def measure_clocks(part):
    meter = None
    boundary = Fraction(0)
    result = []
    for measure in part.findall('measure'):
        times = measure.findall('attributes/time')
        if len(times) > 1 or any(t.get('number') for t in times):
            raise ValueError('Superman adapter requires one written meter per part')
        if times:
            meter = tuple(int(times[0].findtext(k)) for k in ('beats','beat-type'))
        if meter not in ((4,4),(12,8)):
            raise ValueError(f'Unreviewed Superman meter: {meter}')
        length = Fraction(meter[0]*4,meter[1])
        result.append(dict(meter=meter, start=boundary, length=length,
                           scale=Fraction(4)/length))
        boundary += length
    return result


def local_events(events):
    """Restore the exact written clock for the existing notation machinery."""
    result = deepcopy(events)
    for event in result:
        event['beat'] = float(Fraction(event['local_measure_beat']) + Fraction(event['local_onset']))
        event['duration'] = float(Fraction(event['local_duration']))
        if 'local_repeat_unit_beats' in event:
            event['repeat_unit_beats'] = event['local_repeat_unit_beats']
    return result


def common_events(events, expanded=False):
    result = deepcopy(events)
    for event in result:
        # Expansion may have created further local note events. Use their new
        # onsets and durations, not the source symbol's inherited metadata.
        scale = Fraction(event['pulses_per_local_quarter'])
        onset = (Fraction(str(event['beat'])) - Fraction(event['local_measure_beat'])
                 if expanded else Fraction(event['local_onset']))
        duration = Fraction(str(event['duration'])) if expanded else Fraction(event['local_duration'])
        event['local_onset'] = str(onset)
        event['local_duration'] = str(duration)
        event['beat'] = float(4*(event['measure']-1) + onset*scale)
        event['duration'] = float(duration*scale)
        if 'repeat_unit_beats' in event:
            event['local_repeat_unit_beats'] = str(event['repeat_unit_beats'])
            event['repeat_unit_beats'] = str(Fraction(str(event['repeat_unit_beats']))*scale)
    return result


def import_pulse_score(path, destination, piece):
    original = read_score(Path(path))
    parts = original.findall('part')
    if len(parts) != len(piece['parts']):
        raise ValueError('Superman part count differs from recipe')
    if piece['beats_per_bar'] != 4:
        raise ValueError('Superman requires four common pulses per bar')
    if piece.get('bar_beats', [4*i for i in range(piece['bars']+1)]) != [4*i for i in range(piece['bars']+1)]:
        raise ValueError('Superman common bar boundaries must be explicit four-pulse bars')
    assets = destination/'assets'
    assets.mkdir(parents=True, exist_ok=True)
    combined = deepcopy(original)
    for part in combined.findall('part'):
        combined.remove(part)
    notes, rests, reports, deferred = [], [], [], []
    removed = Counter()
    with TemporaryDirectory(prefix='superman-parts-', dir=destination) as tmp:
        for pi, part in enumerate(parts):
            clocks = measure_clocks(part)
            if len(clocks) != piece['bars']:
                raise ValueError('Superman part has incomplete measure coverage')
            score = deepcopy(original)
            for other in score.findall('part'):
                score.remove(other)
            plist = score.find('part-list')
            for item in list(plist):
                if item.tag != 'score-part' or item.get('id') != part.get('id'):
                    plist.remove(item)
            score.append(deepcopy(part))
            source = Path(tmp)/f'part-{pi+1}.musicxml'
            source.write_bytes(E.tostring(score, encoding='utf-8', xml_declaration=True))
            local = dict(piece, parts=[piece['parts'][pi]], musicxml_variable_meter=True,
                         bar_beats=[float(c['start']) for c in clocks]+[float(clocks[-1]['start']+clocks[-1]['length'])])
            work = Path(tmp)/f'part-{pi+1}'
            pn, pr = import_xml(source, list(range(piece['bars'])), work, local)
            imported = E.parse(work/'assets/source-score.musicxml').getroot().find('part')
            lookup = {n.get('id'):n for n in imported.findall('measure/note')}
            exact = {}
            divisions = None
            for measure in imported.findall('measure'):
                divisions = int(measure.findtext('attributes/divisions',divisions))
                cursor = onset = Fraction(0)
                for node in measure:
                    duration = Fraction(node.findtext('duration','0'))/divisions
                    if node.tag == 'backup': cursor -= duration
                    elif node.tag == 'forward': cursor += duration
                    elif node.tag == 'note':
                        if node.find('chord') is None: onset = cursor
                        exact[node.get('id')] = (onset,duration)
                        if node.find('chord') is None: cursor += duration
            for event in pn+pr:
                nid = event['id']
                event['id'] = f'n{pi+1}'+nid[2:]
                lookup[nid].set('id', event['id'])
                event['part'] = pi
                clock = clocks[event['measure']-1]
                event.update(local_meter=list(clock['meter']),
                             local_measure_beat=str(clock['start']),
                             local_onset=str(exact[nid][0]),
                             local_duration=str(exact[nid][1]),
                             pulses_per_local_quarter=str(clock['scale']))
            notes.extend(common_events(pn)); rests.extend(common_events(pr))
            combined.append(imported)
            report=json.loads((work/'assets/import-report.json').read_text())
            reports.append(report)
            removed.update(report['removedNonmusicalElements'])
            for mark in report['retainedTremolosForReview']:
                deferred.append(dict(mark,id=f'n{pi+1}'+mark['id'][2:],part=pi))
    E.indent(combined)
    (assets/'source-score.musicxml').write_bytes(E.tostring(combined, encoding='utf-8', xml_declaration=True))
    write(assets/'source-events.json',notes); write(assets/'rests.json',rests)
    write(assets/'piece.json',piece)
    write(assets/'import-report.json',dict(source=Path(path).name, parts=len(parts),
          writtenBars=piece['bars'], performedBars=piece['bars'],
          measureMap=[int(m.get('number')) for m in parts[0].findall('measure')],
          removedNonmusicalElements=dict(removed),retainedTremolosForReview=deferred,
          timingBasis='Four shared pulses per bar; written 4/4 and 12/8 retained',
          partReports=reports))
    return notes, rests


def validate_source(assets, piece):
    """Reuse the independent XML cursor/pitch audit on each written part."""
    from prepare_piece import validate_source as validate_local
    score = E.parse(assets/'source-score.musicxml').getroot()
    if len(score.findall('part')) != len(piece['parts']):
        raise ValueError('Superman MusicXML part count differs from recipe')
    notes = json.loads((assets/'source-events.json').read_text())
    rests = json.loads((assets/'rests.json').read_text())
    all_events = notes+rests
    if len({e['id'] for e in all_events}) != len(all_events):
        raise ValueError('Duplicate Superman event IDs')
    count = 0
    ornaments = []
    with TemporaryDirectory(prefix='superman-audit-', dir=assets.parent) as tmp:
        for pi, part in enumerate(score.findall('part')):
            clocks = measure_clocks(part)
            selected = [e for e in all_events if e['part']==pi]
            # Independently check common timing against retained local values.
            for event in selected:
                clock = clocks[event['measure']-1]
                expected = 4*(event['measure']-1)+Fraction(event['local_onset'])*clock['scale']
                duration = Fraction(event['local_duration'])*clock['scale']
                if abs(float(expected)-event['beat'])>1e-8 or abs(float(duration)-event['duration'])>1e-8:
                    raise ValueError(f'Superman common-pulse mismatch: {event["id"]}')
                if Fraction(event['pulses_per_local_quarter']) != clock['scale']:
                    raise ValueError('Superman meter scale does not match written meter')
            local = dict(piece, parts=[piece['parts'][pi]],
                         bar_beats=[float(c['start']) for c in clocks]+[float(clocks[-1]['start']+clocks[-1]['length'])])
            target = Path(tmp)/str(pi); target.mkdir()
            xml = E.Element('score-partwise'); xml.append(deepcopy(part))
            (target/'source-score.musicxml').write_bytes(E.tostring(xml))
            for filename, rows in [('source-events.json',notes),('rests.json',rests)]:
                converted = local_events([e for e in rows if e['part']==pi])
                for event in converted: event['part']=0
                write(target/filename,converted)
            report=validate_local(target,local)
            count += report['events']
            for ornament in report['ornaments']:
                ornament['part']=pi
                ornament['beat']=4*(ornament['measure']-1)+(ornament['beat']-float(clocks[ornament['measure']-1]['start']))*float(clocks[ornament['measure']-1]['scale'])
                ornaments.append(ornament)
    if count != len(all_events):
        raise ValueError('Superman imported events are outside the part roster')
    return dict(parts=len(piece['parts']),bars=piece['bars'],events=count,ornaments=ornaments)


def prepare_notation(assets):
    """Engrave true written values, then restore common playback coordinates."""
    from prepare_notation import prepare
    with TemporaryDirectory(prefix='superman-notation-', dir=assets.parent) as tmp:
        work=Path(tmp)
        for name in ('source-score.musicxml','piece.json'):
            (work/name).write_bytes((assets/name).read_bytes())
        notes=json.loads((assets/'source-events.json').read_text())
        write(work/'source-events.json',local_events(notes))
        prepare(work)
        restore_local_meter_signatures(work)
        played=common_events(json.loads((work/'score-events.json').read_text()), expanded=True)
        write(assets/'score-events.json',played)
        for name in ('display.musicxml','continuous.svg','continuous.mei','expansion-report.json'):
            (assets/name).write_bytes((work/name).read_bytes())


def anchor_hairpin_endpoints(mei, written):
    """Use exact source note/rest IDs before reloading independent staff meters.

    Verovio can resolve MEI timestamps on the wrong metric grid after a staff
    changes between 4/4 and 12/8. The stamps themselves are in the source
    staff's denominator units. Resolve them against exact XML cursors, retaining
    a source-declared cross-staff stop, never a nearest note approximation.
    """
    uri='http://www.music-encoding.org/ns/mei'
    q=lambda name:'{'+uri+'}'+name
    xmlid='{http://www.w3.org/XML/1998/namespace}id'
    existing={node.get(xmlid) for node in mei.iter()}
    staves={}; clocks={}; notes={}; stops={}; number=0
    for pi,part in enumerate(written.findall('part')):
        part_clocks=measure_clocks(part)
        count=int(part.findtext('measure/attributes/staves','1'))
        local_to_global={s:number+s for s in range(1,count+1)}
        for s,global_staff in local_to_global.items():
            staves[global_staff]=(pi,s);clocks[global_staff]=part_clocks
        number+=count
        divisions=None
        for mi,measure in enumerate(part.findall('measure')):
            divisions=int(measure.findtext('attributes/divisions',divisions))
            cursor=onset=Fraction(0)
            for node in measure:
                duration=Fraction(node.findtext('duration','0'))/divisions
                if node.tag=='backup':cursor-=duration
                elif node.tag=='forward':cursor+=duration
                elif node.tag=='note':
                    if node.find('chord') is None:onset=cursor
                    if node.find('grace') is None and node.get('id') and node.get('id') in existing:
                        staff=local_to_global[int(node.findtext('staff','1'))]
                        notes.setdefault((staff,mi,onset),[]).append(node.get('id'))
                    if node.find('chord') is None:cursor+=duration
                elif node.tag=='direction' and node.find('direction-type/wedge[@type="stop"]') is not None:
                    where=cursor+Fraction(node.findtext('offset','0'))/divisions
                    staff=local_to_global[int(node.findtext('staff','1'))]
                    stops.setdefault((pi,mi,where),set()).add(staff)
    pending=[]
    for mi,measure in enumerate(mei.iter(q('measure'))):
        for mark in measure.findall(q('hairpin')):
            identity=mark.get(xmlid,'unknown')
            if mark.get('startid') and mark.get('endid'):
                continue
            if not(mark.get('tstamp') and mark.get('tstamp2')):
                raise ValueError(f'Superman hairpin has unresolved endpoints: {identity}')
            staffs=mark.get('staff','').split()
            if len(staffs)!=1 or int(staffs[0]) not in staves:
                raise ValueError(f'Superman hairpin has ambiguous source staff: {identity}')
            staff=int(staffs[0]);pi,_=staves[staff];clock=clocks[staff]
            try:
                relative,stamp=mark.get('tstamp2').split('m+')
                end_measure=mi+int(relative)
                start=(Fraction(mark.get('tstamp'))-1)*Fraction(4,clock[mi]['meter'][1])
                end=(Fraction(stamp)-1)*Fraction(4,clock[end_measure]['meter'][1])
            except (ValueError,IndexError,ZeroDivisionError) as exc:
                raise ValueError(f'Superman hairpin has invalid source timestamp: {identity}') from exc
            if not(0<=start<=clock[mi]['length'] and 0<=end<=clock[end_measure]['length']):
                raise ValueError(f'Superman hairpin timestamp is outside its source bar: {identity}')
            begin_pulse=4*mi+start*clock[mi]['scale']
            end_pulse=4*end_measure+end*clock[end_measure]['scale']
            if end_pulse<=begin_pulse:
                raise ValueError(f'Superman hairpin is zero-length or reversed in its source: {identity}')
            # The MEI annotation records only its start staff. A keyboard run
            # may explicitly close on the other staff in the source MusicXML.
            end_staffs=stops.get((pi,end_measure,end),set())
            if len(end_staffs)==1:end_staff=next(iter(end_staffs))
            elif staff in end_staffs or not end_staffs:end_staff=staff
            else:raise ValueError(f'Superman hairpin stop staff is ambiguous: {identity}')
            if end==clock[end_measure]['length']:
                end_measure+=1;end=Fraction(0)
            first=notes.get((staff,mi,start),[])
            last=notes.get((end_staff,end_measure,end),[])
            if not first or not last:
                raise ValueError(f'Superman hairpin needs an exact existing note/rest endpoint: {identity}')
            pending.append((mark,first[0],last[0]))
    # Validate the whole set before changing any annotation.
    for mark,first,last in pending:
        mark.set('startid','#'+first);mark.set('endid','#'+last)
        mark.attrib.pop('tstamp');mark.attrib.pop('tstamp2')
    return len(pending)


def restore_local_meter_signatures(assets):
    """Restore written staff meters that Verovio's MusicXML import drops.

    MEI supports a meterSig in the affected staff layer. The source MusicXML
    supplies every value; no note or duration is changed by this engraving fix.
    """
    import verovio
    uri='http://www.music-encoding.org/ns/mei'
    q=lambda name:'{'+uri+'}'+name
    mei=E.parse(assets/'continuous.mei').getroot()
    written=E.parse(assets/'display.musicxml').getroot()
    anchored_hairpins=anchor_hairpin_endpoints(mei,written)
    for parent in mei.iter():
        for node in list(parent):
            if node.tag==q('meterSig'): parent.remove(node)
        for key in ('meter.count','meter.unit','meter.sym'):
            parent.attrib.pop(key,None)
    first_def=mei.find('.//'+q('scoreDef'))
    staff_defs={int(s.get('n')):s for s in first_def.iter(q('staffDef'))}
    measures=mei.findall('.//'+q('measure'))
    staff=0; count=0
    for part in written.findall('part'):
        clocks=measure_clocks(part)
        number=int(part.findtext('measure/attributes/staves','1'))
        for local_staff in range(number):
            staff+=1
            meter=clocks[0]['meter']
            E.SubElement(staff_defs[staff],q('meterSig'),
                         {'count':str(meter[0]),'unit':str(meter[1]),
                          '{http://www.w3.org/XML/1998/namespace}id':f'sm-meter-s{staff}-m1'})
            count+=1
            for mi,clock in enumerate(clocks[1:],1):
                if clock['meter']==meter: continue
                meter=clock['meter']
                layer=measures[mi].find(q('staff')+f'[@n="{staff}"]/'+q('layer'))
                if layer is None: raise ValueError('Missing staff for Superman meter change')
                layer.insert(0,E.Element(q('meterSig'),
                    {'count':str(meter[0]),'unit':str(meter[1]),
                     '{http://www.w3.org/XML/1998/namespace}id':f'sm-meter-s{staff}-m{mi+1}'}))
                count+=1
    if staff!=len(staff_defs): raise ValueError('Superman engraving staff count differs from source')
    E.register_namespace('',uri)
    tk=verovio.toolkit()
    tk.setOptions({'breaks':'none','pageWidth':60000,'pageHeight':5000,'adjustPageHeight':True,
                   'header':'none','footer':'none','svgViewBox':True,'scale':40,
                   'spacingStaff':12,'spacingSystem':0,'mnumInterval':0})
    tk.resetXmlIdSeed(612)
    if not tk.loadData(E.tostring(mei,encoding='unicode')) or tk.getPageCount()!=1:
        raise ValueError('Superman staff-meter engraving failed')
    svg=E.fromstring(tk.renderToSVG(1))
    empty_labels=0
    for parent in svg.iter():
        for child in list(parent):
            # Hidden tuplet numerals may render as empty groups after MEI
            # loading. They contain no notation to place on the moving score.
            if child.get('class')=='tupletNum' and not len(child):
                parent.remove(child);empty_labels+=1
    E.register_namespace('','http://www.w3.org/2000/svg')
    (assets/'continuous.svg').write_bytes(E.tostring(svg,encoding='utf-8'))
    (assets/'continuous.mei').write_text(tk.getMEI())
    report=json.loads((assets/'expansion-report.json').read_text())
    report['partLocalMeterSignatures']=count
    report['emptyTupletLabelsRemoved']=empty_labels
    report['hairpinsAnchoredToExactSourceEvents']=anchored_hairpins
    write(assets/'expansion-report.json',report)
