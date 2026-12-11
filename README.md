# Name: solvesudoku.py
solvesudoku.py - A solver for 9 x 9 type Sudoku problems.

# Description:
solvesudoku.py solves Sudoku problems that use a matrix of 9 x 9 fields (or cells),
grouped into 9 squares of 3 x 3 fields each.
It does so by processing a text file with a 9-by-9 matrix of digits corresponding
with the given and empty fields of the problem.
It finds the missing digits step-by-step by means of an efficient deterministic algorithm.
In case the remaining unsolved fields all have more than one digit option left,
a backtracking algorithm takes over until the solution is reached.

# How to use solvesudoku.py:
Create a plain text file (MATRIX_FILE) with the given digits for fields in corresponding positions,
and zeroes if fields are empty.
Do not use spaces.

For example:

	100920000
	524010000
	000000070
	050008102
	000000000
	402700090
	060000000
	000030945
	000071006

Place this file into the same directory as the program.

Usage:

	solvesudoku.py [-ghsv] MATRIX_FILE

Options:

	-g	Treat matrix of digits as constraint by four additional squares of 3 x 3
        fields (aka 'gray squares'), each located one row and one column offset from
        a corner square
	-h	Help (this output)
	-s	Indication of next cell that can be solved; takes <ENTER> to proceed
	-v	Verbose output with solved fields (latest highlighted) and rationale per step,
        and branch-level in case one of a number of options is being tried (fork)


# Author:
Written by Rob Toscani (rob_toscani@yahoo.com).
If you find any bugs or want to comment otherwise, please let me know.