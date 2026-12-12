# bitwise operations

# & (0100) which is a 4 and (0110) which is a 6
#   0100
# & 0110
# ----
# 0100 -> which is the 4

# 1111 all four bits active gives us 15 ( = 8 + 4 + 2 +1)

print(6 & 4)
x = 6
print(x.bit_count())

lst = [10, 4]
lst[1] |= 8 # turns on the eighth bit meaning the west wall
lst[0] &= 4# removes the 4 or the bottom wall
print(lst)

# how to flip the bits?
"""
What bitwise operations exist?
    & | ~
"""

# easy: to flip a bit you just combine the AND operator with neg.

val = 15
print(f"before flipping {val} and")
val &= ~8 # removes the left wall
print(f"after: {val}")

def wall_openings(lst: list[int]) -> list[int]:
    for el in lst:
        el |= ~el
    return lst


print(wall_openings([1, 1, 0, 0]))

if 15 & ~16 >= 0:
    print("yees")
else:
    print("nooo")

tpl = [0, 1]
tpl = [x * (-1) for x in tpl]
print(tpl)