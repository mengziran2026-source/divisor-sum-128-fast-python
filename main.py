import os
from math import gcd,isqrt
B=(2,325,9375,28178,450775,9780504,1795265022)
def P(n):
 d=n-1;k=0
 while~d&1:d>>=1;k+=1
 for a in B:
  a%=n
  if a:
   x=pow(a,d,n)
   if x!=1 and x!=n-1:
    for _ in range(k-1):
     x=x*x%n
     if x==n-1:break
    else:return 0
 return 1
def F(n):
 c=1
 while 1:
  y=2;g=r=q=1
  while g==1 and r<1<<18:
   x=y
   for _ in range(r):y=(y*y+c)%n
   k=0
   while k<r and g==1:
    for _ in range(min(64,r-k)):
     y=(y*y+c)%n;q=q*abs(x-y)%n
    g=gcd(q,n);k+=64
   r*=2
  if 1<g<n:return g
  c+=2
def H(n,o,m=1):
 if n==1:return
 if P(n):o[n]=o.get(n,0)+m;return
 s=isqrt(n)
 if s*s==n:H(s,o,m*2);return
 f=F(n);H(f,o,m);H(n//f,o,m)
def G(n):
 o={};H(n,o);r=1
 for p,e in o.items():r*=(p**(e+1)-1)//(p-1)
 return r
i=os.environ.get('MAKEFUN_INPUT_DIR')or'/input';o=os.environ.get('MAKEFUN_OUTPUT_DIR')or'/output'
f=next(x for x in os.listdir(i)if x.endswith('.in'))
d=open(i+'/'+f,'rb').read().split()
c={};a=[]
for x in d[1:]:
 n=int(x)
 if n not in c:c[n]=str(G(n))
 a.append(c[n])
open(o+'/'+f[:-3]+'.out','w').write('\n'.join(a)+'\n')
