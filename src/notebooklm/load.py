import csv, glob, io, os, re, unicodedata, json, sys

DISEASES = [  # (no, name, group, keywords)
 (1,'Lupus ban đỏ hệ thống','Nhiễm trùng – miễn dịch',['lupus','sle','dsdna','ban cánh bướm','kháng thể kháng nhân','anti-sm','hydroxychloroquin']),
 (2,'Lao','Nhiễm trùng – miễn dịch',['lao','mycobacterium','koch','afb','isoniazid','rifampicin','mantoux','bcg','genexpert','ethambutol','pyrazinamid']),
 (3,'Viêm gan virus','Nhiễm trùng – miễn dịch',['viêm gan virus','viêm gan','hbv','hcv','hav','hev','hdv','hbsag','hbeag','anti-hbc','anti-hav','tenofovir','entecavir']),
 (4,'HIV/AIDS','Nhiễm trùng – miễn dịch',['hiv','aids','tcd4','cd4','arv','kaposi','pneumocystis','nhiễm trùng cơ hội','sao chép ngược']),
 (5,'Thoái hóa khớp','Cơ xương khớp',['thoái hóa khớp','sụn khớp','gai xương','hẹp khe khớp','glucosamin','khớp gối']),
 (6,'Loãng xương','Cơ xương khớp',['loãng xương','mật độ xương','t-score','dexa','bisphosphonat','alendronat','gãy xương','tạo cốt bào','hủy cốt bào']),
 (7,'Gout','Cơ xương khớp',['gout','acid uric','urat','tophi','colchicin','allopurinol','febuxostat','purin']),
 (8,'Hội chứng thiếu máu','Máu và cơ quan tạo máu',['thiếu máu','hemoglobin','huyết sắc tố','thalassemia','hồng cầu nhỏ','ferritin','sắt huyết thanh','mcv','mch','b12','acid folic','tan máu']),
 (9,'Bệnh bạch cầu cấp','Máu và cơ quan tạo máu',['bạch cầu cấp','leukemia','blast','tế bào non','tủy đồ','auer','lơ xê mi','lơxêmi','hóa trị liệu']),
 (10,'Hội chứng xuất huyết','Máu và cơ quan tạo máu',['xuất huyết','tiểu cầu','hemophilia','đông máu','dây thắt','thời gian máu chảy','aptt','fibrinogen','yếu tố viii','đông máu rải rác','dic','scholein','schonlein']),
 (11,'Viêm phổi','Hô hấp',['viêm phổi','phế cầu','đông đặc','ran nổ','curb-65','curb65','phế quản phế viêm']),
 (12,'Nhiễm trùng đường hô hấp trên','Hô hấp',['viêm mũi','amidan','amydal','va ','viêm họng','viêm xoang','hô hấp trên','liên cầu']),
 (13,'Hen phế quản','Hô hấp',['hen phế quản','hen','cơn hen','gina','salbutamol','ics','ige','cò cử']),
 (14,'COPD','Hô hấp',['copd','bệnh phổi tắc nghẽn','tắc nghẽn mạn tính','fev1/fvc','gold','khí phế thũng','thuốc lá']),
 (15,'Đái tháo đường','Nội tiết – chuyển hóa',['đái tháo đường','đtđ','insulin','glucose','đường huyết','hba1c','metformin','toan ceton','sulfonylure','ceton']),
 (16,'Addison – suy vỏ thượng thận','Nội tiết – chuyển hóa',['addison','suy vỏ thượng thận','suy thượng thận','xạm da','hydrocortison','fludrocortison','synacthen']),
 (17,'Cushing – cường vỏ thượng thận','Nội tiết – chuyển hóa',['cushing','cường vỏ thượng thận','mặt tròn','rạn da','vết rạn','dexamethason','béo trung tâm','cortisol']),
 (18,'Basedow','Nội tiết – chuyển hóa',['basedow','graves','cường giáp','bướu giáp','lồi mắt','ft4','t3','t4','tsh','trab','kháng giáp','methimazol','thiamazol','ptu','iod']),
 (19,'Viêm cầu thận cấp','Tiết niệu',['viêm cầu thận cấp','viêm cầu thận','liên cầu','aso','trụ hồng cầu','đái máu','phù','c3']),
 (20,'Hội chứng thận hư','Tiết niệu',['thận hư','protein niệu','albumin máu','lipid niệu','phù toàn thân','prednisolon']),
 (21,'Suy thận cấp','Tiết niệu',['suy thận cấp','tổn thương thận cấp','thiểu niệu','vô niệu','kdigo','rifle','hoại tử ống thận','trước thận','sau thận']),
 (22,'Nhiễm khuẩn tiết niệu','Tiết niệu',['nhiễm khuẩn tiết niệu','nhiễm trùng tiết niệu','viêm bàng quang','viêm thận bể thận','đái buốt','e. coli','escherichia','cấy nước tiểu','bạch cầu niệu','nitrit']),
 (23,'Bệnh thận mạn','Tiết niệu',['bệnh thận mạn','suy thận mạn','mức lọc cầu thận','egfr','lọc máu','chạy thận','erythropoietin','ure máu','creatinin']),
 (24,'Đột quỵ não','Thần kinh',['đột quỵ','tai biến mạch máu não','nhồi máu não','chảy máu não','xuất huyết não','tia','thiếu máu não cục bộ','liệt nửa người','rtpa','alteplase','abcd2','khoang dưới nhện']),
 (25,'Parkinson','Thần kinh',['parkinson','dopamin','levodopa','chất đen','run khi nghỉ','tăng trương lực','vận động chậm','bánh xe răng cưa']),
 (26,'Động kinh','Thần kinh',['động kinh','cơn co giật','co giật','eeg','điện não','valproat','carbamazepin','phenobarbital','cơn vắng ý thức','trạng thái động kinh']),
 (27,'Loét dạ dày – tá tràng','Tiêu hóa',['loét dạ dày','tá tràng','helicobacter','h. pylori','pylori','ppi','omeprazol','ức chế bơm proton','nội soi dạ dày','thủng ổ loét']),
 (28,'Xơ gan','Tiêu hóa',['xơ gan','tăng áp lực tĩnh mạch cửa','tĩnh mạch cửa','cổ trướng','giãn tĩnh mạch thực quản','hôn mê gan','child-pugh','child pugh','sao mạch','bàn tay son']),
 (29,'Bệnh tả','Tiêu hóa',['bệnh tả','tả','vibrio','cholerae','oresol','ors','phân toàn nước','nước vo gạo','mất nước']),
 (30,'Táo bón','Tiêu hóa',['táo bón','nhuận tràng','đại tiện','phân khô','thuốc nhuận tràng','rome']),
 (31,'Suy tim','Tim mạch',['suy tim','framingham','nyha','phân suất tống máu','ef','ức chế men chuyển','digoxin','lợi tiểu','phù phổi','gan to','tĩnh mạch cổ nổi','nt-probnp','bnp']),
 (32,'Tăng huyết áp','Tim mạch',['tăng huyết áp','huyết áp','tha','mmhg','chẹn kênh canxi','chẹn kênh calci','amlodipin','cơn tăng huyết áp']),
 (33,'Bệnh lý động mạch vành','Tim mạch',['động mạch vành','nhồi máu cơ tim','đau thắt ngực','troponin','st chênh','hội chứng vành cấp','xơ vữa','nitrat','nitroglycerin','can thiệp mạch vành','thiếu máu cục bộ cơ tim','ck-mb']),
]
BYNO = {d[0]:d for d in DISEASES}
GROUP_ORDER = ['Nhiễm trùng – miễn dịch','Cơ xương khớp','Máu và cơ quan tạo máu','Hô hấp','Nội tiết – chuyển hóa','Tiết niệu','Thần kinh','Tiêu hóa','Tim mạch']
GROUP_KEYS = {'nhiễm trùng - miễn dịch':GROUP_ORDER[0],'cxk':GROUP_ORDER[1],'máu':GROUP_ORDER[2],'hô hấp':GROUP_ORDER[3],'nội tiết':GROUP_ORDER[4],'tiết niệu':GROUP_ORDER[5],'thần kinh':GROUP_ORDER[6],'tiêu hóa':GROUP_ORDER[7],'tim mạch':GROUP_ORDER[8]}
LEVEL = {'A':'A – Dễ','B':'B – Trung bình','C':'C – Khó','D':'D – Ôn thêm'}
NAME2NO = {'lupus':1,'lao':2,'viêm gan':3,'hiv':4,'thoái hóa khớp':5,'loãng xương':6,'gout':7,'thiếu máu':8,'bạch cầu':9,'xuất huyết':10,'viêm phổi':11,'hô hấp trên':12,'hen':13,'copd':14,'đái tháo đường':15,'addison':16,'cushing':17,'basedow':18,'viêm cầu thận':19,'thận hư':20,'suy thận cấp':21,'nhiễm khuẩn tiết niệu':22,'thận mạn':23,'đột quỵ':24,'parkinson':25,'động kinh':26,'loét':27,'xơ gan':28,'tả':29,'táo bón':30,'suy tim':31,'tăng huyết áp':32,'động mạch vành':33}
PAIRS = {'hen phế quản - copd':[13,14],'cushing - addison':[17,16],'đái tháo đường - basedow':[15,18],'tăng huyết áp - suy tim':[32,31],'động mạch vành - đột quỵ':[33,24]}

