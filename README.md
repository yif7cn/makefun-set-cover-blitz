# Set Cover Blitz

Exact minimum set cover solver in Python (main.py), entry for the make.fun bounty "Set Cover Blitz: Minimum Subsets in Least CPU".

Approach: bitmask branch-and-bound with dominated-set removal, greedy upper bound, packing + LP-dual lower bounds, memoization.
