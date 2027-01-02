"""블로그 말투 지문: 글 원문은 저장·출력하지 않고 숫자만 뽑는다.
사용: python kit/tone_fingerprint.py <txt폴더> > log/tone/YYYY-MM-DD.md
txt폴더: 글 1편 = .txt 1개 (첫 줄에 URL, 둘째 줄부터 본문). 폴더는 공개 저장소 밖에 둔다.
"""
import sys, re, glob, os, statistics as st

EMOJI = re.compile('[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2764]')
HANGUL = re.compile('[가-힣]')
def ending(s):
    s = re.sub(r'[\s\.\!\?~…"\')\]ㅎㅋㅠㅜ^]+$', '', s)
    if re.search(r'(습니다|ㅂ니다|니다|십시오|습니까|니까)$', s): return '합쇼체'
    if re.search(r'요$', s): return '해요체'
    if re.search(r'다$', s): return '평서체'
    if re.search(r'(어|아|야|지|게|네|래|냐|자|거든|잖아|더라|구나|군)$', s): return '반말'
    return '기타'

def analyze(text):
    sents = [x.strip() for x in re.split(r'(?<=[\.\!\?])\s+|\n+', text) if HANGUL.search(x)]
    ends = [ending(s) for s in sents]
    lens = [len(HANGUL.findall(s)) for s in sents]
    words = re.findall(r'[가-힣]+', text)
    pron = {k: sum(1 for w in words if re.match(p, w)) for k, p in
            {'저/제': r'^(저는|저도|저를|저의|제가|제)$', '나/내': r'^(나는|나도|나를|내가|내)$', '우리/저희': r'^(우리|저희)'}.items()}
    n = max(1, len(sents))
    return {'글자수': len(HANGUL.findall(text)), '문장수': len(sents),
            **{k: round(100 * ends.count(k) / n, 1) for k in ['해요체', '합쇼체', '평서체', '반말', '기타']},
            '평균문장길이': round(st.mean(lens), 1) if lens else 0,
            '25자이하%': round(100 * sum(l <= 25 for l in lens) / n, 1),
            '이모지': len(EMOJI.findall(text)), '물음표': text.count('?'), **pron}

rows = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.txt'))):
    lines = open(f, encoding='utf-8').read().split('\n', 1)
    rows.append((lines[0].strip(), analyze(lines[1] if len(lines) > 1 else '')))
if not rows: sys.exit('txt 파일이 없어요')
keys = list(rows[0][1].keys())
print(f'# 말투 지문 ({len(rows)}편 · 원문 미저장)\n')
print('| 항목 | 평균 | 최소 | 최대 |\n|---|---|---|---|')
for k in keys:
    v = [r[1][k] for r in rows]
    print(f'| {k} | {round(st.mean(v),1)} | {min(v)} | {max(v)} |')
print('\n## 글별\n\n| URL | ' + ' | '.join(keys) + ' |\n|' + '---|' * (len(keys) + 1))
for u, r in rows:
    print(f'| {u} | ' + ' | '.join(str(r[k]) for k in keys) + ' |')
