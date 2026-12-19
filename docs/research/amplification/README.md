# CLOCK at two capacities

Start with clock_amplification.pdf. The same text is provided as Markdown. This is a mathematical research draft about the one-bit algorithm with a clear insertion bit. It contains two general hand proofs and one finite computer-assisted result. The general sharp multiplier for every fixed size pair remains unresolved. No prior-publication or Linux speedup claim is made.

## Generate a witness

Run from the extracted directory with Python 3.10 or later and assertions enabled.

```sh
python3 amplify.py 2 100 101
python3 amplify.py 5 6 10000
python3 amplify.py 33 34 2000
python3 amplify.py 99 100 5000
python3 amplify.py 9 10 10 --emit > example.txt
```

For two small slots the last argument is the exact number of small misses. Otherwise it is the number of repetitions after setup. The generator accepts the special pair 5 and 6, and all pairs with m at least three times (M − m + 2). It stores the entire trace in memory. The general setup uses a simple, relatively long rearrangement by adjacent swaps. Only the limit as the repetition count grows is claimed. The emit option prints one page ID per line, including all setup requests. IDs only matter up to renaming.

## Verification

```sh
python3 invariants.py
python3 verify.py
```

The first script checks preservation of the three two-slot assertions on every state satisfying them up to nine large slots. It considers each small page, every private large page and a fresh name. Slots for empty placeholders are treated as clear private slots. Allowing a request for such a slot in the checker enlarges the transition set.

The second script also requires a C11 compiler named cc and a C++17 compiler named g++. It builds into a temporary directory with assertions on. The graph proof for five and six slots runs first. Its canonical request codes 0 through 4 denote the small positions in hand order, 5 through 10 denote the large positions when private, and 11 denotes any name in neither cache. The concrete prefix is in the paper and the generator. The graph computation checks an integer potential on every edge from every reachable state, including loops. It requires a few hundred MB of RAM. This is a reproducible finite check with ordinary machine code. There is no Lean formalization in this archive.

The remaining tests compare the array generator against an independent circular doubly linked list in C. checks.txt records the verified counts. clocks.py comes from the earlier study and supplies the ring and the order preparation. The new round construction and finite witnesses are in amplify.py.

## Rebuild the note

Run python3 typeset.py in this directory with Matplotlib and ReportLab installed. It reads note.in. The checked PDF used IBM Plex Sans and STIX. The script falls back to DejaVu Sans for headings if IBM Plex is missing, which can affect line width. No external data or network access is needed.
