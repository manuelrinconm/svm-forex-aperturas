"""R14.6-B technical tests: synthetic ledger and 2016–24 feature parity only."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
from pathlib import Path
import copy,tempfile,sqlite3,json,hashlib,sys,time,resource,argparse,re
import numpy as np,pandas as pd,joblib
import motor_congelado as mc
from contexto import agenda,build,summaries,price_variables,past_phases
from fuente import decode,sha
from registro import Ledger,digest,next_phase
M=mc.M
WS="9ef1f7c6bed12597859e238be799a7018907e548a7ac9549753d1ab5d8c49009"
checks=[]
def ok(name):checks.append(name);print('PASS',name,flush=True)
def reject(name,fn):
    try:fn()
    except (ValueError,AssertionError,sqlite3.Error):ok(name)
    else:raise AssertionError('accepted: '+name)
def raw_segment(t,b):
    stamps=pd.to_datetime(t,utc=True,unit='ns').tz_convert('Europe/Helsinki').strftime('%Y.%m.%d %H:%M:%S')
    l=['Time (EET),Open,High,Low,Close,Volume']
    for st,row in zip(stamps,b):l.append(st+','+','.join(f'{x//100000},{x%100000:05d}' for x in row)+',0')
    return ('\n'.join(l)+'\n').encode()
def source_tests():
    T=pd.Timestamp('2024-07-01T00:00Z').value
    t=T+np.arange(3,dtype=np.int64)*M;b=np.tile([100001,100012,99990,100003],(3,1)).astype(np.int64)
    raw=raw_segment(t,b);clock='Europe/Helsinki/EET-start'
    p,q,r=decode(raw,sha(raw),T+3*M,clock=clock);np.testing.assert_array_equal(p,t);np.testing.assert_array_equal(q,b);ok('C03 roundtrip')
    reject('source SHA mismatch',lambda:decode(raw,'0'*64,T+3*M,clock=clock))
    reject('source clock unapproved',lambda:decode(raw,sha(raw),T+3*M,clock='UTC'))
    reject('source future bar',lambda:decode(raw,sha(raw),T+2*M,clock=clock))
    r=raw_segment(t[::-1],b);reject('source reversed times',lambda:decode(r,sha(r),T+3*M,clock=clock))
    r=raw_segment(np.array([T,T]),b[:2]);reject('source duplicate bar',lambda:decode(r,sha(r),T+3*M,clock=clock))
    r=raw_segment(t,b.copy()[:,[0,2,1,3]]);reject('source invalid OHLC',lambda:decode(r,sha(r),T+3*M,clock=clock))
def synthetic():
    # Continuous artificial weekday minutes, no market returns or labels used from real data.
    end=pd.Timestamp('2016-08-12T00:00Z').value
    start=pd.Timestamp('2016-01-03T22:00Z').value
    t=np.arange(start,end+7*24*60*M,M,dtype=np.int64)
    # deterministic OHLC, include weekends as source test only, calendar filters phases.
    base=110000+np.rint(15*np.sin(np.arange(len(t))/21)+8*np.sin(np.arange(len(t))/81)).astype(np.int64)
    b=np.c_[base,base+7,base-5,base+1]
    a=agenda(end);m=a[a.end<=end].copy();st=mc.new_state()
    for row in m.itertuples(index=False):
        i,j=np.searchsorted(t,[row.start,row.end])
        if j-i!=row.duration:continue
        meta=dict(phase=row.phase,start=int(row.start),end=int(row.end),atr=3.)
        st['pool'][mc.key(meta)].append(mc.entry(meta,t[i:j],b[i:j],meta['end']))
        st['last_end']=meta['end']
        for name in mc.MODELS:st['scores'][(meta['phase'],name)].append((meta['end'],.25))
    phase=next_phase(st['last_end']);assert phase['start']==end
    def pref(now,t=t,b=b):i=np.searchsorted(t,now);return t[:i],b[:i]
    def feed(l,now,t=t,b=b):
        u,v=pref(now,t,b);snap,_,_=l._verify();n=snap['count'];raw=raw_segment(u[n:],v[n:])
        return l.step_csv(u,v,now,raw=raw,expected_sha=sha(raw),clock='Europe/Helsinki/EET-start')
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder);seed=folder/'seed.joblib';joblib.dump(st,seed);seedsha=sha(seed.read_bytes())
        db=folder/'test.sqlite';l=Ledger(db,W,WS)
        u,v=pref(end)
        reject('wrong seed SHA',lambda:l.init(seed,'0'*64,u,v,end,source_anchor=digest(u,v)))
        reject('wrong source anchor',lambda:l.init(seed,seedsha,u,v,end,source_anchor='0'*64))
        l.init(seed,seedsha,u,v,end,source_anchor=digest(u,v))
        reject('duplicate init',lambda:l.init(seed,seedsha,u,v,end,source_anchor=digest(u,v)))
        reject('wrong emission time',lambda:feed(l,end+4*M))
        assert l.verify()[0]['seq']==1;ok('rollback after rejected step')
        now=end+5*M
        reject('future prefix',lambda:l.step(*pref(now+M),now,source_receipt='a'*64))
        u,v=pref(now);bad=v.copy();bad[0,1]+=1
        reject('historical revision',lambda:l.step(u,bad,now,source_receipt='a'*64))
        empty=raw_segment(u[:0],v[:0])
        reject('source segment mismatch',lambda:l.step_csv(u,v,now,raw=empty,expected_sha=sha(empty),clock='Europe/Helsinki/EET-start'))
        original=l._append
        def crash(body,snap):
            original(body,snap);raise ValueError('simulated crash before commit')
        l._append=crash
        reject('rollback after snapshot write',lambda:feed(l,now))
        l._append=original;assert l.verify()[0]['seq']==1
        rec,h=feed(l,now);assert rec['status']=='EMITTED';ok('atomic emission')
        l.close();l=Ledger(db,W,WS);assert l.verify()[1]==h;ok('restart pending emission')
        reject('duplicate emission',lambda:feed(l,now))
        # Missing late continuation minute; score-only settlement.
        at=np.searchsorted(t,now+M);t2=np.delete(t,at);b2=np.delete(b,at,axis=0)
        rec,h=feed(l,phase['end'],t2,b2);assert rec['status']=='SCORES_ONLY';ok('missing continuation, retain scores only')
        reject('duplicate close',lambda:feed(l,phase['end'],t2,b2))
        nxt=next_phase(phase['end'])
        # Past missing bar arrives after watermark: arrays differ, must reject.
        reject('late historical bar',lambda:feed(l,nxt['start']+5*M,t,b))
        at=np.searchsorted(t2,nxt['start']+2*M);t3=np.delete(t2,at);b3=np.delete(b2,at,axis=0)
        r,_=feed(l,nxt['start']+5*M,t3,b3);assert r['status']=='NO_PREFIX';ok('missing open recorded, no emission')
        r,_=feed(l,nxt['end'],t3,b3);assert r['status']=='NO_EMISSION';ok('missing open settlement')
        nxt2=next_phase(nxt['end'])
        r,_=feed(l,nxt2['start']+5*M,t3,b3);assert r['status']=='EMITTED'
        r,_=feed(l,nxt2['end'],t3,b3);assert r['status']=='COMPLETE_UPDATE';ok('complete settlement')
        l.close();l=Ledger(db,W,WS);assert l.verify()[0]['status']=='COMPLETE_UPDATE';ok('restart closed state')
        payload=l.db.execute('SELECT payload FROM snapshot WHERE id=1').fetchone()[0]
        l.db.execute('UPDATE snapshot SET payload=? WHERE id=1',(b'corrupt',))
        reject('snapshot tamper detected',lambda:l.verify())
        l.db.execute('UPDATE snapshot SET payload=? WHERE id=1',(payload,))
        # Change ledger bytes, detect on re-open.
        l.db.execute("UPDATE events SET body=? WHERE seq=2",(b'{}',))
        reject('ledger tamper detected',lambda:l.verify())
        l.close()

RECEIPTS=[{'year': 2016, 'raw_sha256': '315b1d55d11a1c1b0962194d4508da8df097daef13a81e562f1a951de7acb899', 'normalized_ticks_sha256': '37fa44589b2a608d3d5f2f2c15a4847d10f53d2924c64bca901d669c39461ec0', 'rows': 374400, 'valid': 374400, 'quarantine': 0}, {'year': 2017, 'raw_sha256': 'b56416bbbb53f1a770c263111dabdcbb1f3faec866805026b97b2737341ffc8f', 'normalized_ticks_sha256': '06e7a2e1d31847d2236a52493465d26d732045df4f29cc6558ad74a4d38919f4', 'rows': 373560, 'valid': 373560, 'quarantine': 0}, {'year': 2018, 'raw_sha256': '1270444d54f3c0209655d474b35585611e5699e3f13592b71a96f76096347992', 'normalized_ticks_sha256': 'a904bdf158f73e31687c0110fa6a3897bfb76dd432674949a0e2fc3286595bde', 'rows': 373560, 'valid': 373560, 'quarantine': 0}, {'year': 2019, 'raw_sha256': 'e3b9783108e39807de1cc4a329853730200f1456b98e82eacd4323cbe805442a', 'normalized_ticks_sha256': '290bea0f4c88060a18f349c6bfbf945b49653633dd8a6adb37da85a7983ba4b0', 'rows': 373560, 'valid': 373560, 'quarantine': 0}, {'year': 2020, 'raw_sha256': 'b6fd8dda59a35920fd9f034dbefac01c0ce528c241e5b21888184de5c92ece52', 'normalized_ticks_sha256': '73e1f52734a0a76631f4a591b3043f5e4b767b379de48570bb82511b0f817ba6', 'rows': 375000, 'valid': 374998, 'quarantine': 2}, {'year': 2021, 'raw_sha256': '7ba75b1e6a58dc38368643da9814490459efdefb9c6ed32ecd09d072bf80ca57', 'normalized_ticks_sha256': '3f297dda74d376455d9398c1dad968c701274672d4419f6b99908aba450250a2', 'rows': 374400, 'valid': 374400, 'quarantine': 0}, {'year': 2022, 'raw_sha256': '29a4ac766674f83243e40f646b65c142f08d3a73197a94c999f712c178f904d9', 'normalized_ticks_sha256': '177ff8c6e09fe0d735c4c4ef2927e62fe43d3aafe1551dfc93f3d6919345bb58', 'rows': 374400, 'valid': 374266, 'quarantine': 134}, {'year': 2023, 'raw_sha256': 'f5b2e7ccd9e2d73146466f0a99cff8da4bb9678c347353f88430a40ada261460', 'normalized_ticks_sha256': '4edda8ed8ea5738a4347917eaecb608f4e78183e5910158b0760b36688c53a7f', 'rows': 373497, 'valid': 373495, 'quarantine': 2}, {'year': 2024, 'raw_sha256': 'e342e586ab17e69e478524ead03e1b5b0fd107ec7b314b07410acb9a6cd5fb44', 'normalized_ticks_sha256': 'cba8cf36520b3478c8fd9116d671b109f4903fefbc2a95749eaacc607b41eefc', 'rows': 375000, 'valid': 375000, 'quarantine': 0}]
QUARANTINE={2020: [('2020.01.28 17:08:00', 'ba0afa271a2bc5a01fc76dde53d2fb505349748f9e7fdb4c6a9e137b5dbd14a5'), ('2020.01.29 13:57:00', 'fdd52c4f8b5aba09b48a4e7c00928af93f97296a24e33dfd659bfad42a16b728')], 2022: [('2022.07.14 19:47:00', '0025ab061268b6ea4025fd13b05d77436b2c430962e5f7b26201dadf2d240f21'), ('2022.07.14 20:08:00', '8a93b7547976fe2c7c3359b585d931245a4794ad72342e7e3a88fb153a0dbffd'), ('2022.08.22 14:30:00', '005f124506816be59897c0808dd6ee4076a502984dcdb624d72700acf67080ee'), ('2022.08.22 14:37:00', 'c450ca6aab8dd47f33fa96a7b688479aa4e8b985b219c46532bcc67a6921ae06'), ('2022.08.22 15:10:00', 'c7894c947a30700fa1cc41aed84f17b82596b8c92e3e8c8d8b1b76f7b64d179b'), ('2022.08.22 15:39:00', '0b4e3b2ae727f94cd1acc55f257069157bf3bd74798c823b35987e402def9db6'), ('2022.08.22 15:40:00', '43eec37c3e52456b0b39015347fbd269621179d9c359f52edbf9409a34699546'), ('2022.08.22 15:53:00', 'c9d75b50727eb65155976c18403e1cb9dd3b21a8786942ef8249e93a619593c8'), ('2022.08.22 16:13:00', 'be03150bf4d74062104cf567a86cbeeb75f2b51d181e8c927877353d5a07e1ab'), ('2022.08.22 16:34:00', '95f7067a540866fa1eda56e234581be6b2bd7263ed641a8ff0723f30f4187b10'), ('2022.08.23 17:16:00', 'bcd75f16c1395514347b0e04cf9e7f5558cbc47120425179aedcce558406a2d1'), ('2022.08.23 18:13:00', '740d8746e6d3134f9e459145dacbaa1d40b9b84c61c40d07a24c6e8f91d506ee'), ('2022.08.25 07:52:00', 'fca0984e9d37870648febae27e379c8b22daa89822d9e828105b7df52eb54222'), ('2022.08.25 07:58:00', '9566224674fbba866e8ea48d9241d66d218dd2ed0d4f40591577dfeb97f076ba'), ('2022.08.25 10:57:00', '4ed1e99dd339c6a8ecc551474de8bcdc6d49766e16531b0effd2bdb7c6ada483'), ('2022.08.25 10:58:00', '2712a9c3735de69ee5577f2d9d3b729d54d161188cc567e0632eead5da013932'), ('2022.08.25 11:07:00', 'feb7102cf7ee4cb7bce0703ea321a4c5989185103f740489dcd0801622a2828d'), ('2022.08.25 12:27:00', '3611ba04d9f4545dc620ee20ed7892f08d1bb5e68aa0436e9ed5f2b229ed3e63'), ('2022.08.25 12:56:00', '1104de6dab6d5c0eb4ba75eda67925cba08fa3e3843219049aa98995f4b22ae6'), ('2022.08.26 12:26:00', '9ae16575226208a30ff74e3cf7783546fe58cdf83fbf255be4bd7e9e9cf302b0'), ('2022.08.26 14:35:00', 'f4d3e99d473afb8f9133467fdc0ea44ee9429100e81ad875dc09c54b72871252'), ('2022.08.26 15:07:00', '0d9c1caa63ec4d51f2781a494b40a933bf1966cb0e24410de436b2684f6d423e'), ('2022.08.26 18:46:00', 'd56da7d5c7a867f1a49ca57b666ce0a4c8db30fbb3f66da61fc62e37f0375419'), ('2022.08.29 16:18:00', 'efb5a0cb0dd62e0b83a3e7b048ad2ac58aa17d2c7863c8ae60e72ae040f2c278'), ('2022.08.29 21:20:00', '3563201039726ff256f0f72af5ab68158886506d027a85b5be1e14a9548e614d'), ('2022.08.30 01:19:00', '714f1bb2217f6ff134db37681595660e2c67cbe3cbfd3596284981baddbe2488'), ('2022.08.30 01:20:00', '155fdc2ab357ce20909ab715af2a9dc4390e78fc7b0851e99f36e0a3d020bf48'), ('2022.08.30 01:21:00', '69133b1b652ee5a653ff2cf56d06f4b0e1a89a64df6d054b87b244ba944f76db'), ('2022.08.30 01:24:00', '733c8ae2f5492be17782272e5f4a80691b0c1521498ca598de759cd3d4d086d5'), ('2022.08.30 01:25:00', 'b4ec7d3e79ba601e83fed60339171c7750f855672270b05332417da402b45d3c'), ('2022.08.30 01:41:00', '0b93f944594bc22acef2f23213b4b0064c1353f9b09939bb389d47ecd7048a53'), ('2022.08.30 01:52:00', '4f20151cf70c98c414e37176f492221e3e0d13df32ef3bdc437811542986a315'), ('2022.08.30 02:29:00', '33635628db997eba2f128d5634d173dc3fb9f8d069cb36bdee6680c32c6ca899'), ('2022.08.30 06:47:00', '18bb9c1b3625b0f61e45fae11869830323deac373b83a41388127b5ee1d8a576'), ('2022.08.30 08:03:00', '4222109c029a5275b8f3cee57e6eb7b41ad960d5f40a438e79f6f11672f0f318'), ('2022.08.30 08:35:00', '7e1a95a1dcc866679db7c199f2ccb7b999444399ee6f2abc13c51b2c2c955fc6'), ('2022.08.30 09:07:00', 'd135bc103619f6b237ac4b3cb4ce1f7348f572beb58e7519c4ec5481ffc2ac14'), ('2022.08.30 09:11:00', '1e94392782c3ca936cd801a3dc7ea0027de2d5667fcfb66f8500e274bdc3afb1'), ('2022.08.30 09:22:00', '1598ec0fe0f1c3bae2f5b328ba87ec8567551d63ba8fd445c507a30f4cd62eef'), ('2022.08.30 09:31:00', '3b157fc7109cd0688399f27682477db8cb37b4f16112684734e829f22d470429'), ('2022.08.30 09:55:00', 'f072a11cdcc7f0a254939076dbbb280c2a32ddf4ab2490a8dc9ea764cb6194c4'), ('2022.08.30 17:23:00', 'bca6d78e1ce1558c40b700ad8c6c7ee75c226d766093d889897595728a41f538'), ('2022.08.30 18:10:00', '35e2481c3f9fa3b1dc8b0457474e3a8809f6a24dbf7fd7b552b79d6446888b23'), ('2022.08.31 15:04:00', '608bbbec8e1824da8b9b91db18b5481b2ac8f294ab188230fcacedcac7080628'), ('2022.08.31 15:22:00', 'eb5f088513e746cf2e55e43623f9b41461212c774f8e459eea17c974e2aad919'), ('2022.08.31 15:40:00', '654e2b04c6587e8f8efaea051f7a708115b909fc942982c46f9d7324e402c40e'), ('2022.08.31 15:46:00', '74fc01dec1127480519e0e9893ef6bc2bcb0bdfe492ef9896edf7b40047e5a4b'), ('2022.08.31 16:30:00', '31a2673dc336bcc16bfe2f4b158efb66471206b6df9394ed7a4e3c6eea287c83'), ('2022.08.31 16:32:00', '35091975f90c5f1e6c1e38b8a3efb64cd720ed4b73eba67ecf22e9681b1ea3d3'), ('2022.08.31 16:33:00', '81111a2c7834249728ad25013675a0cdb5b4dad3a2988d41549b5ac3018cde93'), ('2022.09.02 13:54:00', '9a339c6c230bb76b3b34b6a60f5b0e4180645b04fe304ae841f165f22fe9299f'), ('2022.09.02 13:55:00', 'c7e146483a56e62d0a748ece96a494dd53a517ac156547472554ab219ed7ad86'), ('2022.09.02 15:52:00', '3b5c38de8f80fedaea4954d62da35845e02cceba8ba40aec5267385c54bbc276'), ('2022.09.07 20:49:00', '7a38352d204bca306d551b30a8403f9eaf4645f54b41e5e8377931c0b8fb0793'), ('2022.09.07 20:50:00', 'e799d57e23d8997d71312952291ac4403d08a137a22b05bf5dc03bab5e808915'), ('2022.09.08 02:13:00', '822c16797ee2fd15cdb39c15334a5d90cd22bd874ca0008b4d64dedac378659c'), ('2022.09.08 02:16:00', 'ddcaf7c93dbed213cd4a035c39561153b75879915f6237554f58bbf6a2c05034'), ('2022.09.08 09:41:00', 'ea5600ffe0fb69f7e6cbcac4712cb18de412b2c8fac71c6b59d0cbd34af0c5aa'), ('2022.09.08 12:23:00', '82b6abf09ee9de62247f3d4b48c992e3f78a0ae5ca639a301300ef90ba6fb887'), ('2022.09.08 12:48:00', '4bb7accd15c09b1de9308b2bee3e405e0e4fc2b989b4faf04491e8f1b43e379f'), ('2022.09.08 12:55:00', '1f045d700aa9e59ee0137c95e092ccd01c56b3001df764dcc2929d70489e0e48'), ('2022.09.08 13:15:00', '90d5f1c57b8491768b2dff64262d33f47b1ad059d105b393c73447bd8a2c1d9e'), ('2022.09.08 13:16:00', '93df0158ba2e8feacc7594a75cf6ac68ea0cb9bcca5d7b24efccf260b4162580'), ('2022.09.08 15:59:00', 'f506b7edf7e9558d92f0eed2c6409ee532bb77d2a60655d8cae853726d0c79c8'), ('2022.09.08 16:00:00', '0a292a7bf2157353e96a8cb32670f0df5c0a3bc8c667fa521296124cb3daa563'), ('2022.09.08 16:02:00', '98ba0f5bab516680751baf90be53e115ac02e2efa84f1f3746351fd982c2b464'), ('2022.09.09 01:11:00', 'eeb2c80f4844702a44074b58f0a186a8ccdb2a346fff46cd38efa1cd022748ab'), ('2022.09.09 01:13:00', '7fafe3f4090dac9757dd56790b23f673b0909d9d4e17f5af73f5d377ee3e03a5'), ('2022.09.13 18:47:00', 'cc3f1a3fb1f539615739f337e0360ce16320c38571adac6559bf6b3c7475a30f'), ('2022.09.13 18:53:00', '26d99ea2513d3dcdfd3ad96fd9820729e36d379b0022ceb42163764b5ec670a2'), ('2022.09.13 20:01:00', '785640e500f4e0272a07224a21ccc5380a32b6add3c9cff4b83dd159fc3b412d'), ('2022.09.13 20:02:00', 'a0a32af3a1495b888dfff105ac8d819823c3c0fb0dce5c75eb08ffc8d8954e60'), ('2022.09.13 20:20:00', 'c9fe599e14b35ea64294b4bdcd8de88a1201e34be5e200edbdfd44dbc91dde18'), ('2022.09.13 20:22:00', 'b85d47a2b047017ccd5e07fa183fff12e06fa530c9ee28350d60e36f9a515c74'), ('2022.09.13 20:29:00', '1c3ae0fa927fa5431d269b3214e969a03b94dfb002c5d76d8586063317031610'), ('2022.09.13 20:30:00', '4dca7afd8bfe98219acba759a981c6895323a3db7c0f279bdbd399f8b64d3ac9'), ('2022.09.14 11:15:00', '86bb718a0b1a48e361c9c9907ac3e8ccc8516bbcff53d37a6ed4f33ba803b828'), ('2022.09.14 11:26:00', 'd0d23fd472252347b5ab748d6103be8f1d639f8e3a772a602f72c8fb31b515b4'), ('2022.09.14 12:27:00', '1193bf331b1b17a7d0dfaee12b2dd413aa0623de4d3e0e4fc3b2bca4829f5bd3'), ('2022.09.14 14:21:00', 'a8aae86e370689bfb8c80bd73bdee8521784eb5dea2eaa2312c8c12aee0d9006'), ('2022.09.14 15:06:00', '28a4d3ef90a77de4dfbb75e104db83bf368fc4e7990416b2b611971c71d26d00'), ('2022.09.14 15:07:00', '9b4a67f49b78be1f9b98c371c65c1c766fa1a8de6f84fecdae0205d13e8c6cbd'), ('2022.09.14 15:54:00', '4690b889f3ad6dd313ce8ca314fbae829ee92cec7f80ceb30ecf26570927b254'), ('2022.09.14 18:41:00', '42015848e3ebf1a3a7bd28a6bccd48d221ef83ad343527bda58e7453c9690c6f'), ('2022.09.14 18:45:00', '3cb13496227c57bcd3747462fa90a76851397ed109e858a849dd5a9f74d556cf'), ('2022.09.14 18:46:00', '46950fa7ef12141423527983c8726de6cfc99faf5070754e62b868ab444a99ca'), ('2022.09.14 18:48:00', '60add25e63f43f75ca014ff4fb89ad2ec4c53c90f2042591729fe7c5b401c51c'), ('2022.09.14 19:15:00', '9d9b8fd9bfac8495438cda345feac7a4546cd00c325c94480593bfa5898131b9'), ('2022.09.14 19:36:00', '74595d27466c6387607aa0791a09e88c1804237b9416849a41fe9cc3e47f7e07'), ('2022.09.14 19:37:00', '0e1a2a39a264c2b36f8d95adba4c4ca5321e08d5d8217da339d6f74582421936'), ('2022.09.15 16:50:00', 'ad6a81446ad25f3babeaf0ff389352652525c5df5955bfcc8ba6d362d75ab9e1'), ('2022.09.15 16:51:00', '1620f8ff5fe7691b1a32b70fb859d78cea9e1647d0787726791796ac36b6c5c5'), ('2022.09.15 17:04:00', 'b76b7ed052479a76323651f3b92d439a9dfb40dfc149226be408e04f147131b7'), ('2022.09.15 17:05:00', '48ca8d93752221c77b7440ae59112ea80763fe5e913750051d3ed70750aca692'), ('2022.09.15 17:19:00', '6fb8e729a9b2c7727fcaac8302d436cf10f72ce993ee7c8dbeca84826357c47b'), ('2022.09.15 19:24:00', 'e89aba972911bfaeea0dc1f327fcd2cbd6af914856f8fcde0a37510fe385c8c4'), ('2022.09.15 19:27:00', 'b3af79f030c855afeb0b29f46bbda62f98071ceab1b8059bbd92e4988cf267ee'), ('2022.09.15 19:28:00', '8d84e958b7fecad2ed16144d741febce7fde8d0b9fc21efc2872ec3623919763'), ('2022.09.16 04:57:00', '432b52ed30581df81f9114defe54a75f7458fc79a8e32133daaa9d9ab923852b'), ('2022.09.16 20:47:00', '273f9efa2140b252e995585439d9492384803be9d3ba792afdf7fe32ad55c4a8'), ('2022.09.16 20:53:00', '41405f338ac3618f44185e5118b07c2076a4e6c646d1620869c6627f2d5c3af9'), ('2022.09.19 05:54:00', '2d11e7778d81ee115e520a50f7513312372e6cfc92b09a3ada2be56cc115c054'), ('2022.09.19 06:05:00', '089c0dd87e571c9519dbb1719809c3256c2a317307d4958bde6ca460e4c5d833'), ('2022.09.19 06:06:00', '2014655befb6f39628e86ef0ae70689a51bc02a5cb4abedfda14d4ed300d887b'), ('2022.09.19 06:07:00', 'c709cb1a6979b047a97b7b94a103c8d07a2a6c6609edd39cad91830467464e7a'), ('2022.09.19 06:08:00', 'ec25dc7b307a24bcaf08f3b88f17895c3279133c1eeb6156614fe59a5e09305c'), ('2022.09.19 06:11:00', '7d3c2552bd2621ac1fe9f8cdd1467c8500d010b53477b863a82548dd9475b699'), ('2022.09.19 06:13:00', '0128da29f073ba27cdb55748e5ea8f98bfc8c0d8b36519d22181ee98da65865a'), ('2022.09.19 14:13:00', '8fada0e7b087300316ebcd70ff3d985a5f36ab7cefc81ab637a375b390068946'), ('2022.09.19 17:40:00', '37ae8605cb33e710a41d11f8ddeaaabcda2e0bb8f1466fe1323ce9d74cb560be'), ('2022.10.26 15:51:00', '5f7ec08da8c71f6c64ad8f43691efedec96c5f4a81b299d655ec82ded0c805db'), ('2022.10.26 15:53:00', '154e4c40e0fa311868df74e5b2983a457a70e6b946e2416dd574111148fca617'), ('2022.10.27 17:56:00', 'dc39ad3bb72157ccaf3b769be4c067caaa365b63396296ecee5b2d7275f0c893'), ('2022.10.27 18:21:00', '512346a996136a1a396cb06840d70bd478066b46c7d4fc8245fbe4921273a039'), ('2022.10.27 18:31:00', 'eb323b7f454737d97fd08db780bc9ed7feadab306d73f26e5cbe3bff24748e54'), ('2022.11.07 11:17:00', '907e32efd8b434d1eb2b5af7e5cc4bb503c51ce16faa53c17f1558e90b6bdae0'), ('2022.11.07 18:01:00', '0747e09ddfbe9b8b4c63b0c00809a6eab0b5ea01e81398474c7347db377ab5f3'), ('2022.11.07 18:29:00', '41c0a645747d2983b188f50c5c508abcaeb30723e49561bde66d2d45cd31be5e'), ('2022.11.08 07:35:00', 'd4e028ba8d0620cb415a8e753cb1d421c9dcfc4a55556d7b2e96d007d79b459f'), ('2022.11.08 07:36:00', '0173cf7d3080597fc06f8a1879497a510823b8f3a27c3d6b19fee4c81dd936aa'), ('2022.11.08 07:43:00', '8eced809fbb10d6cb073e322a4e88a4745e65dfbaf5c95c6aa4e53cc1378156c'), ('2022.11.08 08:29:00', '02a1dcf4bd1fec674837e2631c17c121b058a5420ba95b0aafc4445c3b9b5017'), ('2022.11.08 10:07:00', '566a7c53bf53f9662ccc21897d96d086509a955c3d4836b06fafad9028ed2a94'), ('2022.11.08 11:56:00', '3716f55787a40d28052accf7ba85abc31af97327a2668d64141605f88f08b176'), ('2022.11.08 12:35:00', '57d8d3a8a1120115e36c5f83fbbe646a3a525f33fc94d8f873c3111c0e519ad0'), ('2022.11.08 13:09:00', '561c9f5e79b76df4f9111dc40de69313355ef23d7b5b67214ef0a0cf8c4e2220'), ('2022.11.08 13:17:00', '98df80f26c8343ede4d40f8fc894409fe0c3afc7f84de31f648b8a45294f68e1'), ('2022.11.08 13:31:00', '0ac97ee3f53ff7bbcb6afa3c747184e7416da79192e7eda4ef7e22f99c193783'), ('2022.11.08 13:34:00', 'daa2de4ab454a62ff5d0f9f8b8edbcc1ba6de357b4a3ca826c547b93326d2e34'), ('2022.11.08 14:07:00', '7833010b36b6ecf7347be9323aee94698ec15204ba9def74168ce8013e81c50b'), ('2022.11.08 15:21:00', '03603f2e7076a354a122c89cd21373689dfad290667737ae87cb963747379683'), ('2022.11.10 09:58:00', '12f718e65bff083f3221f2e337a38e945b8fab35e49da802c727935b160ef618'), ('2022.11.10 10:01:00', '16ba7133cb1b712fc3f97f245204fd1e4af2ba35e162f09b769e9547bff77f21'), ('2022.11.10 10:47:00', '6e35c2c0f75cc68df3d7abb3c1f91b75fb7af5693a19a39cfdd54255a640e79d')], 2023: [('2023.07.10 23:33:00', 'bc3dbe42edbe41f5c66bf173de0907ca6c6f0b45e6d019105f0b72198e3ab32a'), ('2023.12.22 06:49:00', 'a50d128ec4734f236719d4978a42e5f9cca5f5a0368a12668f5d94b572e1dade')]}

def load_historical(path):
    """Certify normalized source year-by-year; stop at 2025 without processing it."""
    from fuente import validate,HEADER
    total=sum(r['valid'] for r in RECEIPTS)
    t=np.empty(total,dtype=np.int64);b=np.empty((total,4),dtype=np.int64)
    k=0;offset=0;count=0;times=[];h=hashlib.sha256();seen=set()
    records={r['year']:r for r in RECEIPTS}
    patt=re.compile(rb'\d{4}\.\d\d\.\d\d \d\d:\d\d:00')
    y=2016;allowed=set(QUARANTINE.get(y,[]));qstamps={s for s,_ in allowed}
    def finish(year):
        nonlocal offset,times,h,count,seen,allowed
        rec=records[year]
        assert count==rec['rows'] and len(times)==rec['valid'] and seen==allowed,('coverage/year',year,count,len(times))
        assert h.hexdigest()==rec['normalized_ticks_sha256'],('normalized hash',year)
        ts=pd.to_datetime(times,format='%Y.%m.%d %H:%M:%S').tz_localize('Europe/Helsinki',ambiguous='raise',nonexistent='raise').tz_convert('UTC').as_unit('ns').asi8
        t[offset:k]=ts;offset=k
        print(year,len(ts),'M1 normalized SHA PASS',flush=True)
        times=[];h=hashlib.sha256();count=0;seen=set()
    with path.open('rb') as f:
        assert f.readline().strip()==HEADER,'unexpected header'
        for raw in f:
            line=raw.rstrip(b'\r\n');p=line.split(b',');year=int(p[0][:4])
            if year!=y:
                assert year==y+1,'year order'
                finish(y);y=year;allowed=set(QUARANTINE.get(y,[]));qstamps={s for s,_ in allowed}
                if y>2024:break
            count+=1
            assert patt.fullmatch(p[0]),'timestamp grammar'
            stamp=p[0].decode('ascii')
            if stamp in qstamps:
                tag=(stamp,sha(line))
                if tag in allowed:
                    assert tag not in seen
                    seen.add(tag);continue
            assert len(p) in (10,11) and all(v.isdigit() for v in p[1:]) and all(1<=len(p[i])<=5 for i in (2,4,6,8)),('grammar',stamp)
            a=tuple(int(p[i])*100000+int(p[i+1].ljust(5,b'0')) for i in (1,3,5,7))
            o,hi,lo,c=a;assert 0<lo<=min(o,c)<=max(o,c)<=hi<2**63,('OHLC',stamp)
            h.update(p[0]+b';'+b';'.join(str(v).encode() for v in a)+b'\n')
            b[k]=a;k+=1;times.append(stamp)
        else:
            assert y==2024
            finish(y)
    assert offset==k==total
    cut=pd.Timestamp('2025-01-01',tz='UTC').value
    validate(t,b,cut)
    return t,b

def bench(t,b,tensor):
    # Only compare preopening features, never labels, ranks or outcomes.
    m=pd.read_csv(tensor/'muestras.csv',usecols=['row_id','year','phase','start','end'],nrows=11237)
    assert m.year.max()==2024 and len(m)==11237
    with np.load(tensor/'contexto.npz',allow_pickle=False) as z:
        assert z['c122_features'].tolist()==list(names)
        assert np.array_equal(z['row_id'][:len(m)],m.row_id)
        X=z['c122'][:len(m)].copy()
    ids=[8821,11200,11236]
    records=[]
    for i in ids:
        row=m.iloc[i];n=np.searchsorted(t,row.start);start=time.perf_counter()
        x,atr=build(t[:n],b[:n],row,list(names))
        elapsed=time.perf_counter()-start
        np.testing.assert_allclose(x,X[i],rtol=1e-9,atol=1e-9,equal_nan=True)
        start=time.perf_counter()
        model=joblib.load(W)
        # Check inference plumbing without accessing the realized result or comparing predictions.
        r=mc.r50_from_features(model,x,list(names),int(row.start),int(row.start),atr)
        assert np.isfinite(r)
        infer=time.perf_counter()-start
        rec=dict(row_id=int(row.row_id),year=int(row.year),phase=row.phase,features_seconds=round(elapsed,3),load_inference_seconds=round(infer,3),peak_RSS_MiB=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1))
        records.append(rec);print('PASS C122 / timing',json.dumps(rec),flush=True)
    return records

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--archivo',type=Path,required=True);ap.add_argument('--modelo',type=Path,required=True);ap.add_argument('--tensores',type=Path,required=True);args=ap.parse_args()
    assert __debug__
    W=args.modelo.resolve();assert sha(W.read_bytes())==WS,'frozen weights hash'
    names=joblib.load(W)['features122'];assert len(names)==122
    print('R14.6-C1 | technical only | 2016–24 | no fit, no metrics',flush=True)
    source_tests();synthetic()
    print('Synthetic named checks:',len(checks),flush=True)
    begin=time.perf_counter();t,b=load_historical(args.archivo);print('Source total:',len(t),'seconds:',round(time.perf_counter()-begin,3),flush=True)
    bench(t,b,args.tensores)
    assert sha(W.read_bytes())==WS
    print('FIN R14.6-C1 PASS. No performance evaluation or changes to model/state.',flush=True)
