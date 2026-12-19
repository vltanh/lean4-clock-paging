# A larger exact range by counting the other gains

For the clear-insertion model write $a=m-1$, $d=M-a$, $m\ge2$. The [first large-gap theorem](README.md) assumed $d\ge3a$. Here we weaken this to

$$
d\ge (1+\sqrt3)a,\qquad\text{equivalently}\qquad M\ge(2+\sqrt3)(m-1).
$$

**Theorem.** Throughout this range, on every finite word,

$$d(G_M-G_m)\le a\max(0,G_m-m),\qquad A(m,M)=M/d.$$

Use the integer test $M\ge2a$ and $(M-2a)^2\ge3a^2$. The formula and the comparison take polynomial time in the bit lengths. At $m=101$ this starts at $M=374$, compared with $400$ previously.

## 1. A gain at a boundary

We use the tick, productive eviction and group notation of [Sections 1–4](README.md). Only $(1)$, Lemma 1 and the elementary slot observation of Section 3 are needed from that proof. We work in the new strip $(1+\sqrt3)a\le d<3a$, so $a\ge4$. Write $S$ for cumulative small misses and $L$ for cumulative losses.

For a productive tick $t$ put $b=t-M$. If the request pending at $b$ is a gain, then

$$S(t)-S(b)\ge d-a. \tag{4}$$

Indeed the pending page was evicted at an earlier productive tick $v<b$ and held in the small ring from $v-M$ through its gain. In particular $b>M$. A page private at $t$ that was never small-resident from $b$ through $t$ had to be marked at $b$ to survive. Its slot is different from the slot at tick $b$, whose next visit evicts a productive victim. Its mark required a large hit after $b-M$ followed by a small eviction by $b$. Each such page uses two visits to a small slot, either insertion and eviction or clearing and eviction. The held page permits at most two visits to each other slot, so there are at most $a$ such pages. The remaining private pages require distinct small evictions after $b$.

## 2. A pair of groups

Take successive group starts $t,h$. The first group comprises the productive ticks in $[t,t+M)$ with distinct victims $X$, $k=|X|\le a$. Put

$$
D=a-k,\quad \ell=L(t)-L(b),\quad P=D+\ell,
\qquad \delta=d-S(h)+S(t).
$$

We prove $\delta\le (d/a)P$. Suppose $\delta>0$, so $h<t+2M$ by (1). Put $s=h-M$, $w=h-2M$. Let $e$ and $f$ indicate a gain pending at $b$ and $s$, respectively.

As in Section 4 of the first proof, at least $\delta$ pages were private at $h$ and stayed outside the small ring throughout $[t,h]$. Call their set $Y$. They were marked by hits after $w$ and before $t$. Charge members of $X\cup Y$ whose last small admission through $t$ was a loss after $b$. There are at most $\ell$ such pages. Write $U$ for the number of uncharged members of $Y$. If $U=0$ the claim follows. Otherwise each of these $U$ pages has a small hit after $w$ and two visits to its slot by $t$. Holding the productive victim of $t$ prevents this on any new slot, including the tail just installed at $b$ if $e=0$. In particular,

$$
\delta\le U+\ell\le a+\ell,\qquad S(t)-S(b)\le 2a-U. \tag{5}
$$

Each of the $U$ slots used at least one visit to pass a mark. Thus $e=1$ implies $U\le 3a-d$ by (4).

Let $r$ count uncharged $X$ with a joint admission after $b$ in their current small residency. Such a page with productive eviction $u$ was installed at $u-M$. A later eviction and reinstallation before $u$ would require two turns. Its installation must be after $w$, since otherwise it would be held clear from $w$ to $t$, preventing the two visits required by an uncharged member of $Y$. A joint request pending at $b$ must itself finish by $w$ because the hit after $w$ occurs before $t$. The remaining uncharged members of $X$ and the $U$ pages use distinct original slots, at most $a+e$. This proves

$$\delta\le P+r+e. \tag{6}$$

If $r=0$, (6) suffices whenever $P\ge1$ or $e=0$. With $P=0$ and $e=1$, all $a$ victims in $X$ occupy their original small slots from $b$ through $t$. Only one other slot can evict, at most twice. This contradicts (4).

## 3. A sharper count before the second group

Assume $r>0$. Each of these $r$ pages remains clear until its productive eviction strictly after $s$. The small hand cannot pass even one of those slots through $s$, so every small slot is visited at most once from $t$ to $s$.

**All $k$ slots of $X$ avoid eviction in this interval.** Each must survive to its gain. Even if the gain occurs by $s$, it marks the small slot before it could be evicted, and one visit does not suffice. Therefore

$$ S(s)-S(t)\le m-k=1+D. \tag{7}$$

The original proof used $m-r$ here. From $s$ to $h$ the victim of $h$ must survive untouched and each of the $r$ pages permits at most one eviction on two visits because of its gain. If $f=0$ the pending joint saves one more visit as in Section 4 of the original proof. Its new tail is distinct from the $r$ slots. If it installs the held victim itself, no slot gets two visits and the $r$ slots allow no evictions. Hence

$$S(h)-S(s)\le 2a-r-1+f. \tag{8}$$

If $f=1$, applying (4) at $h$ gives $r\le3a-d$. Combining (6)–(8) gives

$$2D+\ell\ge d-2a-e-f. \tag{9}$$

## 4. Close the inequalities

* If $e=1$, then $2D+\ell\ge d-2a-2\ge3a-d$ since $2d\ge5a+2$. The last inequality follows from $d\ge(1+\sqrt3)a$ and integrality for $a=4$, and directly for $a\ge5$. By (5), $\delta\le3a-d+\ell\le2P$.
* If $e=0$ and $f=1$, then $2P\ge d-2a-1$ and $r\le3a-d$. Since $7d\ge18a+3$ for $a\ge4$, we get $r\le3(d-2a-1)/4\le3P/2$. Thus (6) gives $\delta\le5P/2$.
* If $e=f=0$, then $2P\ge d-2a+\ell$. Since $d(d-2a)\ge2a^2$ and $d\ge2a$, this implies $(d/a)P\ge a+\ell\ge\delta$.

All cases give the required estimate. Group starts are separated by at least $M$ ticks, so the loss intervals are disjoint. With $n$ groups, $K$ gains and $L$ total losses, the first group starts after at least $m+d$ small misses. Summing gives

$$G_m-m\ge nd-(d/a)(na-K+L)=(d/a)(G_M-G_m).$$

With no gains the conclusion is immediate. The construction in [Section 5](README.md) works for every $d\ge m$, so it supplies the matching limiting ratio. This extension proves the ratio and the displayed finite inequality. The finer residue theorem of Section 6 there retains its original hypothesis.
