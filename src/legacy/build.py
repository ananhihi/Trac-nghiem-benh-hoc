import json,glob,re,random,collections
D=[ # key, name, category, giao trinh ref
("sle","Lupus ban đỏ hệ thống","Nhiễm trùng – miễn dịch","Chương 1 Bài 3"),
("lao","Lao","Nhiễm trùng – miễn dịch","Chương 8 Bài 2"),
("vgvr","Viêm gan virus","Nhiễm trùng – miễn dịch","Chương 8 Bài 5"),
("hiv","HIV/AIDS","Nhiễm trùng – miễn dịch","Chương 8 Bài 3"),
("thk","Thoái hóa khớp","Cơ xương khớp",None),
("lx","Loãng xương","Cơ xương khớp",None),
("gout","Gout","Cơ xương khớp",None),
("tm","Thiếu máu","Máu và cơ quan tạo máu","Chương 7 Bài 2"),
("bcc","Bạch cầu cấp","Máu và cơ quan tạo máu","Chương 7 Bài 4"),
("xh","Xuất huyết","Máu và cơ quan tạo máu","Chương 7 Bài 3"),
("vp","Viêm phổi","Hô hấp","Chương 2 Bài 5"),
("nthht","Nhiễm trùng hô hấp trên","Hô hấp","Chương 2 Bài 2"),
("hen","Hen phế quản","Hô hấp","Chương 2 Bài 6"),
("copd","COPD","Hô hấp","Chương 2 Bài 7"),
("dtd","Đái tháo đường","Nội tiết – chuyển hóa","Chương 6 Bài 1"),
("addison","Suy thượng thận (Addison)","Nội tiết – chuyển hóa","Chương 6 Bài 3"),
("cushing","Hội chứng Cushing","Nội tiết – chuyển hóa","Chương 6 Bài 3"),
("basedow","Basedow","Nội tiết – chuyển hóa","Chương 6 Bài 2"),
("vctc","Viêm cầu thận cấp","Tiết niệu","Chương 5 Bài 2"),
("hcth","Hội chứng thận hư","Tiết niệu","Chương 5 Bài 3"),
("stc","Suy thận cấp","Tiết niệu","Chương 5 Bài 4"),
("nktn","Nhiễm khuẩn tiết niệu","Tiết niệu","Chương 5 Bài 7"),
("btm","Bệnh thận mạn","Tiết niệu","Chương 5 Bài 5"),
("dq","Đột quỵ não","Thần kinh","Chương 9 Bài 4"),
("park","Parkinson","Thần kinh","Chương 9 Bài 3"),
("dk","Động kinh","Thần kinh","Chương 9 Bài 2"),
("ldd","Loét dạ dày – tá tràng","Tiêu hóa","Chương 4 Bài 2"),
("xg","Xơ gan","Tiêu hóa","Chương 4 Bài 3"),
("ta","Bệnh tả (thay cho bệnh trĩ)","Tiêu hóa","Chương 4 Bài 7"),
("tb","Táo bón","Tiêu hóa","Chương 4 Bài 6"),
("st","Suy tim","Tim mạch","Chương 3 Bài 2"),
("tha","Tăng huyết áp","Tim mạch","Chương 3 Bài 3"),
("nmct","Nhồi máu cơ tim – bệnh động mạch vành","Tim mạch",None),
]
M={k:(n,c,g) for k,n,c,g in D}
raw=[]
for f in sorted(glob.glob('/home/user/work/data/g*.json')): raw+=json.load(open(f))
order={k:i for i,(k,*_) in enumerate(D)}
raw.sort(key=lambda x:(order[x['d']],))
ROM=['I','II','III','IV']
def parse(o): return set(re.findall(r'\b(IV|III|II|I)\b',o))
out=[]
for x in raw:
  n,c,g=M[x['d']]
  src="Đề cương học phần & tài liệu RSX – "+n.replace(' (thay cho bệnh trĩ)','')+" – mục "+x['src']
  src+="; Giáo trình Bệnh học (TS. Lê Thị Luyến), "+g if g else "; (giáo trình TS. Lê Thị Luyến không có bài riêng cho bệnh này)"
  q=dict(id=x['id'],disease=n,disease_key=x['d'],category=c,learning_objective=x['lo'],
         difficulty=x['lv'],type=x['t'],question=x['q'],explanation=x['ex'],key_takeaway=x['kt'],source=src,tags=x['tg'])
  rnd=random.Random(x['id'])
  if x['t']=='tf':
    q['options']=[{'key':'T','text':'Đúng'},{'key':'F','text':'Sai'}]
    q['correct_answer']='T' if x['a'] else 'F'
    q['option_explanations']={'T':'Mệnh đề đúng.' if x['a'] else 'Chưa đúng: mệnh đề này sai.','F':'Chưa đúng: mệnh đề này đúng.' if x['a'] else 'Đúng: mệnh đề này sai.'}
    if not x['a']: q['corrected_statement']=x['fix']
  else:
    idx=list(range(4)); rnd.shuffle(idx)
    keys='ABCD'
    opts=[];oe={}
    if x['t']=='combo':
      q['statements']=[{'key':ROM[i],'text':s} for i,s in enumerate(x['st'])]
      q['statement_explanations']={ROM[i]:e for i,e in enumerate(x['oe'])}
      true={ROM[i] for i,e in enumerate(x['oe']) if e.strip().lower().startswith('đúng')}
      corr=parse(x['o'][x['a']])
      assert corr==true,(x['id'],corr,true)
    for pos,i in enumerate(idx):
      k=keys[pos]; opts.append({'key':k,'text':x['o'][i]})
      if i==x['a']: q['correct_answer']=k
      if x['t']=='mcq': oe[k]=x['oe'][i]
      else:
        s=parse(x['o'][i])
        if i==x['a']: oe[k]='Đúng: gồm đúng các mệnh đề '+', '.join(sorted(s,key=ROM.index))+'.'
        else:
          wrong=sorted(s-corr,key=ROM.index); miss=sorted(corr-s,key=ROM.index); p=[]
          if wrong: p.append('chứa mệnh đề sai '+', '.join(wrong))
          if miss: p.append('bỏ sót mệnh đề đúng '+', '.join(miss))
          oe[k]='Sai: '+'; '.join(p)+'.'
    q['options']=opts; q['option_explanations']=oe
  out.append(q)
assert len({q['id'] for q in out})==len(out)
groups=[]; 
for k,n,c,g in D:
  if c not in groups: groups.append(c)
meta={'diseases':[{'key':k,'name':n,'category':c} for k,n,c,g in D],'groups':groups}
js='window.QUIZ_META='+json.dumps(meta,ensure_ascii=False)+';\nwindow.QUIZ_DATA=[\n'+',\n'.join(json.dumps(q,ensure_ascii=False) for q in out)+'\n];\n'
open('/home/user/work/build/data.js','w').write(js)
json.dump(out,open('/home/user/work/build/questions.json','w'),ensure_ascii=False,indent=1)
print(len(out),len(js))
print(collections.Counter(q['category'] for q in out))
print(collections.Counter(q['difficulty'] for q in out),collections.Counter(q['type'] for q in out))
print(collections.Counter(q['correct_answer'] for q in out if q['type']!='tf'))
