#!/usr/bin/env python3
# Name  : solvesudoku.py
# Author: Rob Toscani
# Date  : 07-12-2026
# Description: Solver for 9 x 9 type Sudoku problems.
# Fill the text file 'matrix.txt' by the given digits for fields in corresponding
# positions, and by zeros if fields are empty.
# Efficiently processes each step fully deterministic with no BackTracking needed.
# Usage:
# solvesudoku.py [-ghsv] MATRIX_FILE
# -g	Include additional four 3 x 3 "grey square" zones in sudoku
# -h	Help (this output)
# -s	Indication of next solvable cell; takes <Enter> to proceed; overrides -v
# -v	Verbose output; overriden by option -s
#
# WE HEBBEN EEN BUG!!!
# DE VOLGENDE MATRIX ZONDER GRIJZE VIERKANTEN LOOPT VAST NA DE 13E STAP:
#
# 100920000
# 524010000
# 000000070
# 050008102
# 000000000
# 402700090
# 060000000
# 000030945
# 000071006
#
# ER LIJKT NOG EEN DERDE RATIONALE NODIG TE ZIJN, WELKE?
# STRATEGIE KAN ZIJN EEN BackTrackING MODULE IN TE BOUWEN VOOR DIT SOORT GEVALLEN
# ZIE OOK:
# https://math.stackexchange.com/questions/1379864/is-it-possible-to-solve-sudoku-without-BackTracking
# MET NAME DE POST VAN DENIS BERTHIER (BRAIDS? B-BRAIDS?) EN:
# https://github.com/denis-berthier/CSP-Rules-V2.1
# https://github.com/denis-berthier/Classification-of-TE2-Sudokus
# http://forum.enjoysudoku.com/the-making-of-a-gotchi-a-simple-way-to-find-extreme-sudokus-t30150.html
#
###############################################################################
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

grid        = []
cols        = ["A", "B", "C", "D", "E", "F", "G", "H", "I"]
rows        = [10-x for x in range(1,10)]
dig_options = [ [ set() for x in range(9) ] for x in range(9) ]
related     = [ [ [] for x in range(9) ] for x in range(9) ]
groupnames  = ["column", "row", "square", "gray square"]
step        = 0
zerocount   = 0
zerocount_prev = -1
rationale1  = "-- only digit left, all others are in related cells"
rationale2  = "-- can not be placed as digit elsewhere in same "

graysquare_modus = 0
step_modus       = 0
verbose_modus    = 0


# Get related cells of given cell, i.e. in common group (column/row/square(s)):
def GetRelated(i, j):
    # list of groups (column [0], row [1], square [2], gray square [3]):
    groups = [ [], [], [], [] ]
    for x in range(9):
        # Add indices of related cells, i.e. in common column and row:
        groups[0].append((x,j))
        groups[1].append((i,x))

    # Determine index boundaries of square that cell belongs to:
    for p in range(((i>2)+(i>5))*3, ((i>2)+(i>5))*3+3):
        for q in range(((j>2)+(j>5))*3, ((j>2)+(j>5))*3+3):
            # Add indices of related cell, i.e. in common square:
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
def GetDigOpts(i, j, grid):
    digits_present = []
    for group in related[i][j]:
        for cell in group:
            x = cell[0]
            y = cell[1]
            digits_present.append(grid[x][y])

    # Return digit options for given cell, w/ related cell digits subtracted:
    return set([x for x in range(1,10)]) - set(digits_present)


# Remove a digit as an option from all related cells:
def UpdateDigOpts(i, j, digit):
    for k in range(4):
        for (x,y) in related[i][j][k]:
            if grid[x][y] == 0 and digit in dig_options[x][y]:
                dig_options[x][y].remove(digit)


# Update the grid once a new digit has been filled in:
def UpdateGrid(i, j, digit, rationale):
    global step
    global zerocount
    # Assign digit to grid cell:
    grid[i][j] = digit
    # Remove digit from options of all related cells:
    UpdateDigOpts(i, j, digit)
    step += 1
    zerocount -= 1
    if verbose_modus:
        print("%-5d%-5s%-2d%s" % (step, cols[j] + str(rows[i]), grid[i][j], rationale))
    elif step_modus:
        print("%-5dLook at cell %-5s" % (step, cols[j] + str(rows[i])))
        try:
            input("(Hit <ENTER> for next step, Ctrl-C to quit)\n")
        except:
            sys.exit()


# Solve the digit for the given cell:
def SolveCell(i,j):
    # If cell has only one digit option, pick it (break after 1 iteration):
    if len(dig_options[i][j]) == 1:
        for digit in dig_options[i][j]:
            break
        UpdateGrid(i, j, digit, rationale1)
    # Or find a digit not in options of all other cells in a group common w/ cell:
    else:
        for digit in dig_options[i][j]:
            interrupt = 0
            for k in range(len(related[i][j])):
                count = 0
                for (x,y) in related[i][j][k]:
                    if grid[x][y] > 0 or not digit in dig_options[x][y]:
                        count += 1
                if count == 8:
                    UpdateGrid(i, j, digit, rationale2 + groupnames[k])
                    interrupt = 1
                    break
            if interrupt:
                break


