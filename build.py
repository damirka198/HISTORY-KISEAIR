import re,json
from pathlib import Path

def parse(path,source,kind):
    lines=Path(path).read_text(errors='ignore').splitlines()
    records=[]; i=0
    date_re=re.compile(r'^(?P<date>(?:IV-VII\s*вв?\.?|около\s+\d{3,4}\s*г?\.?|(?:январь|февраль|март|апрель|май|июнь|июль|август|сентябрь|октябрь|ноябрь|декабрь)[а-яё-]*(?:\s+\d{3,4})?|\d{1,2}\s+(?:января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря)\s+\d{3,4}|\d{1,2}[./]\d{1,2}[./]\d{2,4}|\d{3,4}(?:\s*[-–—/]\s*\d{2,4})?(?:\s*гг?\.?)?|\d{1,2}\s*[-–]\s*\d{1,2}\s+\w+\s+\d{3,4}))(?=\s|$)',re.I)
    while i<len(lines):
        raw=lines[i].replace('\u200b','').strip()
        m=date_re.match(raw)
        if not m:
            i+=1; continue
        date=m.group('date').strip().replace('−','–')
        tail=raw[m.end():].strip(' \t—-')
        desc=[]
        if tail: desc.append(tail)
        j=i+1
        while j<len(lines):
            s=lines[j].strip()
            if not s or re.fullmatch(r'\d{1,2}',s):
                if desc: break
                j+=1; continue
            if date_re.match(s): break
            if re.match(r'^(Даты по истории|История России|История всемирная|История зарубежных стран)',s,re.I): break
            desc.append(s); j+=1
        text=' '.join(desc)
        text=re.sub(r'\s+',' ',text).strip()
        text=re.sub(r'\s*\d{1,2}$','',text)
        if len(text)>4 and len(text)<500:
            yearm=re.search(r'(\d{3,4})',date)
            year=int(yearm.group(1)) if yearm else 0
            if kind=='world': section='Всемирная история'
            elif year<1132: section='Древняя Русь'
            elif year<1240: section='Раздробленность Руси'
            elif year<1462: section='Русь и возвышение Москвы'
            elif year<1613: section='Московское государство и Смутное время'
            elif year<1725: section='Россия XVII–начала XVIII века'
            elif year<1801: section='Российская империя XVIII века'
            elif year<1855: section='Россия первой половины XIX века'
            elif year<1894: section='Россия второй половины XIX века'
            elif year<1917: section='Россия начала XX века'
            else: section='Россия в XX веке'
            records.append({'date':date,'event':text,'section':section,'source':source,'kind':kind})
            i=j
        else: i+=1
    # dedupe exact date+event
    out=[]; seen=set()
    for r in records:
        k=(r['date'].lower(),r['event'].lower())
        if k not in seen: seen.add(k); out.append(r)
    return out
r=parse('/mnt/data/history_kiseair_sources/russia.txt','ВСЕ ДАТЫ СМИТАП.pdf','russia')
w=parse('/mnt/data/history_kiseair_sources/world.txt','Даты по Всемирной истории (2).pdf','world')
print('records',len(r),len(w))
for x in r[:20]: print(x['date'],x['event'][:90])
for x in w[:10]: print('W',x['date'],x['event'][:90])
Path('/mnt/data/history_kiseair_sources/data.json').write_text(json.dumps(r+w,ensure_ascii=False),encoding='utf-8')
