#!/usr/bin/env python3
# Name  : solvesudoku.py
# Author: Rob Toscani
# Date  : 17-12-2026
# Description:
# This program solves Sudoku problems that use a matrix of 9 x 9 fields
# (or cells), grouped into 9 squares of 3 x 3 fields each.
# It does so by processing a text file with a 9-by-9 matrix of digits
# corresponding with the given and empty fields (cells) of the problem.
# By repeated cycling through the matrix from top-row down and from left
# to right per row, the program searches for missing digits step-by-step.
# Where possible, it applies an efficient deterministic algorithm,
# only to resort to backtracking if absolutely necessary.
#
# Create a plain text file (MATRIX_FILE) with the given digits for fields in
# corresponding positions, and zeros if fields are empty.
#
# Usage:
# solvesudoku.py [-ghisv] MATRIX_FILE
# -h	Help (this output)
# -g	Treats matrix of digits as constraint by four additional squares of
#       3 x 3 fields (aka 'gray squares'), each located one row and one column
#       offset from a corner square
# -i	Hints field and prompts user for digit input, proceeds once this equals
#       next step chosen by tool and prints step-result highlighted
# -s	Step mode, indicating next solvable field; takes <ENTER> to proceed
# -v	Verbose output with solved fields (latest highlighted) and rationale
#       per step/cyclus, and raised branch-level if one of a list of options
#       is being backtracked (fork)
#
##############################################################################
#
# Copyright (C) 2026 Rob Toscani <rob_toscani@yahoo.com>
#
# solvesudoku.py is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# solvesudoku.py is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################


import sys
import getopt

Grid           = []
cols           = ["A", "B", "C", "D", "E", "F", "G", "H", "I"]
rows           = [10-x for x in range(1,10)]
DigOptGrid     = [ [ set() for x in range(9) ] for x in range(9) ]
RelationGrid   = [ [ [] for x in range(9) ] for x in range(9) ]
groupnames     = ["column", "row", "square", "gray square"]
step           = 0
cycle          = 1
branchlevel    = 0
Rationale1     = "remaining digit, all\nother are in related cells"
Rationale2     = "fits in no other\ncell in common "
Rationale3     = "filled in as\nchosen digit option "
Forknote       = "Fork to branch-level %d at cell %-2s\nwith digit option %s of %s:\n"

graysquare_modus = 0
step_modus       = 0
input_modus      = 0
verbose_modus    = 0

separation = "|---|---|---|---|---|---|---|---|---|"

COLOR      = '\033[1;92m'   # Bolt light green is used to highlight new digit
PREVCOLOR  = '\033[m'


# Get related cells of given cell, i.e. in common group (column/row/square(s)):
def GetRelations(i, j):
    # list of groups (column [0], row [1], square [2], gray square [3]):
    groups = [ [], [], [], [] ]
    for x in range(9):
        # Add indices of related cells, i.e. in common column and row:
        groups[0].append((x,j))
        groups[1].append((i,x))

    # Determine index boundaries of square that cell belongs to:
    for p in range(((i>2)+(i>5))*3, ((i>2)+(i>5))*3+3):
        for q in range(((j>2)+(j>5))*3, ((j>2)+(j>5))*3+3):
            # Add indices of RelationGrid cell, i.e. in common square:
            groups[2].append((p,q))

    if graysquare_modus and i not in (0,4,8) and j not in (0,4,8):
        # Determine index boundaries of gray square that cell belongs to:
        for p in range((i>4)*4+1, (i>4)*4+4):
            for q in range((j>4)*4+1, (j>4)*4+4):
                # Add indices of related cell, i.e. in common gray square:
                groups[3].append((p,q))

    # Return related cells, i.e. cells in column/row/square(s) common w/ cell:
    return groups


# Get digit options of given cell, as constraint by digits in related cells:
def GetDigOpts(i, j, Grid):
    digits_present = []
    for group in RelationGrid[i][j]:
        for cell in group:
            x = cell[0]
            y = cell[1]
            digits_present.append(Grid[x][y])
    # Return digit options for given cell, w/ related cell digits subtracted:
    return set([x for x in range(1,10)]) - set(digits_present)


def nextstep():
    try:
        input("Hit <ENTER> for next, Ctrl-C to quit ")
        print()
    except:
        sys.exit()


# Remove Grid[i][j] as a digit option from all related cells:
def UpdateDigOpts(i, j, Grid, DigOptGrid):
    digit = Grid[i][j]
    for k in range(4):
        for (x,y) in RelationGrid[i][j][k]:
            if Grid[x][y] == 0 and digit in DigOptGrid[x][y]:
                DigOptGrid[x][y].remove(digit)
                if len(DigOptGrid[x][y]) == 0: # At least one cell w/ no options, so dead end!
                    DigOptGrid[0][0] = {0}     # Symbolizes that this options-grid is rejected
                    return