def nfc(s): return unicodedata.normalize('NFC', s or '')

FIXLOG=[]
STRONG = r'(thành mạch|đột quỵ|bán cầu đại|cầu đại|rào máu|lượng mô|màng|mạch máu|vỏ|nhu mô|nhồi máu|chảy máu|xuất huyết|khối u|sọ|ở|tổn thương ở|hội chứng màng|chấn thương|áp xe|phù)'
WEAK = r'(u|viêm|tổn thương)'
NOTQ = r'(?!\s*(sau|dưới|\?|trong số|thường gặp|là phù hợp))'
def fix_text(s, field, sid):
    o = s
    s = s.replace('脊髓','tủy').replace('độ粘','độ nhớt').replace('cerebrovascular','mạch máu não').replace('brains','não')
    s = s.replace('brain-spinal','não tủy').replace('brainstem','thân não')
    s = re.sub(r'(?<=[^\s(\-/])脑', ' 脑', s); s = re.sub(r'脑(?=[^\s,.;:)?!"\'\-/])', '脑 ', s)
    s = s.replace('脑','não')
    s = re.sub(r'(?<=[\s(])brain\b','não',s)
    s = re.sub(r'(?<=\S)brain\b',' não',s)
    s = re.sub(r'\bnào (thất|bộ|tủy|giữa|úng thủy)\b', r'não \1', s)
    s = re.sub(r'dịch nào tủy','dịch não tủy',s)
    s = re.sub(r'nhóm nào sau me','nhóm nào sau đây',s)
    def rep(m):
        before = s[max(0,m.start()-40):m.start()].lower(); after = s[m.end():m.end()+12]
        if re.search(r'bất kỳ|bất cứ|không có|không xuất hiện|không thấy|không ghi nhận', before) or after.startswith(' của HIV'):
            return m.group(0)
        return m.group(1)+' não'
    s = re.sub(r'thiếu máu nào hay chảy máu n[àã]o','thiếu máu não hay chảy máu não', s)
    s = re.sub(r'([Đđ])iện nào đồ', r'\1iện não đồ', s)
    s = re.sub(r'thiếu máu nào (?=thoáng|cục)','thiếu máu não ', s)
    s = s.replace('thời gian là nào','thời gian là não')
    s = s.replace('hay SÀI','hay SAI')
    s = re.sub(r'(?<![\wÀ-ỹ])'+STRONG+r' nào'+NOTQ, rep, s, flags=re.I)
    if field!='Question':
        s = re.sub(r'(?<![\wÀ-ỹ])'+WEAK+r' nào'+NOTQ, rep, s, flags=re.I)
    if s!=o: FIXLOG.append((sid, field, o, s))
    return s

