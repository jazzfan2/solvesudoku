.RP
...TR
...IM
...TM 76-1273-10 39199 39199-11
...MF
...MR
...EG
.fam N
.nr PS 10
.defcolor blue       rgb #17517e
\m[blue]
.nr HORPHANS 5
.nr PORPHANS 3
.nr chapt_nr 0 1
.nr GROWPS 2
.nr PSINCR 1.5p
.TL
\f3Considerations\fP
.AU "HV BF-124" 2774
R.J. Toscani
.AI
.IH
.AB
Dit document heeft als onderwerp \f3"Considerations"\fP en is het resultaat van een automatische conversie vanuit platte tekst 
naar het TROFF-formaat, door middel van het script \f3text2troff\fP, een project van Rob Toscani.
.AE
...CS 12 1 13 0 0 10
.1C
.
.
.
.SH 1
\f[3]CONSIDERATIONS ON SOLVESUDOKU.PY AS A `HINT ENGINE'\[P]
.LP
.IP "\m[blue]\[bu]" 3
For this tool to function as a full-fledged `hint engine' — one that only permits the next step once valid input has been received —
it must also be able to accommodate cases where a player correctly solves a cell other than the one dictated by the tool's own prescribed sequence.
.IP "\m[blue]\[bu]" 3
Furthermore, it would need to remain flexible enough to provide a subsequent hint that aligns correctly with the player's latest move.
.IP "\m[blue]\[bu]" 3
This implies that the player must communicate every step they take to the tool;
in order for the tool to keep track with the player's progress (much like the digital Sudoku interface provided by NRC).
.IP "\m[blue]\[bu]" 3
Additionally, players would likely not want a hint for every single step,
but rather prefer the option to request one only on an ad-hoc basis.
.IP "\m[blue]\[bu]" 3
In practice, this would transform the tool into a comprehensive platform for the player to input and track their Sudoku solution.
.IP "\m[blue]\[bu]" 3
A user-friendly interface would then require a graphical layer built on top of the shell terminal,
rather than relying on direct input via the terminal itself.
.IP "\m[blue]\[bu]" 3
With all this in place it would approach the functionality offered by NRC's Sudoku tool (complete with an optional `hint' button).
.IP "\m[blue]\[bu]" 3
Since the above falls well outside the current scope of `solvesudoku.py` — and would necessitate significant changes to
the existing codebase — we have decided not to include this functionality (yet!).
.IP "\m[blue]\[bu]" 3
Naturally, however, this could serve as an excellent, standalone project in its own right.
.IP "\m[blue]\[bu]" 3
For the moment,
hinting will be limited to the option of step-by-step iterating through the cell-coordinates visited by the tool's solving sequence.
