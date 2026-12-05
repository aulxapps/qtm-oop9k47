#!/usr/bin/env python3
"""Read-only First 500 Words fact lookup regression check.

Parses the actual WordBook.swift table, mirrors the runtime's lowercased *displayed
word* lookup (not asset-ID slug), and rejects missing, empty or ambiguous facts.
If the Swift table/lookup representation changes, fail closed rather than silently
checking fewer words. No source mutation. Python 3 standard library only.
"""
from __future__ import annotations
import argparse, collections, json, re, sys
from pathlib import Path
BASE=Path('PoopMachine/Wonderverse')
WORD_BOOK=BASE/'Logic/WordBook.swift'
FACTS=BASE/'Learning/VocabularyFacts.json'
NARRATOR=BASE/'Learning/LearningNarrator.swift'
SCENE=BASE/'Games/FirstWordsScene.swift'
STRING=r'"(?:[^"\\]|\\(?:u\{[0-9a-fA-F]+\}|.))*"'
ROW=re.compile(r'^\s*\(\s*('+STRING+r')\s*,\s*('+STRING+r')\s*,\s*('+STRING+r')\s*,\s*('+STRING+r')\s*\)\s*,?\s*(?://.*)?$')
TABLE_START=re.compile(r'^\s*private\s+static\s+let\s+table:\s*\[\(id:\s*String,\s*title:\s*String,\s*icon:\s*String,\s*words:\s*String\)\]\s*=\s*\[\s*$',re.MULTILINE)
TABLE_END=re.compile(r'^\s*\]\s*(?://.*)?$',re.MULTILINE)
def decode_string(s):
    # Swift regular string literal escapes used by this table. Reject unsupported
    # escapes/interpolation instead of approximating runtime values.
    body=s[1:-1];out=[];i=0
    while i<len(body):
        c=body[i];i+=1
        if c!='\\':out.append(c);continue
        if i>=len(body):raise ValueError('truncated Swift escape')
        c=body[i];i+=1
        simple={'"':'"','\\':'\\','n':'\n','r':'\r','t':'\t','0':'\0',"'":"'"}
        if c in simple:out.append(simple[c]);continue
        if c=='u' and i<len(body) and body[i]=='{':
            j=body.find('}',i+1)
            if j<0:raise ValueError('invalid Swift Unicode escape')
            try:out.append(chr(int(body[i+1:j],16)))
            except (ValueError,OverflowError) as exc:raise ValueError('invalid Swift Unicode scalar') from exc
            i=j+1;continue
        raise ValueError(f'unsupported Swift escape: {c!r}; update parser with runtime')
    return ''.join(out)
def parse_wordbook(source,expected_categories=25,expected_per_category=20):
    start=TABLE_START.search(source)
    if not start:raise ValueError('WordBook.table declaration changed; review parser')
    tail=source[start.end():];end=TABLE_END.search(tail)
    if not end:raise ValueError('WordBook.table closing bracket not found')
    rows=[];seen_categories=set()
    for n,line in enumerate(tail[:end.start()].splitlines(),1):
        if not line.strip() or line.lstrip().startswith('//'):continue
        m=ROW.fullmatch(line)
        if not m:raise ValueError(f'unparsed WordBook.table row {n}: {line[:100]}')
        category,title,icon,payload=[decode_string(v) for v in m.groups()]
        if category in seen_categories:raise ValueError(f'duplicate category {category}')
        seen_categories.add(category)
        # Swift split(separator: ",") omits empty subsequences. The current
        # WordBook trims horizontal whitespace on the item, then uses parts[0].
        items=[x for x in payload.split(',') if x]
        if len(items)!=expected_per_category:raise ValueError(f'{category}: expected {expected_per_category} items, got {len(items)}')
        for item in items:
            word=item.strip(' \t\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u202f\u205f\u3000').split('=')[0]
            if not word or any(ord(c)<32 for c in word):raise ValueError(f'{category}: invalid displayed word')
            rows.append((category,word))
    if len(seen_categories)!=expected_categories:raise ValueError(f'expected {expected_categories} categories, got {len(seen_categories)}')
    duplicates=[w for w,n in collections.Counter(w.lower() for _,w in rows).items() if n>1]
    if duplicates:raise ValueError(f'duplicate displayed words: {duplicates}')
    return rows