def parse_set(fname):
    base = os.path.basename(fname)[:-4]
    num = int(base[:3]); title = base[4:]
    tl = title.lower()
    info = {'set_no':num,'set_title':title,'file':os.path.basename(fname)}
    m = re.match(r'(\d+)([A-D])\.\s*(.*)', title)
    if m:
        name = m.group(3).lower()
        dno = next(v for k,v in NAME2NO.items() if k in name)
        info.update(kind='Theo bệnh', level=LEVEL[m.group(2)], diseases=[dno], label_no=int(m.group(1)))
        if int(m.group(1))!=dno: info['label_warn']=f'Tên bộ ghi "{m.group(1)}{m.group(2)}" nhưng bệnh {BYNO[dno][1]} là bài {dno}'
    elif 'cặp' in tl:
        dd = next(v for k,v in PAIRS.items() if k in tl)
        info.update(kind='Cặp bệnh', level='Tổng hợp – cặp bệnh', diseases=dd)
    elif 'tổng ôn tập 33' in tl:
        info.update(kind='Tổng ôn 33 bệnh', level='Vận dụng – Vận dụng cao', diseases=list(range(1,34)))
    else:
        g = next(v for k,v in GROUP_KEYS.items() if k in tl)
        info.update(kind='Ôn tập nhóm', level='Tổng hợp – ôn nhóm', diseases=[d[0] for d in DISEASES if d[2]==g])
    return info

