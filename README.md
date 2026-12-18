# Name: solvesudoku.py
solvesudoku.py - A solver for 9 x 9 type Sudoku problems.

# Description:
solvesudoku.py solves Sudoku problems that use a matrix of 9 x 9 fields (or cells),
grouped into 9 squares of 3 x 3 fields each.
It does so by processing a text file with a 9-by-9 matrix of digits
corresponding with the given and empty fields (cells) of the problem.
By repeated cycling through the matrix from top-row down and from left to right per row,
the program searches for missing digits step-by-step.
Where possible, it applies an efficient deterministic algorithm,
only to resort to backtracking if absolutely necessary.


# How to use solvesudoku.py:
Create a plain text file (MATRIX_FILE) with the given digits for fields in corresponding positions,
and zeros if fields are empty.
Whitespace is allowed.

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

Usage:

	solvesudoku.py [-ghisv] MATRIX_FILE

Options:

	-h	Help (this output)
	-g	Treats matrix of digits as constraint by four additional squares of 3 x 3
	    fields (aka 'gray squares'), each located one row and one column offset from
	    a corner square
	-i	Hints field and prompts user for digit input, proceeds once this equals next
	    step chosen by tool and prints step-result highlighted
	-s	Step mode, indicating next solvable field; takes <ENTER> to proceed
	-v	Verbose output with solved fields (latest highlighted) and rationale per step,
        and branch-level in case one of a list of options is being tried (fork)


# Author:
Written by Rob Toscani (rob_toscani@yahoo.com).
If you find any bugs or want to comment otherwise, please let me know.