# Update the Grid once a new digit has been filled in:
def UpdateGrids(i, j, digit, Grid, DigOptGrid, Rationale):
    global step
    step += 1
    # Assign digit to Grid cell:
    Grid[i][j] = digit
    # Remove digit from options of all related cells:
    UpdateDigOpts(i, j, Grid, DigOptGrid)
    if verbose_modus:
        print("%d/%d%3s%3d %s (level %d):" \
              % (step, cycle, cols[j] + str(rows[i]), Grid[i][j], Rationale, branchlevel))
    elif step_modus:
        print("%d/%d Look at cell %s" % (step, cycle, COLOR + cols[j] + str(rows[i]) + PREVCOLOR))
    elif input_modus:
        while True:
            try:
                userinput = input("Enter %s digit (Ctrl-C to quit): " % \
                                  (COLOR + cols[j] + str(rows[i]) + PREVCOLOR))
                if userinput == str(digit):
                    break
            except:
                sys.exit()
    if verbose_modus or input_modus:
        PrintGrid(Grid, i, j)
    if step_modus:
        if ZeroCount(Grid) == 0:
            print("Solution Reached")
        nextstep()


# Solve the digit for the given cell:
def SolveCell(i, j, Grid, DigOptGrid):
    # If cell has only one digit option, pick it (break after 1 iteration):
    if len(DigOptGrid[i][j]) == 1:
        for digit in DigOptGrid[i][j]:
            break
        UpdateGrids(i, j, digit, Grid, DigOptGrid, Rationale1)
    # Or find a digit not in options of all other cells in a group common w/ cell:
    else:
        for digit in DigOptGrid[i][j]:
            for k in range(len(RelationGrid[i][j])):
                for (x,y) in RelationGrid[i][j][k]:
                    if (x,y) != (i,j) and Grid[x][y] == 0 and digit in DigOptGrid[x][y]:
                        break
                else:
                    if len(RelationGrid[i][j][k]) > 0:
                        UpdateGrids(i, j, digit, Grid, DigOptGrid, Rationale2 + groupnames[k])
                        return


# Test if none of the columns, rows, squares & graysquares contain duplicates:
def Test(Grid):
    columns     = [ [] for x in range(9) ]
    rows        = [ [] for x in range(9) ]
    squares     = [ [] for x in range(9) ]
    graysquares = [ [] for x in range(4) ]
    for (i, j) in [(i, j) for i in range(9) for j in range(9) if Grid[i][j] != 0]:
        columns[j].append(Grid[i][j])
        rows[i].append(Grid[i][j])
        squares[((i>2)+(i>5))*3+(j>2)+(j>5)].append(Grid[i][j])
        if graysquare_modus and i not in (0,4,8) and j not in (0,4,8):
            graysquares[(i>4)*2+(j>4)].append(Grid[i][j])
    for lis in columns + rows + squares + graysquares:
        if len(lis) != len(set(lis)):
            return False
    return True


def ZeroCount(Grid):
    count = 0
    for (i, j) in [(i, j) for i in range(9) for j in range(9) if Grid[i][j] == 0]:
        count += 1
    return count


def PutBackNote():
    if verbose_modus:
        global branchlevel
        print("Step back to branch-level %d\n" % branchlevel)
    if branchlevel < 0 and ZeroCount(Grid) > 0:
        print("Matrix is over-constraint, no solution", file=sys.stderr)


def PutForkNote(i,j,digit, DigOptGrid):
    if verbose_modus:
        global branchlevel
        print(Forknote % (branchlevel, cols[j] + str(rows[i]), str(digit), str(DigOptGrid[i][j])))


def PrintGrid(Grid, i_new, j_new, note = ""):
    print(note)
    print(separation)
    for i in range(9):
        row = ((str(Grid[i]).replace("0", " ")).replace(",", " |").\
                             replace("[", "| ")).replace("]", " |")
        if i == i_new:
            newdig = str(Grid[i_new][j_new])
            row = row.replace(newdig, COLOR + newdig + PREVCOLOR)
        print(row)
        print(separation)
    print()


