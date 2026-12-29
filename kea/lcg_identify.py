# The KEA test-vector values ra, xa, xb, rb are each five consecutive outputs of one linear congruential generator
#   x <- 0x6E067F11 * x + 0x56651C2C  (mod 2^31),   output = state, assembled least-significant 32-bit word first.
# (Equivalently, read most-significant word first, the words satisfy x <- 0x3ECE51F1 * x + 0x597E8E94 mod 2^31.)
# xb is the first five outputs from seed 1. This script derives (a, c) from the data alone and verifies everything.
M=1<<31
V={'ra':0x6201dd56237c228a3f54bc7e794bdf3241c67ea6,'xa':0x62319ac47de145180abd322c59e2b6002781e494,'xb':0x63decdad4487eb7131dff4f51cfbae39446b9b3d,'rb':0x52bfa1d72f1cf0fb0ff6d5df15fb7483167eb0e7}
def words_le(v): return [(v>>(32*i))&0xffffffff for i in range(5)]   # generation order
def solve(w):
    d1=(w[1]-w[0])%M; d2=(w[2]-w[1])%M; v=(d1&-d1).bit_length()-1; od=d1>>v
    assert d2%(1<<v)==0
    a0=((d2>>v)*pow(od,-1,M>>v))%(M>>v); sols=set()
    for t in range(1<<v):
        a=a0+t*(M>>v); c=(w[1]-a*w[0])%M
        if all((a*w[i]+c)%M==w[i+1] for i in range(4)): sols.add((a,c))
    return sols
common=None
for n,v in V.items():
    s=solve(words_le(v)); print('%s: (a,c) mod 2^31 consistent with its five words: %s'%(n,sorted('(%08x,%08x)'%p for p in s)))
    common=s if common is None else common&s
print('common to all four:',sorted('(%08x,%08x)'%p for p in common)); assert common=={(0x6e067f11,0x56651c2c)}
a,c=0x6e067f11,0x56651c2c; g=lambda x:(a*x+c)%M
x=1; out=[]
for i in range(5): x=g(x); out.append(x)
val=sum(out[i]<<(32*i) for i in range(5)); print('seed 1 -> %040x'%val); assert val==V['xb'], 'xb regeneration failed'
for n,v in V.items():
    w=words_le(v); seed=((w[0]-c)*pow(a,-1,M))%M; print('%s: state before first output (seed) = %d (0x%08x)'%(n,seed,seed))
print('ALL CHECKS PASSED: the four KEA random values are LCG outputs; xb is seed 1.')

# ---------------------------------------------------------------------------
# Stage 2 (added after an audit of the "unexplained" seeds): the four stage-1
# seeds are consecutive states of ANSI C rand(), x <- 1103515245*x + 12345 mod 2^31,
# ending at 1; and the 20 words of ra, rb, xa, xb are the first 20 rand() outputs
# from the default state 1, dealt round-robin (ra, rb, xa, xb) one word per call.
# The stage-1 generator is rand() composed four times.
# ---------------------------------------------------------------------------
A_RAND, C_RAND = 1103515245, 12345
assert pow(A_RAND, 4, M) == 0x6E067F11
assert C_RAND * (1 + A_RAND + A_RAND**2 + A_RAND**3) % M == 0x56651C2C
chain = [0x31024EDA]
for _ in range(3):
    chain.append((A_RAND * chain[-1] + C_RAND) % M)
assert chain == [0x31024EDA, 0x689E2F0B, 0x6B3191E8, 1], [hex(c) for c in chain]
x, dealt = 1, {k: [] for k in V}
for call in range(20):
    x = (A_RAND * x + C_RAND) % M
    dealt[['ra', 'rb', 'xa', 'xb'][call % 4]].append(x)
for k, v in V.items():
    assert sum(dealt[k][i] << (32 * i) for i in range(5)) == v, k
print('stage 2: all four values are rand() calls 1..20 from default seed 1, dealt ra,rb,xa,xb')
print('STAGE 2 CHECKS PASSED')