def read_rows(fname):
    raw = open(fname,'rb').read().replace(b'\r\n',b'\n').replace(b'\r',b'\\r')
    txt = raw.decode('utf-8-sig')
    return list(csv.DictReader(io.StringIO(txt)))

def kw_score(text, dno):
    t = ' '+text.lower()+' '
    sc=0
    for k in BYNO[dno][3]:
        if len(k)<=4: sc += len(re.findall(r'(?<![\wÀ-ỹ])'+re.escape(k.strip())+r'(?![\wÀ-ỹ])', t))*2
        else: sc += t.count(k)*3
    return sc

def qtype(r):
    t = r['Type']; opts = r['Options'] or ''
    ol = [re.sub(r'^\d+\.\s*','',x).strip() for x in opts.split('\n') if x.strip()]
    if t=='Multiple choice' and sorted(o.lower() for o in ol)==['sai','đúng']: return 'Đúng/Sai', ol
    if t=='Multiple choice': return 'Một đáp án đúng', ol
    if t=='Multiple select': return 'Nhiều đáp án đúng', ol
    return 'Tự luận ngắn', ol

TOPICS = [
 ('Điều trị', r'điều trị|thuốc|liều|phác đồ|chỉ định|chống chỉ định|tác dụng phụ|tác dụng không mong muốn|lựa chọn đầu tay|xử trí|kháng sinh|truyền|phẫu thuật'),
 ('Phòng bệnh / tiên lượng', r'phòng bệnh|dự phòng|phòng ngừa|vắc[- ]?xin|tiêm chủng|tiên lượng|theo dõi|tư vấn|giáo dục'),
 ('Biến chứng', r'biến chứng|di chứng|tử vong'),
 ('Chẩn đoán', r'chẩn đoán|tiêu chuẩn|phân biệt|phân loại|giai đoạn|thể bệnh|phân độ|mức độ nặng'),
 ('Cận lâm sàng', r'xét nghiệm|cận lâm sàng|x-quang|x quang|siêu âm|điện tim|ecg|ct |mri|nội soi|công thức máu|định lượng|nồng độ|chỉ số|kết quả|sinh thiết|nuôi cấy|chụp|eeg|tủy đồ'),
 ('Triệu chứng lâm sàng', r'triệu chứng|lâm sàng|biểu hiện|dấu hiệu|khám|cơ năng|thực thể|hội chứng|than phiền|xuất hiện'),
 ('Nguyên nhân / cơ chế bệnh sinh', r'nguyên nhân|cơ chế|bệnh sinh|sinh lý bệnh|yếu tố nguy cơ|yếu tố thuận lợi|tác nhân|vi khuẩn|virus|di truyền|tại sao|vì sao|giải thích'),
 ('Đại cương / dịch tễ', r'định nghĩa|dịch tễ|tỷ lệ|tỉ lệ|lứa tuổi|giới|đặc điểm|cấu trúc|gặp nhiều'),
]
def topic(q):
    ql=q.lower()
    for name,pat in TOPICS:
        if re.search(pat, ql): return name
    return 'Khác'

