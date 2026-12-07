#!/usr/bin/env python3
# Name  : solvesudoku.py
# Author: Rob Toscani
# Date  : 07-12-2026
# Description: Solver for 9 x 9 type Sudoku problems.
# Fill the text file 'matrix.txt' by the given digits for fields in corresponding
# positions, and by zeros if fields are empty.
# Efficiently processes each step fully deterministic with no backtracking needed.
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
# STRATEGIE KAN ZIJN EEN BACKTRACKING MODULE IN TE BOUWEN VOOR DIT SOORT GEVALLEN
# ZIE OOK:
# https://math.stackexchange.com/questions/1379864/is-it-possible-to-solve-sudoku-without-backtracking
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
def GetDigOpts(i, j):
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
            dig_options[i][j] = GetDigOpts(i, j)

# Solve the grid:
while (zerocount > 0):
    if zerocount == zerocount_prev:
        print("Sudoku can't be solved or has too few constraints for a single solution")
        sys.exit()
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