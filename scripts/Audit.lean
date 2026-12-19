module

public meta import Lean.Elab.Command
public meta import Lean.DocString
import all ClockPaging
import all ClockPaging.Defs
import all ClockPaging.Fifo
import all ClockPaging.FifoSharp
import all ClockPaging.First
import all ClockPaging.Large
import all ClockPaging.Offline
import all ClockPaging.OfflineBound
import all ClockPaging.One
import all ClockPaging.Pair
import all ClockPaging.Run
import all ClockPaging.Scan
import all ClockPaging.Separation
import all ClockPaging.Small
import all Palomar.Solution

/-!
# Axiom audit and proof dependencies

Adapted from vltanh/formalize-math-paper, assets/Audit.lean
(768ec76957ee8cfbec4ca0b2c12983c9b8889a9c, Apache-2.0).
The audit imports proof bodies, including private definitions. The standalone
challenge contains intentional placeholders and lives in a separate environment.
-/

open Lean Elab Command

namespace Audit

meta def paperResults : List (String × Name) :=
  [("fifo_pagewise", ``ClockPaging.fifo_pagewise),
   ("fifo_weighted", ``ClockPaging.fifo_weighted),
   ("fifo_total", ``ClockPaging.fifo_total),
   ("fifo_strict", ``ClockPaging.fifo_strict),
   ("fifo_three_four_pages", ``ClockPaging.fifo_three_four_pages),
   ("fifo_three_four", ``ClockPaging.fifo_three_four),
   ("clock_one", ``ClockPaging.clock_one),
   ("clock_one_tight", ``ClockPaging.clock_one_tight),
   ("clock_separation", ``ClockPaging.clock_separation),
   ("clock_one_total", ``ClockPaging.clock_one_total),
   ("clock_first_lower", ``ClockPaging.clock_first_lower),
   ("clock_first_attain", ``ClockPaging.clock_first_attain),
   ("offline_cycle", ``ClockPaging.offline_cycle),
   ("offline_not_two", ``ClockPaging.offline_not_two),
   ("offline_upper", ``ClockPaging.offline_upper),
   ("offline_attain", ``ClockPaging.offline_attain),
   ("offline_ratio", ``ClockPaging.offline_ratio),
   ("pair_exact", ``ClockPaging.pair_exact)]

meta def solutionResults : List Name :=
  [``ClockPagingChallenge.fifo_pagewise,
   ``ClockPagingChallenge.fifo_weighted,
   ``ClockPagingChallenge.fifo_total,
   ``ClockPagingChallenge.fifo_strict,
   ``ClockPagingChallenge.fifo_three_four_pages,
   ``ClockPagingChallenge.fifo_three_four,
   ``ClockPagingChallenge.clock_one,
   ``ClockPagingChallenge.clock_one_tight,
   ``ClockPagingChallenge.clock_separation,
   ``ClockPagingChallenge.clock_one_total,
   ``ClockPagingChallenge.clock_first_lower,
   ``ClockPagingChallenge.clock_first_attain,
   ``ClockPagingChallenge.offline_cycle,
   ``ClockPagingChallenge.offline_not_two,
   ``ClockPagingChallenge.offline_upper,
   ``ClockPagingChallenge.offline_attain,
   ``ClockPagingChallenge.offline_ratio,
   ``ClockPagingChallenge.pair_exact]

meta def standardAxioms : List Name := [``propext, ``Classical.choice, ``Quot.sound]

meta def isLibraryModule (m : Name) : Bool :=
  (`ClockPaging).isPrefixOf m || m == `Palomar.Solution

/-- The constants declared in the library. -/
meta def libraryConstants (env : Environment) : NameSet := Id.run do
  let mut s : NameSet := {}
  for m in env.header.moduleNames, d in env.header.moduleData do
    if isLibraryModule m then
      for c in d.constNames do
        s := s.insert c
  return s

/-- The constants used by the type and the value of `c`. -/
meta def usedConstants (env : Environment) (c : Name) : Array Name :=
  match env.find? c with
  | some (.thmInfo t) => t.type.getUsedConstants ++ t.value.getUsedConstants
  | some (.defnInfo d) => d.type.getUsedConstants ++ d.value.getUsedConstants
  | some (.opaqueInfo o) => o.type.getUsedConstants ++ o.value.getUsedConstants
  | some (.inductInfo i) => i.type.getUsedConstants ++ i.ctors.toArray
  | some ci => ci.type.getUsedConstants
  | none => #[]

/-- Where `#audit` writes the routes, relative to the project root (`.lake/` is not committed). -/
meta def routeFile : System.FilePath := ".lake/route_deps.tsv"

/-- The numbered results that the proof of `root` uses: those reached from it through constants
of the library, without looking inside the proofs of numbered results themselves. -/
meta def resultUses (env : Environment) (library results : NameSet) (root : Name) :
    Array Name := Id.run do
  let mut visited : NameSet := {}
  let mut stack : List Name := (usedConstants env root).toList
  let mut found : Array Name := #[]
  while true do
    match stack with
    | [] => break
    | c :: rest =>
      stack := rest
      if visited.contains c || c == root then continue
      visited := visited.insert c
      if results.contains c then
        found := found.push c
        continue
      if !library.contains c then continue
      for d in usedConstants env c do
        if !visited.contains d then stack := d :: stack
  return found

/-- The code spans of the docstring of `c` that contain no space or comma: the candidates for its
TeX label. -/
meta def docLabels (env : Environment) (c : Name) : IO (Array String) := do
  let some doc ← findDocString? env c | return #[]
  let mut out : Array String := #[]
  let mut inside := false
  for part in doc.splitOn "`" do
    if inside && !part.isEmpty && !part.any (fun ch => ch.isWhitespace || ch == ',') then
      out := out.push part
    inside := !inside
  return out

elab "#audit" : command => do
  let env ← getEnv
  if env.header.moduleNames.contains `Palomar.Challenge then
    throwError "Solution depends on Challenge"
  let mut bad : Array Name := #[]
  let library := libraryConstants env

  for c in library do
    let axs ← liftCoreM <| collectAxioms c
    if axs.any (!standardAxioms.contains ·) then bad := bad.push c
  unless bad.isEmpty do
    throwError m!"Nonstandard axiom dependencies in {bad}"
  let results : NameSet := paperResults.foldl (fun s p => s.insert p.2) {}
  let mut routes : Array String := #[]
  for (label, n) in paperResults, sol in solutionResults do
    unless library.contains n && library.contains sol &&
        (usedConstants env sol).contains n do
      throwError m!"Expected {sol} to use {n}"
    let axs ← liftCoreM <| collectAxioms sol
    logInfo m!"{sol} depends on {axs}"
    let labels ← docLabels env n
    let uses := resultUses env library results n
    routes := routes.push (s!"{label}\t{n}\t{",".intercalate labels.toList}\t" ++
      ",".intercalate (uses.map toString).toList)
  IO.FS.createDirAll ".lake"
  IO.FS.writeFile routeFile ("\n".intercalate routes.toList ++ "\n")

end Audit

#audit