CASE = r'(bệnh nhân|bn|người bệnh|trẻ|cụ ông|cụ bà|phụ nữ|nam giới|nữ giới|nam|nữ|ông|bà|anh|chị|cháu)\s.{0,40}?\d+\s*tuổi|\d+\s*tuổi|nhập viện|đến khám|vào viện|tiền sử'
def is_case(q): return bool(re.search(CASE, q.lower()))

def normq(s):
    s = nfc(s).lower()
    s = re.sub(r'\$[^$]*\$','',s)
    s = re.sub(r'[^\wÀ-ỹ ]+',' ',s)
    return re.sub(r'\s+',' ',s).strip()

def load(SRC):
    files = sorted(f for f in glob.glob(os.path.join(SRC,'[01][0-9][0-9]-*.csv')) if '(Anki)' not in f)
    sets=[]; qs=[]
    for f in files:
        info = parse_set(nfc(f)); rows = read_rows(f); info['n_raw']=len(rows); sets.append(info)
        for i,r in enumerate(rows,1):
            r = {k:nfc(v or '') for k,v in r.items() if k}
            sid = f"S{info['set_no']:03d}-{i:02d}"
            for k in ('Question','Options','Correct answer','Rationale','Hint'):
                r[k] = fix_text(r[k], k, sid)
            typ, opts = qtype(r)
            full = ' '.join([r['Question'], r['Options'], r['Correct answer'], r['Rationale'], r['Hint']])
            if len(info['diseases'])==1: dno=info['diseases'][0]; conf='Theo tên bộ'
            else:
                scores = sorted(((kw_score(r['Question'],d)*3+kw_score(full,d), d) for d in info['diseases']), reverse=True)
                dno = scores[0][1]
                conf = 'Tự động (khớp từ khóa)' if scores[0][0]>0 and (len(scores)<2 or scores[0][0]>scores[1][0]) else 'Tự động (độ tin cậy thấp)'
                # pair/group questions that mention 2 diseases explicitly
            d = BYNO[dno]
            qs.append(dict(id=sid, set_no=info['set_no'], set_title=info['set_title'], kind=info['kind'], level=info['level'],
                group=d[2], disease_no=dno, disease=d[1], disease_conf=conf, qtype=typ, case='Ca lâm sàng' if is_case(r['Question']) else 'Lý thuyết',
                topic=topic(r['Question']), question=r['Question'], options=opts, answer=r['Correct answer'], rationale=r['Rationale'], hint=r['Hint'],
                nq=normq(r['Question']), na=normq(r['Correct answer'])))
    return sets, qs

SUP = str.maketrans('0123456789+-=()n','⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿ')
SUB = str.maketrans('0123456789+-=()','₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎')
MAC = {'ge':'≥','geq':'≥','le':'≤','leq':'≤','rightarrow':'→','to':'→','leftarrow':'←','beta':'β','alpha':'α','gamma':'γ','mu':'µ','circ':'°','times':'×','pm':'±','%':'%','delta':'δ','Delta':'Δ','kappa':'κ','approx':'≈','uparrow':'↑','downarrow':'↓','cdot':'·',' ':' ','neq':'≠','lt':'<','gt':'>'}
def _math(m):
    s = m.group(1)
    s = re.sub(r'\\(?!text|mathrm|mathbf)([A-Za-z]+|%| )', lambda k: MAC.get(k.group(1), k.group(1)), s)
    s = re.sub(r'\\(?:text|mathrm|textbf|mathbf)\{([^{}]*)\}', r'\1', s)
    s = s.replace('^°','°').replace('^{°}','°')
    def sup(k):
        t=k.group(1) or k.group(2)
        return t.translate(SUP) if all(ch in '0123456789+-=()n' for ch in t) else '^'+t
    def sub(k):
        t=k.group(1) or k.group(2)
        return t.translate(SUB) if all(ch in '0123456789+-=()' for ch in t) else t
    s = re.sub(r'\^\{([^{}]*)\}|\^(\S)', sup, s)
    s = re.sub(r'_\{([^{}]*)\}|_(\S)', sub, s)
    s = s.replace('{','').replace('}','').replace('\\','')
    return s
def pretty(s):
    if not isinstance(s,str): return s
    s = re.sub(r'\$\$([^$]+)\$\$', _math, s)
    s = re.sub(r'\$([^$\n]{1,200}?)\$', _math, s)
    return s
