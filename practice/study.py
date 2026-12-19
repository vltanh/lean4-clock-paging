"""Build the PDF from checked-in data. Run analyze.py first."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor,Color
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from xml.sax.saxutils import escape
from csv import DictReader
import matplotlib
import statistics
d=Path(matplotlib.get_data_path())/'fonts/ttf'
p=Path('/usr/share/fonts/truetype/artifacts/ibm-plex-sans')
for name,fn,fallback in [('Sans','IBMPlexSans_400Regular.ttf','DejaVuSans.ttf'),('Bold','IBMPlexSans_700Bold.ttf','DejaVuSans-Bold.ttf')]:
    pm.registerFont(TTFont(name,str(p/fn if (p/fn).exists() else d/fallback)))
pm.registerFont(TTFont('Math',str(d/'STIXGeneral.ttf')))
pm.registerFontFamily('Sans',normal='Sans',bold='Bold',italic='Sans',boldItalic='Bold')
c=Canvas('clock_practice.pdf',pagesize=(612,792))
c.setTitle('CLOCK in practice | Evidence for Linux and PostgreSQL')
c.setAuthor('Cache research • reproducible study')
ink='#112D3F'; teal='#006859'; muted='#476173'; orange='#8E390B'; bg='#E6F5EF'; rust='#FAE9DE'; pale='#F1F5F7'; border='#C5D7DC'
L=44; R=568; W=R-L
def text(x,y,s,f='Sans',size=10,col=ink,align='left'):
    c.setFont(f,size);c.setFillColor(HexColor(col))
    {'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[align](x,y,str(s))
def line(y,clr=border):
    c.setStrokeColor(HexColor(clr));c.setLineWidth(.72);c.line(L,y,R,y)
def rect(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,y,w,h,stroke=0,fill=1)
def para(s,size=11.1,lead=15.1,gap=9,clr=ink,shade=False):
    global y
    pad=10 if shade else 0
    q=Paragraph(s,ParagraphStyle('s',fontName='Sans',fontSize=size,leading=lead,textColor=HexColor(clr),splitLongWords=0))
    _,height=q.wrap(W-2*pad,700)
    if shade:
        rect(L,y-height-2*pad,W,height+2*pad,bg)
        rect(L,y-height-2*pad,3,height+2*pad,teal)
    q.drawOn(c,L+pad,y-height-pad)
    y-=height+gap+pad*2
def note(s):para(s,9.5,13,10,muted)
def h(s):
    global y
    text(L,y-15,s,'Bold',14,teal);y-=23
def title(num,section,t):
    global y
    text(L,754,'CACHING    /    '+section.upper(),'Bold',9.2,teal)
    text(R,754,'EVIDENCE REVIEW     •     17 DEC 2026','Sans',9.2,muted,'right')
    line(744,teal)
    size=min(25,24*W/pm.stringWidth(t,'Bold',24))
    text(L,703,t,'Bold',size)
    y=684
    c.bookmarkPage(str(num));c.addOutlineEntry(t,str(num))
    line(43);text(L,26,'CLOCK IN PRACTICE     /     '+section,'Bold',8.5,muted)
    text(R,26,f'{num}   /   8','Bold',9,teal,'right')
def finish():
    print(c.getPageNumber(),round(y,1))
    if y<45:print('TOO LOW')
    c.showPage()
def table(rows,widths,ht=21,sz=10.3,mark=-1):
    global y
    assert sum(widths)==W
    for i,row in enumerate(rows):
        x=L
        rect(L,y-ht,W,ht,ink if i==0 else bg if i==mark else pale if i%2 else '#FFFFFF')
        for j,(s,width) in enumerate(zip(row,widths)):
            a='left' if j==0 else 'right'
            font='Bold' if i==0 or j==0 or i==mark else 'Sans'
            size=min(sz,sz*(width-12)/max(1,pm.stringWidth(str(s),font,sz)))
            if size<8.4: print('SMALL',s,size)
            text(x+7 if j==0 else x+width-7,y-ht/2-size*.33,s,font,size,'#FFFFFF' if i==0 else teal if i==mark else ink,a)
            x+=width
        y-=ht
    line(y);y-=11
def math(s,sz=15):
    global y
    rect(L,y-30,W,30,pale)
    text(306,y-20,s,'Math',sz,ink,'center')
    y-=38
def heatmap():
    global y
    data={(r['trace'],int(r['pct'])):float(r['pct_more_misses']) for r in DictReader(open('results/admission.csv'))}
    cols=[1,2,5,10,25,50];w=74
    rect(L,y-20,W,20,ink)
    text(L+7,y-14,'Trace','Bold',10,'#FFFFFF')
    for j,k in enumerate(cols):text(L+80+w*(j+.5),y-14,f'{k}%','Bold',10,'#FFFFFF','center')
    y-=20
    for t in ['OLTP','P2','P3','P6','P7','P9','P12']:
        rect(L,y-22,80,21,pale);text(L+7,y-15,t,'Bold',10)
        for j,k in enumerate(cols):
            v=data[t,k];x=L+80+w*j
            col=('#C9EBE3' if v<0 else '#FEF2EB' if v<1 else '#FADCC6' if v<5 else '#F5C39D' if v<9 else '#ECA477')
            rect(x+1,y-22,w-1,21,col)
            text(x+w/2,y-15,f'{v:+.2f}','Bold',10,teal if v<0 else '#732F12','center')
        y-=22
    y-=8

title(1,'Decision','Keep the bit clear. Test prefetch first.')
para('Setting the reference bit on insertion improves CLOCK’s worst-case miss guarantee. In our storage replays it usually cost more misses and always required more work to find a victim. The strongest Linux experiment is to skip prefetch work when the required metadata is cached.',12.4,17.3,14)
table([['Decision','Evidence','Recommendation'],['Linux dm-bufio','Marking raised scan work in 42 / 42','Keep clear insertion'],['Linux dm-verity','24 of 24 cases used fewer lookups','Test the cached-block check'],['PostgreSQL','Misses and sweep work diverged','Profile before changing policy'],['Cache capacity','4 small reversals in 74 trials','Test operating sizes directly']],[121,207,196],26,10.3,2)
h('Why the decision differs from the worst case')
para('At equal capacity M, starting a one-bit CLOCK page at zero gives a sharp worst-case ratio of <b>2M − 1</b> against the offline optimum. Starting at one improves it to <b>M</b>. Both choices have the same sharp worst-case scan bound against that optimum. The words that attain the two extremes can differ. Page 5 gives the exact finite result.')
para('On seven full historical traces, marking each new page raised misses in <b>32 of 42</b> paired comparisons and raised total inspections in <b>all 42</b>. At 5% of the distinct pages or more, clear insertion won both measures in 27 of 28 cases. Percentages in this report compare counts at the same capacity.')
h('What the Linux evidence supports')
para('We compiled the Linux v6.18 dm-bufio ring functions in a single-threaded userspace harness [14]. The simulator agreed on each victim and hit, and on cumulative inspections, across 72,609,822 replay steps with clear insertion. The six workloads used for the metadata experiment are projections onto an assumed read-only image. They were never captured from a running dm-verity device.')
para('<b>Decision boundary.</b> Keep the existing default. Compare a kernel with and without the cached-block prefetch check [16] on the intended device. A reduction in logical lookups cannot establish a latency or throughput gain.',11.0,15.4,10,ink,True)
note('Reading guide    Pages 2–4 cover the experiments and deployment tests. Page 5 gives the proof. Page 6 describes the data. Pages 7–8 assess prior work and link the sources.')
finish()
title(2,'Demand replay','The admission bit has a measurable cost')
para('Each column is a capacity as a share of the distinct page IDs in that trace. Entries show the relative change in misses when switching from clear to marked insertion. A positive value means more misses. Each comparison starts empty.')
heatmap()
note('Relative change in percent. Green cells favor marking. Orange cells favor clearing. OLTP uses native database IDs. The six workstation traces use 4 KiB pages. Full numbers are in results/admission.csv.')
h('How to price the exception')
para('Let a miss cost <b>r</b> times one slot inspection, excluding the inspection work itself. Score each policy by <b>r × misses + inspections</b>. A policy that saves D misses but adds S inspections wins in this model exactly when r exceeds S/D. Estimate r on the target machine and check end-to-end results.')
table([['Trace and capacity','Misses, clear','Misses, marked','Extra inspections','Break-even r'],['P7 at 10%','1,209,427','1,322,033','1,080,756','Clear wins'],['P3 at 50%','135,362','132,877','63,004','25.35'],['P2 at 50%','298,023','335,320','261,262','Clear wins']],[119,93,104,119,89],21,9.7)
para('The median change was <b>+2.06% misses</b> and <b>+56.60% inspections</b>. Counting only the last 80% of requests without a reset still gave 32 losses for marking. At original block granularity, marking lost on misses in 35 of 36 workstation cases. These are repeated tests on related workloads.')
h('Why a larger cache is rarely the first concern')
para('Clear CLOCK had four reversals when adding one slot across 74 pairs. The largest was P9 at 32,768 slots, rising from 614,465 to 614,504 misses (+0.00635%). Marked CLOCK had nine. Doubling the capacity reduced misses in all 74 pairs for both policies. Measure a few sizes around the actual operating point before using a worst-case ratio to justify spending.')
finish()
title(3,'Linux','Skip redundant metadata prefetch work')
para('The dm-verity target can prefetch a cluster of hash blocks before verification [15]. Eric Biggers proposed skipping the queued work if all required non-root blocks are cached or all required leaf blocks are already cached and verified [16]. We modeled his check, including its lookup and reference-bit effects. The proposal is prior work.')
h('The size of the opportunity depends on clustering')
table([['Change from the matching baseline','Lookups','Block loads','Fewer loads'],['Check first, 64-block cluster','−87.64%','−14.90%','19 / 24'],['Check first, exact ranges only','−16.50%','+0.18%','4 / 24'],['Mark insertions, 64 blocks, no check','+0.06%','+1.42%','6 / 24'],['Ignore prefetch hits, 64 blocks, no check','−0.001%','+11.24%','2 / 24']],[253,86,92,93],22,10.1,1)
note('Median paired changes over six workstation traces × four capacities. Lookups count calls to the abstract metadata cache, including the new checks. Loads count insertions. The model completes each prefetch before the corresponding demand. Real I/O may overlap or merge.')
para('With 64-block clusters, the median fraction of requests skipping queued work was <b>94.50%</b>. Lookups fell in 24 of 24 cases. Loads fell in 19, tied in four and rose in one. When prefetch ran entirely after its own demand, the median lookup reduction was 87.63%. These two schedules test ordering sensitivity and do not bound concurrent behavior.')
h('A reason to measure the downside')
para('For P7 with 2,048 metadata slots, the cached-block check cut lookups from 51,597,480 to 5,868,632. Loads rose by 263. At request arrival, 35,458 requested leaf blocks were absent, up from 32,186 out of 763,337. The check can forgo useful read-ahead even while it removes work.')
para('On the uniform-random control at 512 slots, checking first with exact ranges <b>increased</b> modeled lookups from 777,057 to 901,899 (+16.1%). On the sequential control, narrowing the cluster after adding the check increased absent leaves from 19 to 1,024. Both results argue for a separate cold and sequential test.')
para('<b>External device evidence.</b> Biggers reported 26.6k to 45.0k IOPS on one warm Pixel 9 random-read test at queue depth 32 in default mode, with a 256 KiB cluster. He reported no measurable change for cold random reads [16]. The device results belong to the patch author.',10.8,14.6,5,ink,True)
finish()
title(4,'Validation plan','How to turn the results into a decision')
h('Linux   /   Compare four configurations')
para('Check the target tree for an equivalent cached-block test first. In a disposable test environment, cross two factors on the same device and image. Switch the check off or on, and use the deployed prefetch cluster or an exact range. In the audited code a zero cluster removes alignment and widening. It still requests the needed blocks. Keep the verification path and integrity settings fixed.')
para('Measure warm and cold random reads, sustained sequential reads, and a representative boot or application start. Vary queue depth and memory pressure. Interleave repeated runs. Report CPU time per I/O, latency percentiles, throughput, metadata bytes read, worker submissions and inspections per eviction. Separate cache hits, in-flight reads, pinned or dirty victims and failed searches.')
para('<b>Adoption rule.</b> Require a repeatable improvement on the workload that matters and compliance with its tail-latency and I/O budgets. If only the logical counters improve, retain the deployed behavior. The cluster size is a separate decision from whether to schedule the work.',10.9,15,10,ink,True)
h('PostgreSQL   /   Distinguish scan cost from storage cost')
para('The ordinary buffer strategy uses a capped usage count. Repeated pins, special access strategies, concurrency and dirty pages change its behavior [17]. In replay, starting at one and raising the cap from one to five reduced misses in 30 of 42 cases, with a median change of −1.51%. Inspections rose in all 42, by a median 15.66%. Compared with clear one-bit CLOCK, cap five saved a median 0.02% of misses while adding 89.06% more inspections.')
para('Capture pg_stat_io deltas by context, sample pg_buffercache_usage_counts() where available, and profile victim selection [18]. Separate a working set that fits the OS cache from one that reaches storage. Check index residency and query p99 as well as throughput. Greg Burd reported better index residency and comparable throughput in a 2026 HOT/COOL experiment [19]. This replay does not implement that patch.')
para('A useful exception is P9 at 50% of the footprint. Cap five saved 26,042 misses over clear one-bit CLOCK at an extra 582,359 inspections. This favors the counter if a miss costs more than 22.36 slot inspections in the two-cost model. The trace does not measure actual PostgreSQL query times.')
h('An exploratory prefetch rule we would leave out')
para('We also tried forward prefetch only on contiguous reads, capped by one credit earned per leaf verification. It increased loads in all 24 comparisons with gated exact ranges, by a median 13.30%. Half the cases had more absent leaves. The bounded speculative work is real, but this rule did not earn a general recommendation.')
finish()
title(5,'Mathematical extension','Exact worst-case misses and scan work')
para('Consider an empty, fixed ring of M slots. A miss must install the unit page with initial integer credit b. A hit increments up to C, with 0 ≤ b ≤ C. From the hand, decrement each positive counter, replace the first zero and advance. There are no vetoes, bypasses or prefetches. Count one inspection for each visited slot on a full miss, including the victim. Empty fills cost zero inspections.',10.9,14.4)
para('Fix an optimal offline m-slot cost j, where 1 ≤ m ≤ M. Put d = M − m + 1, U = C + 1 and B = b + 1. For j ≤ M the maxima are j misses and zero inspections. For j &gt; M write j − m = qd + e with 0 ≤ e &lt; d. The same request word attains both maxima below.',10.9,14.4)
math('Gmax = j + (m − 1) ⌊qU / B⌋                  Tmax = qUM − (d − 1 − e)',14.8)
h('The last partial sweep sharpens the scan bound')
para('Run the comparator just before CLOCK on each request. Immediately before inspection 1 it has incurred at least M + 1 = m + d misses. At any inspection its pending page is absent from CLOCK, leaving at least d residents outside the comparator. Across UM inspections every slot is visited U times. Each later resident outside the comparator must have been requested in that interval or it could not have entered or survived. Each then cost a distinct comparator eviction. A page pending at the earlier boundary was already in the comparator.',10.7,14.2,7)
para('More generally, across UM − s inspections for 0 ≤ s &lt; d, at most s slots have fewer than U visits. Thus at least d − s comparator misses are needed. If inspection 1 + (q − 1)UM exists, the comparator has spent at least m + qd by then. With s = d − 1 − e, reaching the inspection UM − s positions later needs e + 1 further misses, one too many. Otherwise the bound is immediate.',10.7,14.2,7)
h('Why a single word realizes both extremes')
para('Use the construction of the accompanying CLOCK note, §§2–3. Each round first consumes d − 1 empty or obsolete slots. It then inspects the m − 1 shared slots U times each and the d discarded slots U − 1 times each, plus one final eviction. This costs UM − (d − 1) inspections. The first round’s empty fills are free. Each later round adds d − 1 inspections for its obsolete slots and the final e replacements add e. Each shared slot yields one extra miss every B visits. Summing proves simultaneous attainment.',10.7,14.2,7)
para('<b>Consequence.</b> For nonnegative a and c, the exact maximum of aG + cT is aGmax + cTmax. The supremum of T/j is UM/d, independent of admission b. At fixed M, raising b to C also forces CM + 1 inspections on the first full miss. The worst total, worst single scan and observed average answer different questions.',10.6,14.4,8,ink,True)
para('An implementation check follows by counting credits. From empty, T equals full replacements plus b times all insertions plus successful hit increments, minus the sum of final counters. Each inspection either spends one credit or replaces a page. The replay checks this identity.',10.5,13.6,8)
note('Verified on 31,416 attaining words. An independent state search checked all three maxima for 1,100 small parameter sets. This is a derivation in this study. Priority is unconfirmed.')
finish()
title(6,'Methods','What was measured and what transfers')
h('Demand study   /   12,101,637 requests across seven traces')
para('We used complete OLTP, P2, P3, P6, P7, P9 and P12 files from the ARC collection [9, 20]. The choice is a convenience sample limited to retrievable complete files. The P files describe Windows NT workstation reads below upstream caches. OLTP is a database trace, with its page IDs preserved. Other ARC workloads and modern server workloads may behave differently.')
para('For each P record we converted its 512-byte block range to all overlapping 4 KiB pages in increasing order. We preserved repetitions between requests. A second run used 67,577,481 original sector references. Capacity was the floor of 1%, 2%, 5%, 10%, 25% or 50% of each trace’s distinct pages. Sizes were selected using the full trace for descriptive comparisons. These observations are paired, correlated and deterministic.')
para('The seven policies were FIFO, LRU, farthest-in-future MIN, both CLOCK admissions and two capped policies starting at one. All used the same ordered stream. A separate grid compared K, K + 1 and 2K for powers of two from 64 to 65,536 with 2K within the footprint. The small CloudPhysics example was used for checks only, consistent with its maintainers’ warning [21].')
h('Metadata study   /   3,405,306 input ranges')
para('Each P range was treated as one read against a hypothetical 8 GiB image. Both block sizes were 4 KiB, with 128 entries per hash block and the tree starting at block 1. Cache budgets were 128, 512, 2,048 and 8,192 metadata slots. The simulator models a first leaf lookup, a full path walk on an unverified leaf, verified state until eviction, and the source’s non-root prefetch ranges [15]. There is no cryptographic computation.')
para('A 256 KiB cluster covers 64 metadata blocks, enough entries for 32 MiB of data. Each selected small working set can therefore experience severe amplification. A “load” is a modeled insertion. It does not count physical I/O operations. The absent-leaf statistic samples required leaf blocks before issuing that request. It measures readiness, not latency.')
para('The conditional prefetch check probes the leaf range first. A miss leads to the usual worker. If every leaf is present and verified, the check skips the worker immediately. Otherwise it checks the remaining non-root levels for residency. Successful lookups mark the corresponding entry. Verification work remains mandatory.')
h('Limits on extrapolation')
para('The harness used ordinary serial list and atomic operations with all victims eligible. Real dm-bufio clients share a budget, move dirty buffers, can fail to reclaim, and experience pins and concurrency. Each modeled range completes in isolation. Request merging, queue delays, overlapping prefetch, storage costs and real address layouts require device measurements. No kernel module was loaded or production setting changed.')
finish()
def source(index,head,url,desc):
    global y
    font=10.8
    text(L,y-11,f'{index:02d}','Bold',10.2,teal)
    x=L+25
    font=min(font,493/pm.stringWidth(head,'Bold',1))
    text(x,y-11,head,'Bold',font,ink)
    c.linkURL(url,(L,y-15,R,y+1),relative=0,thickness=0)
    y-=14
    p=Paragraph(desc,ParagraphStyle('e',fontName='Sans',fontSize=9.95,leading=12.9,textColor=HexColor(muted)))
    _,ht=p.wrap(W-25,300)
    p.drawOn(c,x,y-ht)
    y-=ht+9
    line(y+4)

title(7,'Literature I','What remains a research contribution?')
para('The strongest candidate is the joint finite maximum for arbitrary admission credit and cap, together with the first possible anomaly by miss count. Earlier work already covers the existence of CLOCK anomalies and the marked-bit competitive bound. The linked sources distinguish these claims.',10.9,14.5,13)
source(1,'Bélády, Nelson & Shedler, 1969   /   The original anomaly','https://research.ibm.com/publications/an-anomaly-in-space-time-characteristics-of-certain-programs-running-in-a-paging-machine','Established the historical FIFO problem. The date applies to the phenomenon. It does not establish that the exact generalized CLOCK question was posed in 1969.')
source(2,'Fornai & Iványi, 2010   /   FIFO anomaly is unbounded','https://arxiv.org/pdf/1003.1336','Proves unbounded growth across capacities and discusses cyclic extremizers for fixed sizes. The earlier companion note gives a candidate exact FIFO formula and a per-page proof.')
source(3,'Sleator & Tarjan, 1985   /   Amortized efficiency of list update and paging rules','https://www.cs.cmu.edu/~sleator/papers/amortized-efficiency.pdf','The resource-augmentation baseline compares online and optimal caches. Its denominator is an offline policy. This differs from running one policy at two sizes.')
source(4,'Peserico, STACS 2019   /   Paging with dynamic memory capacity','https://doi.org/10.4230/LIPIcs.STACS.2019.56','Theorem 8 proves dynamic conservativeness using marking on access. Its argument requires that a newly loaded page survives an initial unmarking pass.')
source(5,'Consuegra et al., 2017 preprint   /   Analyzing Adaptive Cache Replacement Strategies','https://arxiv.org/pdf/1503.07624','Section 2 loads pages clear. Theorem 6 gives the marked-case ratio. Inserting a new clear page can offset the rank decrease of a marked survivor. The mismatch concerns this version and convention.')
source(6,'Algorithm   /   CLOCK algorithm, Pitfalls','https://algorithm.tamnd.com/clock/','An independent online explanation gives a two-frame counterexample. Our 26-request example has 20 misses versus 8 optimal. Repeating the block defeats any fixed additive allowance at ratio two.')
source(7,'Cornell CS 4410, 2021   /   Finding an anomaly in CLOCK with Harmony','https://www.cs.cornell.edu/courses/cs4410/2021sp/schedule/slides/13.White.pdf','A concrete prior anomaly example. Our claim concerns every pair of capacities, including the smallest possible number of small-cache misses.')
source(8,'Nicola, Dan & Dias, SIGMETRICS 1992   /   Generalized CLOCK','https://research.ibm.com/publications/analysis-of-the-generalized-clock-buffer-replacement-scheme-for-database-transaction-processing','Analyzes weights and skew with an independent-reference approximation. The choice of initial and maximum counters has a long empirical history.')
source(9,'Megiddo & Modha, FAST 2003   /   ARC: A Self-Tuning, Low Overhead Replacement Cache','https://www.usenix.org/legacy/events/fast03/tech/full_papers/megiddo/megiddo.pdf','Nimrod Megiddo and Dharmendra S. Modha describe the trace corpus in Table III. ARC adapts between recency and frequency with additional history.')
source(10,'Wang, Desnoyers & Van Houdt, 2026 preprint   /   TTL approximations for CLOCK','https://arxiv.org/abs/2611.24549','A steady-state approximation for CLOCK-like policies under renewal traffic. This is a different objective from an attained finite adversarial maximum.')
note('The exact upper and lower bounds assume compulsory misses count, mandatory loads, unit pages, serial execution and fixed capacities. Neither the FIFO result nor the ratio against an offline comparator supplies an exact worst-case multiplier for two CLOCK rings.')
finish()
title(8,'Literature II','Prior systems work and reproducibility')
source(11,'Bansal & Modha, FAST 2004   /   CAR: Clock with Adaptive Replacement','https://www.usenix.org/conference/fast-04/car-clock-adaptive-replacement','Balances recency and frequency adaptively. Its rings have different state and transition rules from one fixed CLOCK ring.')
source(12,'Jiang, Chen & Zhang, USENIX 2005   /   CLOCK-Pro','https://www.usenix.org/legacy/events/usenix05/tech/general/full_papers/jiang/jiang.pdf','Separates hot and cold pages and uses history. It is evidence for testing scan resistance, outside the scope of our single-ring theorem.')
source(13,'Yang et al., SOSP 2023   /   FIFO Queues Are All You Need for Cache Eviction','https://pdl.cmu.edu/PDL-FTP/Storage/FIFOqueues-SOSP23_abs.shtml','S3-FIFO uses multiple queues and quick demotion. Its broad evaluation highlights why seven historical traces can identify a hypothesis but cannot justify a universal default.')
source(14,'Linux v6.18   /   drivers/md/dm-bufio.c','https://github.com/torvalds/linux/blob/v6.18/drivers/md/dm-bufio.c#L109','lru_insert explicitly clears the bit. lru_reference and lru_evict implement marking and scanning. The harness compiles these source functions with userspace adapters.')
source(15,'Linux v6.18   /   drivers/md/dm-verity-target.c','https://github.com/torvalds/linux/blob/v6.18/drivers/md/dm-verity-target.c','See verity_hash_for_block and verity_prefetch_io. This is the source baseline for our projection. Exact-range prefetch still walks the required non-root levels.')
source(16,'Eric Biggers, December 2026   /   Skip prefetch work for cached hash blocks','https://lore.kernel.org/dm-devel/20261207052524.8555-1-ebiggers@kernel.org/','The proposed cache check and the Pixel 9 and x86 results originate here. We evaluated its logic independently. A mailing-list submission does not establish release status.')
source(17,'PostgreSQL source   /   Buffer replacement and access strategies','https://github.com/postgres/postgres/blob/master/src/backend/storage/buffer/README','The engine has pins, rings and concurrent selection. The accompanying README links usage-count initialization, the counter limit and the victim-selection loop.')
source(18,'PostgreSQL documentation   /   Inspecting the buffer cache','https://www.postgresql.org/docs/current/pgbuffercache.html','Use pg_buffercache_usage_counts() to inspect counter saturation where available. Pair it with interval differences from pg_stat_io and device telemetry.')
source(19,'Greg Burd, September 2026   /   PostgreSQL HOT/COOL experiment','https://www.postgresql.org/message-id/dba6522b-7de9-403f-80f5-783cb90d4647%40app.fastmail.com','The follow-up reports withdrawing the standalone batching patch. The revised one-bit experiment found changes in index residency while throughput was similar.')
source(20,'moka-rs   /   ARC trace archive and format','https://github.com/moka-rs/cache-trace/blob/main/arc/README.md','The archive documents sector ranges and citation conditions. The bundle includes checksums, conversion scripts and aggregate results. Trace contents stay upstream.')
source(21,'libCacheSim   /   Sample trace caveat','https://github.com/cacheMon/libCacheSim#open-source-cache-traces','The maintainers caution against using the small examples for policy rankings. We exclude CloudPhysics from the benchmark statistics.')
note('Headings link to sources. The bundle includes further related work, raw comparison tables and executable checks. Public literature searches do not establish priority. The exact general ratio for two CLOCK capacities remains unresolved here.')
finish()
c.save()