# Test if none of the columns, rows, squares & graysquares contain duplicates:
def EndTest(grid):
    columns     = [ [] for x in range(9) ]
    rows        = [ [] for x in range(9) ]
    squares     = [ [] for x in range(9) ]
    graysquares = [ [] for x in range(4) ]
    for i in range(9):
        for j in range(9):
            columns[j].append(grid[i][j])
            rows[i].append(grid[i][j])
            squares[((i>2)+(i>5))*3+(j>2)+(j>5)].append(grid[i][j])
            if i not in (0,4,8) and j not in (0,4,8):
                graysquares[(i>4)*2+(j>4)].append(grid[i][j])
    for lis in columns + rows + squares + graysquares:
        if len(lis) != len(set(lis)):
            return False
    return True


# Solve current grid, given zero count, digit option & indices of cell in question:
def BackTrack(grid, dig_opt, i_opt, j_opt, zerocount):
    grid = [list(x) for x in grid]  # Deep copying!
    # Fill given digit option in cell with given indices:
    if dig_opt > 0:
        grid[i_opt][j_opt] = dig_opt
    zerocount_prev = zerocount
    while True:
        # Initialize least options set to all 9 digits:
        least_opts = set([x for x in range(1,10)])
        # Initialize number of zeros:
        zerocount = 0
        # Loop though all remaining zero cells:
        for i in range(9):
            for j in range(9):
                if grid[i][j] == 0:
                    # Increment zero count:
                    zerocount += 1
                    # Determine all non-zero digit options possible for cell:
                    dig_opts = GetDigOpts(i, j, grid)
                    if len(dig_opts) == 1:
                        # Only one digit option found so cell must adopt this value:
                        (grid[i][j],) = dig_opts
                        zerocount -= 1
                    elif len(dig_opts) == 0:
                         # No possible solution w/ current digits so stop recursion:
                        return
                    else:
                        # >1 digit options, store (only) smallest set & associated cell:
                        if len(dig_opts) < len(least_opts):
                            least_opts = dig_opts.copy()
                            i_least_opts = i
                            j_least_opts = j

#       Uncomment to see process steps:
#       for i in range(9):
#           print(grid[i])
#       time.sleep(0.1)
#       os.system('clear')

        if zerocount == 0:
            # No zeros present anymore, so if end test passes we have a (new) solution!
            if EndTest(grid):
                for i in range(9):
                    # Print solved grid solution:
                    print(grid[i])
                print()
                sys.exit()
        elif zerocount == zerocount_prev:
            # If there is no progression within the iteration ...
#           # Rebuild least_opts *after* nested loop (takes duplicates case to test):
#           least_opts = get_options(i_least_opts, j_least_opts, grid)
            for dig_opt in least_opts:
                # Fork to recursions with all options of cell w/ least number of options:
                BackTrack(grid, dig_opt, i_least_opts, j_least_opts, zerocount_prev)
            return
        else:
            zerocount_prev = zerocount


# Text printed if -h option (help) or a non-existent option has been given:
usage = """
Usage:
solvesudoku.py  [-ghsv]  MATRIX_FILE
\t-g	Include additional four 3 x 3 "grey square" zones in sudoku
\t-h	Help (this output)
\t-s	Steps to next solvable cell; takes <Enter> to proceed; overrides -v
\t-v	Verbose output with cell-solution per step; overridden by option -s
"""

# Select option(s):
try:
    options, non_option_args = getopt.getopt(sys.argv[1:], 'hgsv')
except:
    print(usage)
    sys.exit()

for opt, arg in options:
    if opt in ('-h'):
        print(usage)
        sys.exit()
    elif opt in ('-g'):
        graysquare_modus = 1
    elif opt in ('-s'):
        step_modus = 1
    elif opt in ('-v'):
        verbose_modus = 1

if not len(non_option_args):
    print("Matrix file ontbreekt als argument!", file=sys.stderr)
    sys.exit()
matrix_file = non_option_args[0]

if step_modus:
    verbose_modus = 0

# Retrieve the grid from the 'matrix.txt' file:
with open(matrix_file) as f:
    for line in f.readlines():
        if line == '\n':
            continue
        # Fill grid with digit pattern found in text matrix:
        grid.append([int(i) for i in str(line)[0:9]])

# Initialize 'related'-matrix of related cells, i.e. in groups common w/ cell:
for i in range(9):
    for j in range(9):
        if grid[i][j] == 0:
            related[i][j] = GetRelated(i, j)

# Initialize 'dig_options'-matrix of digit options per cell:
for i in range(9):
    for j in range(9):
        if grid[i][j] == 0:
            zerocount += 1
            dig_options[i][j] = GetDigOpts(i, j, grid)

# Solve the grid:
while (zerocount > 0):
    if zerocount == zerocount_prev:
        print("Following steps need backtracking")
        BackTrack(grid, 0, 0, 0, zerocount)
    zerocount_prev = zerocount
    for i in range(9):
        for j in range(9):
            if grid[i][j] == 0:
                SolveCell(i,j)

# Print solved grid solution:
print()
for i in range(9):
    print(grid[i])

# ==================== RJT SOFTWARE LABS - FOR MIRACLES IN SYSTEM DEVELOPMENT ====================