def verify_runtime_lookup(source):
    # Mirrors the exact implementation in LearningNarrator.swift. If this
    # changes (e.g. slug or punctuation normalization), update this check.
    flat=re.sub(r'\s+','',source)
    for fragment in ['Dictionary(f.entries.map{($0.word.lowercased(),$0.fact)},uniquingKeysWith:{a,_ina})','staticfuncfact(_word:String)->String?{byWord[word.lowercased()]}']:
        if fragment not in flat:raise ValueError('VocabularyFacts lookup implementation changed; review checker')
def slug(w):return 'obj_'+w.lower().replace(' ','_').replace("'",'').replace('-','')
def evaluate(rows,entries):
    by_word={};by_id={};errors=[]
    if not isinstance(entries,list):raise ValueError('facts entries must be a list')
    for item in entries:
        if not isinstance(item,dict):errors.append('invalid fact record');continue
        id,word,fact=(item.get(k) for k in ('id','word','fact'))
        if not all(isinstance(v,str) and v.strip() for v in (id,word,fact)):
            errors.append(f'invalid or empty fact record {id!r}');continue
        key=word.lower()
        if key in by_word:errors.append(f'duplicate case-insensitive fact key {word!r}')
        else:by_word[key]=item # Swift first value wins; duplicate reported.
        if id in by_id:errors.append(f'duplicate fact ID {id!r}')
        else:by_id[id]=item
    missing=[]
    for category,word in rows:
        if word.lower() not in by_word:
            item=by_id.get(slug(word))
            missing.append({'category':category,'displayed_word':word,'expected_lookup_key':word.lower(),
                'matching_asset_id':slug(word),'existing_fact_word':item['word'] if item else None})
        else:
            entry=by_word[word.lower()]
            # A mismatched ID suggests narration for a different image, even
            # if the displayed-word lookup succeeds.
            if entry['id']!=slug(word):errors.append(f'{word!r}: fact ID {entry["id"]!r} != {slug(word)!r}')
    return {'scope':'Read-only static lookup validation; not a native test or educational approval.','catalogue_words':len(rows),'fact_entries':len(entries),'lookup_found':len(rows)-len(missing),'missing_lookup':missing,'errors':errors,'passed':not(missing or errors)}
def check(root):
    root=Path(root)
    rows=parse_wordbook((root/WORD_BOOK).read_text(encoding='utf-8'))
    verify_runtime_lookup((root/NARRATOR).read_text(encoding='utf-8'))
    f=json.loads((root/FACTS).read_text(encoding='utf-8'))
    if f.get('schema')!=1:raise ValueError('unexpected facts schema')
    result=evaluate(rows,f.get('entries'))
    # Evidence only: a complete file doesn't prove the scene actually reads it.
    # This advisory is not a substitute for native audio tests.
    scene=(root/SCENE).read_text(encoding='utf-8')
    result['scene_fact_lookup_present']='VocabularyFacts.fact(' in scene
    if not result['scene_fact_lookup_present']:
        result['advisory']='FirstWordsScene does not call VocabularyFacts.fact; complete lookup data alone cannot teach facts.'
    return result
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--report',type=Path);a=p.parse_args(argv)
    try:r=check(a.root)
    except (OSError,ValueError,TypeError,json.JSONDecodeError) as exc:print(f'Fact lookup check failed: {exc}',file=sys.stderr);return 1
    if a.report:a.report.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f"First 500 Words fact lookup: {r['lookup_found']}/{r['catalogue_words']} (facts file: {r['fact_entries']} entries)")
    for m in r['missing_lookup']:print(f"Missing lookup: {m['category']} / {m['displayed_word']!r} (asset {m['matching_asset_id']!r}, facts word {m['existing_fact_word']!r})")
    for e in r['errors']:print(f'Error: {e}')
    if 'advisory' in r:print('Advisory:',r['advisory'])
    return 0 if r['passed'] else 1
if __name__=='__main__':raise SystemExit(main())
