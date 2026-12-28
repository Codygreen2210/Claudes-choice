import json,re,sys,numpy as np
V='aeiouy'
def syl(w):
    w=re.sub('[^a-z]','',w.lower()); n=len(re.findall('[aeiouy]+',w)); n-= w.endswith('e') and not w.endswith('le') and n>1; n-= w.endswith('ed') and n>1 and w[-3:-2] not in 'td'; return max(1,n)
def rep(p):
    J=json.load(open(p)); w=J['words']; T=sum(b-a for _,a,b,*_ in w); S=sum(syl(x[0]) for x in w); g=[b[1]-a[2] for a,b in zip(w,w[1:]) if len(a)<4 or a[3]==b[3]]; tot=w[-1][2]-w[0][1]
    return f'{p[9:22]:14s} words {len(w)} syl/s while talking {S/T:.2f}  pauses>.15 per 100 words {100*sum(x>.15 for x in g)/len(w):.1f} median {np.median([x for x in g if x>.15]):.2f}'
if __name__=='__main__':
    for d in ('gem','doc','doc2','doc3','doc4','doc5','doc6','doc7/old1','doc7'):
        try: print(rep(f'/root/vt/{d}/vo/words.json'))
        except Exception as e: print(d,repr(e)[:80])
