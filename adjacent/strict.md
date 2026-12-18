# Equality in the adjacent CLOCK hand bound

**Theorem.** For ordinary clear-insertion CLOCK with empty initial rings,

$$A(m,m+1)\le m-\tfrac12\qquad(m\ge2),$$

with equality exactly at $m=2$ and $m=5$. In particular $A(3,4)<5/2$. This last strict inequality suffices for the six-name comparison in the [capacity theorem](../extremal/moving.md). The proof requires no computed upper certificates.

At $m=2$ use the [two-frame formula](../anomaly/fifo-clock.pdf), and at $m=5$ use the repeating example in [Section 5](README.md#5-the-forced-order-fails) for the lower bound. We give a common upper and equality argument for **all** $m\ge3$.

## 1. The balance equation

Use [Sections 1 and 2 of the hand proof](README.md#1-account-for-the-large-hand) with $M=m+1$ and $d=2$. Here is the accounting in brief. The small update goes first. An admission is a small miss, a joint misses in both rings, a loss misses only in the small ring and a gain misses only in the large one. An inspection of a large slot is a tick. At the start of admission $i$ the number of completed ticks is $t_i$, the next interval has length $T_i=t_{i+1}-t_i$, and the arriving page is $x_i$. Two consecutive intervals have total length at most $2M$.

A large slot in position $r$ from the hand has age $M-r$. A large page outside the small ring is private. Sum $r+(m-1)c$ over private slots, with $c$ their bit, to obtain $P$. Initially fill both rings with distinct clear dummies. A new private page at a small eviction is called a birth. Write $b_i$ for the victim's age if marked, its age plus $m-1$ if clear, or $2m$ if absent from the large ring. A loss releases the old private contribution $R_i$ of the requested page. At a tick there are $n\ge2$ private pages because the pending name is missing from the large ring. A common pass clears a marked page still in the small ring. With $C$ such passes, the balance is

$$2m G_m-2 G_M=P_{\rm end}-P_{\rm start}+\sum b_i+\sum_{\rm losses} R_i+\sum_{\rm ticks}(n-2)+2C.$$

We pay one unit per admission. A shared mark ends at its next common pass or birth. Its endpoint can be charged even if it occurs later.

* Use one unit of $b_i$ if positive. Otherwise a loss uses one unit of $R_i$.
* For a zero-cost joint after a loss use another unit of the loss's $R$ if $R\ge2$. If $R=1$, charge the endpoint of the mark made by that loss. Its age is $M-1\ge3$.
* A remaining zero-cost joint $i$ follows a joint. Its marked victim was the last large installation. A hit since then marked it in the small ring, so the small hand must sweep the full ring, evict the head and leave every small bit clear. The last installation was a gain since the previous joint's arrival was at the small tail.
* If $T_i>M$, charge the common pass of $x_{i-1}$ in that interval. Indeed $T_{i-1}\le M$, so the previous arrival needed a common hit for the sweep and survives it.
* If $T_i\le M$ and $b_{i+1}\ge2$, use a second unit at that birth.
* In the remaining case $T_i\le M$ and $b_{i+1}\le1$. The next victim was marked after a visit during this interval. An unvisited slot would have age at least $T_i$, and in the only borderline case its old age was zero, the slot just made private. A mark remaining after a visit needs a new hit. Thus admission $i+1$ is another full sweep. The arrival $x_i$ had to be hit while shared and survives this sweep. Charge its mark's endpoint if it is a common pass or a birth of cost at least three. An unresolved mark is accounted for at the end of the word. For an endpoint at a birth of cost at most two, use Section 2 below.

A common pass has room for one charge from its own admission and one from a long interval. A birth has at most one charge for itself, a second when its cost is at least two, and a third from its own earlier arrival only when its cost is at least three. A loss has at most two ordinary charges, the second only when $R\ge2$.

## 2. The short interval with an early birth

Suppose the last rule needs the exception. At $t_{i+1}$ every small page is shared. Each has been touched since the reset at $i$, and in at most $M$ ticks a page installed or marked by such a touch cannot yet be evicted. The only private page is the marked victim of $i$. In fact $T_i\le M-1$, since the $M$th tick would be a pass over that private mark and a scan cannot end on a pass.

If $i+1$ is a loss, use one unit of its release. Here $R\ge m\ge3$. Otherwise the two victims of $i,i+1$ are both private and marked immediately before the large search at $i+1$. The endpoint of $x_i$ is a birth at $k\ge i+2$ with age at most two. Since it has not been passed, $T_{i+1}\le t_k-t_{i+1}\le2$. Neither private page can be replaced in these two ticks. The first was born with age zero at most $M-1$ ticks earlier, and the second with age at most one. A marked private page of birth age $a$ lasts $2M-a$ ticks until replacement. Thus there are exactly two private pages just before admission $i+2$.

* If $i+2$ is a loss, use a unit of its release. The older private page is either marked, or has just been passed and is in position at least $M-1$. The younger one is still marked. Thus $R\ge3$.
* Otherwise, if the victim at $i+2$ is absent, use a spare unit of $b_{i+2}=2m$. If shared, use one unit of $n-2$ on the first tick of this joint, which has three private pages.

Each designated first tick or absent victim has a unique possible source $i$. A loss cannot be charged in both ways since the first way requires one private page beforehand and the second requires two. No ordinary charge used a third release unit. This completes the accounting.

In a finite word, at most one last admission lacks a successor, and at most $m$ pending marks can each owe one direct unit. The first $m$ compulsory admissions have cost $2m$ apiece and only pay for themselves. Since $P_{\rm start}=M(M+1)/2$ and $P_{\rm end}\ge1$, their remaining reserve is $m(3m-5)/2>m+1$. Thus the bound is strict for each nonempty word, including the trivial case of fewer than $m$ admissions.

## 3. Ruling out equality on a cycle

By the [finite quotient argument](../finite/clock_finite.md), equality in the supremum would now require a repeatable cycle, possibly up to renaming. Equivalently, a finite path can be decomposed into simple cycles and a bounded remainder. If the supremum is approached only by words of unbounded small cost, the average cannot exceed the largest cycle ratio. Bounded small cost gives only finitely many possible ratios. A cycle with no small misses has no large misses by the same balance equation. On a cycle attaining the bound both hands advance indefinitely and all marks have endpoints. Repeat the accounting periodically. Every unit must be used.

First exclude losses. Any loss has $R\le3$. If $R\le2$ its mark has age at least $M-2$. A common pass cannot be fully charged because the mark came from a loss. For $R=1$ the age is already $M-1\ge3$. A birth before the next tick has no second charge from a preceding joint, so it leaves slack even with a direct charge. For $R=2$ the age is at least two. A birth without another tick again lacks a second charge, while after a tick its age is at least three and it has no direct charge.

For $R=3$ a Section 2 charge is necessary. At $i+1$ the released page is marked, so this requires $m=3$ and position 1. Its new mark has age three and leaves slack as above. At $i+2$ all three release units could be used only if $b_{i+2}=0$. That would force a full sweep following the full sweep at $i+1$. All small pages would then be shared after at most two ticks, contradicting the two private pages there.

Now every admission is a joint, and no victim can be absent since its cost $2m$ would leave slack. The exceptional first tick of Section 2 cannot occur either. With three private pages it must remove one immediately. Otherwise the next tick has at least three private pages and no exceptional charge inside that interval, or at least four if another joint has intervened. The two earlier private pages are still too young for replacement on that first tick, even counting the tick itself. The newest one could be replaced then only if it was clear at the head, of cost $2m-1>3$. Hence Section 2 is never needed and every tick has exactly two private pages.

Every common pass must now receive both a direct charge from a short interval and the long charge for that same arrival in the very next interval. In particular a short interval contains no common pass. Every clear birth costs at least $m-1$ and cannot receive a direct charge. It is therefore possible only at $m=3$, with cost two and age zero, following a zero-cost joint $i$ with $T_i\le M$. There are just two ways for that clear page to have entered the large ring.

If it was a gain, the gain marked the victim in the small ring, forcing a full sweep at $i+1$. Thus $x_i$ needs a common hit and survives the sweep. Its mark cannot end at a common pass with both charges, since $b_{i+1}=2$. Nor can it end at a birth of cost above two, as it has no direct charge. The first search at $i$ installs $x_i$ at tick 1 or 2 (the marked victim is at $M$ and there is at most one other private mark). The two private births cannot be removed before tick $\min(2M,T_i+M)\ge6$ from $t_i$. Thus $x_i$ would have age at least four before the next possible birth, a contradiction. If the last installation is the joint arrival itself, the small hand must skip both surviving pages to evict the clear tail. Both needed common hits after the reset. The search at $i$ must have replaced the earlier private page, with no common pass and no gain. Thus it took a single tick at the head. The next large search meets a marked common page first, yet its interval cannot carry a long charge because $b_{i+1}=2$. This also contradicts saturation.

## 4. Only the consecutive pair remains

All births are now marked. Suppose $i$ uses the short rule with $b_{i+1}\le1$. Since $b_i=0$, neither private page can be replaced before tick $2M-1$ from $t_i$. An earlier third joint would make three private pages. Hence $T_i+T_{i+1}\ge2M-1$. Since $T_i\le M-1$, the mark of $x_i$ must end at a common pass before a later birth. Both charges on that pass require $b_{i+1}=0$ and $T_{i+1}>M$.

All $m-1$ other small pages must receive gains between the two sweeps. Indeed a common hit on a survivor would force another common pass in the following long interval. The next victim itself is the last gain. So $T_i=m$, with no passes. The first $m$ slots supplied the joint and the gains. Neither private birth can now be replaced before tick $2M$, so $T_{i+1}=M+1$. This interval passes the first private mark and the mark on $x_i$, then installs $x_{i+1}$ at tick 3. The third slot holds a surviving gain and no further common pass is possible.

The victim at $i+2$ is marked after a long interval, so another full sweep is necessary. The arrival $x_{i+1}$ cannot yet have had a gain. It must have been hit while shared and it survives the sweep. Its mark cannot take a direct charge since $T_{i+1}>M$. A common pass would leave slack, and a later birth would have age at least $(M+1)-3+1=M-1\ge3$, also leaving slack. This excludes the short rule with a cheap successor.

There are consequently no common passes and all births have cost at most two. Two consecutive intervals have total length at least $2M-2$, by the lifetime of the two private births. A short interval cannot end in a full sweep. Otherwise its arrival would need a common hit, would survive, and could next become private at age at least $2M-2-3>2$, since any installation takes at most three ticks. Thus each short interval has length at most two, since a later marked victim must have been hit since the preceding admission. Long and short intervals strictly alternate by the two-interval bounds.

[Section 5 of the hand proof](README.md#5-the-forced-order-fails) now applies. For clarity, pair a short interval with the following long one. The two distinct victim slots were last visited no later than the start of the short interval. Their total birth cost is at least the short length plus one. The average cost is exactly one per admission. Hence every short length equals one and the two victim slots form the large suffix. The first joint makes a full sweep after a long interval, the second evicts the next small page, and the resulting order update places the two arrivals at positions 2 and 3 among the shared pages, counted after the private head. Their small positions are $m-1,m$. For $m=3,4$ position 3 is already a required victim but holds small position $m>2$. For $m\ge6$ the progression in that section gives the same contradiction after finitely many updates. Only $m=5$ permits the update to repeat. This proves the theorem.
