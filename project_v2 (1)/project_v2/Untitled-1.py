import random
r = random.randint(1, 100)
attempt = 0
correct = False
while attempt < 10:
    print("welcome")
    n = int(input("Type a number:"))
    attempt  +=1
    if n == r:
        print('got it')
        correct = True
        break
    elif n > r:
        print("too high")
    elif n<r:
        print("too low")
if not correct:
    print("game over")
    z = int(input('1 to go again, 2 to quit:'))
    if z == 1:
        attempt = 0
    elif z == 2:
        pass


