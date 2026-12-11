# Name: solvesudoku.py
solvesudoku.py - A solver for 9 x 9 type Sudoku problems.

# Description:
solvesudoku.py solves 9 x 9 type Sudoku problems by processing a text file with a 9-by-9 matrix of digits corresponding with the given and empty fields (cells) of the problem.
It finds the missing digits step-by-step by means of an efficient deterministic algorithm.
In case the remaining unsolved fields all have more than one digit option left,
a backtracking algorithm takes over until the solution is reached.

# How to use solvesudoku.py:
Create a plain text file (MATRIX_FILE) with the given digits for fields in corresponding positions,
and zeroes if fields are empty.
Do not use spaces.

For example:

	090000700
	000300580
	200000000
	084000000
	001000300
	000000006
	000500901
	000000040
	002000000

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