import hashlib
M=1<<31; A=1103515245; C=12345
q=0x97ad85fd2b371ed069818ab3c6ee8773d9db029d
def qof(S):
    b=S.to_bytes(20,'big'); b1=((S+1)%(1<<160)).to_bytes(20,'big')
    u=int.from_bytes(hashlib.sha1(b).digest(),'big')^int.from_bytes(hashlib.sha1(b1).digest(),'big')
    return u|(1<<159)|1
N=1<<20
x=1; out=[]
for i in range(N+40):
    x=(A*x+C)%M; out.append(x)
hits=0
for k in (1,2,3,4,5,8):                      # stride (interleave) between the five words
    for i in range(N):
        w=[out[i+j*k] for j in range(5)]
        for S in (sum(w[j]<<(32*j) for j in range(5)), sum(w[4-j]<<(32*j) for j in range(5))):
            if qof(S)==q: print('HIT words stride',k,'at call',i+1,hex(S)); hits+=1
# byte packings: 20 consecutive outputs, one byte each (top byte of 31 bits, low byte), both orders
for k in (1,2,4):
    for i in range(N):
        o=out[i:i+20*k:k]
        for name,bs in (('top',[v>>23 for v in o]),('low',[v&255 for v in o]),('b16',[(v>>16)&255 for v in o]),('b8',[(v>>8)&255 for v in o])):
            for seq in (bs,bs[::-1]):
                S=int.from_bytes(bytes(seq),'big')
                if qof(S)==q: print('HIT bytes',name,'stride',k,'call',i+1); hits+=1
print('done, hits =',hits)
