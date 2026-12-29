# Are the three non-trivial KEA seeds outputs of a known generator seeded with 1 or with each other?
S={'ra':0x31024EDA,'xa':0x6B3191E8,'rb':0x689E2F0B}
T=set(S.values()); T31={v&0x7fffffff for v in T}
gens={
 'glibc_rand_TYPE0(1103515245,12345)m2^31':lambda x:((1103515245*x+12345)&0x7fffffff, (1103515245*x+12345)&0x7fffffff),
 'ansi_rand m2^32':lambda x:((1103515245*x+12345)&0xffffffff, ((1103515245*x+12345)&0xffffffff)>>16),
 'lrand48':lambda x:((0x5DEECE66D*x+0xB)&0xffffffffffff, ((0x5DEECE66D*x+0xB)&0xffffffffffff)>>17),
 'VMS 69069':lambda x:((69069*x+1)&0xffffffff,(69069*x+1)&0xffffffff),
 'ParkMiller 16807':lambda x:(16807*x%2147483647,)*2,
 'Lehmer 48271':lambda x:(48271*x%2147483647,)*2,
 'RANDU':lambda x:(65539*x%(1<<31),)*2,
 'Borland':lambda x:((22695477*x+1)&0xffffffff,((22695477*x+1)&0xffffffff)>>16),
 'MSVC':lambda x:((214013*x+2531011)&0xffffffff,(((214013*x+2531011)&0xffffffff)>>16)&0x7fff),
 'KEA itself m2^32':lambda x:((0x6E067F11*x+0x56651C2C)&0xffffffff,)*2,
 'NR ran0-ish 1664525':lambda x:((1664525*x+1013904223)&0xffffffff,)*2,
 'Knuth MMIX':lambda x:((6364136223846793005*x+1442695040888963407)&(2**64-1),((6364136223846793005*x+1442695040888963407)&(2**64-1))>>33),
}
N=1<<22
for name,g in gens.items():
    for seed in [1]+sorted(T):
        x=seed
        for i in range(N):
            x,o=g(x)
            if o in T or (o&0x7fffffff) in T31 or (o>>1) in T31 or (o&0x7fffffff)^0 in T:
                print(name,'seed',hex(seed),'step',i+1,'->',hex(o))
print('done; chance hits expected ~',round(len(gens)*4*N*3*3/2**31,2))