# Solve current Grid, given zero count, digit option & indices of cell in question:
def SolveGrid(i_opt, j_opt, dig_opt, Grid, DigOptGrid):
    Grid       = [list(x) for x in Grid]                                  # Deep copy
    DigOptGrid = [[set(group) for group in cell] for cell in DigOptGrid]  # Deep copy
    # Fill given digit option in cell with given indices:
    if dig_opt > 0:
        Grid[i_opt][j_opt] = dig_opt  # Ignore option '0' at root instance of SolveGrid()
    zerocount_prev = ZeroCount(Grid)
    global branchlevel
    while True:
        # Initialize least options set to all 9 digits:
        least_opts = set([x for x in range(0,10)])
        # Loop though all remaining zero cells:
        for (i, j) in [(i, j) for i in range(9) for j in range(9) if Grid[i][j] == 0]:
            # If there are no options, stop recursion:
            if len(DigOptGrid[i][j]) == 0:
                branchlevel -= 1
                PutBackNote()
                return
            # Otherwise find which digit fits the cell:
            SolveCell(i, j, Grid, DigOptGrid)
            # If any other cell has now lost all of its options, stop recursion:
            if DigOptGrid[0][0] == {0}:  # '0' as fake-option at (0,0) means rejected!
                branchlevel -= 1
                PutBackNote()
                return

        for (i, j) in [(i, j) for i in range(9) for j in range(9) if Grid[i][j] == 0]:
            # Keep track of smallest number of options & cell in question:
            if len(DigOptGrid[i][j]) < len(least_opts):
                least_opts = set(DigOptGrid[i][j])   # Copy of set
                i_least_opts = i
                j_least_opts = j

        global cycle
        cycle += 1
        zerocount = ZeroCount(Grid)
        if zerocount == 0:
            # No zeros present anymore so we have the solution!
            if Test(Grid):
                PrintGrid(Grid, -1, -1, "Solution:")
                sys.exit()
        elif zerocount < zerocount_prev:
            # Less zeros then in previous cycle (e.g. if least_opt = 1 !), so start new cycle:
            zerocount_prev = zerocount
            continue
        else:
            # If there is no progression within the iteration:
            for dig_opt in sorted(least_opts):
                Grid1       = [list(x) for x in Grid]
                DigOptGrid1 = [[set(group) for group in cell] for cell in DigOptGrid]
                # Fork to recursions with each digit option of cell w/ least option count:
                branchlevel += 1
                PutForkNote(i_least_opts, j_least_opts, dig_opt, DigOptGrid1)
                UpdateGrids(i_least_opts, j_least_opts, dig_opt, Grid1, DigOptGrid1, Rationale3)
                SolveGrid(i_least_opts, j_least_opts, dig_opt, Grid1, DigOptGrid1)
            branchlevel -= 1
            PutBackNote()
            return


# Text printed if -h option (help) or a non-existent option has been given:
usage = """
Usage:
solvesudoku.py  [-ghisv]  MATRIX_FILE
\t-h    Help (this output)
\t-g    Treats matrix of digits as constraint by four additional
\t      squares of 3x3 fields (aka 'gray squares'), each located
\t      one row and one column offset from a corner square
\t-i    Hints field and prompts user for digit input, proceeds
\t      once this equals next step chosen by tool and prints
\t      step-result highlighted
\t-s    Step mode, indicating next solvable field; takes <ENTER>
\t      to proceed
\t-v    Verbose output with solved fields (latest highlighted)
\t      and rationale per step/cyclus, and raised branch-level
\t      if one of a list of options is being backtracked (fork)
"""

# Select option(s):
try:
    options, non_option_args = getopt.getopt(sys.argv[1:], 'hgisv')
except:
    print(usage)
    sys.exit()

for opt, arg in options:
    if opt in ('-h'):
        print(usage)
        sys.exit()
    elif opt in ('-g'):
        graysquare_modus = 1
    elif opt in ('-i'):
        input_modus = 1
    elif opt in ('-s'):
        step_modus = 1
    elif opt in ('-v'):
        verbose_modus = 1

if input_modus == 1:
    step_modus    = 0
    verbose_modus = 0

if not len(non_option_args):
    print(usage, file=sys.stderr)
    sys.exit()
matrix_file = non_option_args[0]

# Retrieve the Grid from the 'matrix.txt' file:
with open(matrix_file) as f:
    for line in f.readlines():
        line = "".join(line.split())
        if not line.isdigit() or len(line) != 9:
            continue
        # Fill Grid with digit pattern found in text matrix:
        Grid.append([int(i) for i in str(line)[0:9]])
    if len(Grid) != 9:
        print("Invalid input file", file=sys.stderr)
        sys.exit()

if not Test(Grid):
    print("Matrix does not comply", file=sys.stderr)
    sys.exit()

# Initialize 'RelationGrid'-matrix of related cells, i.e. in groups common w/ cell:
for (i, j) in [(i, j) for i in range(9) for j in range(9) if Grid[i][j] == 0]:
    RelationGrid[i][j] = GetRelations(i, j)

# Initialize 'DigOptGrid'-matrix of digit options per cell:
for (i, j) in [(i, j) for i in range(9) for j in range(9) if Grid[i][j] == 0]:
    DigOptGrid[i][j] = GetDigOpts(i, j, Grid)

# Print original Grid as the posed problem:
PrintGrid(Grid, -1, -1, "Problem:")

if step_modus:
    nextstep()

# Solve the Grid:
SolveGrid(0, 0, 0, Grid, DigOptGrid)
sys.exit()


# ==================== RJT SOFTWARE LABS - FOR MIRACLES IN SYSTEM DEVELOPMENT ====================