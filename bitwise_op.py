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
lst[1] &= ~4 # removes the 4 or the bottom wall
print(lst)