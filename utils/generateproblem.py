import random


def genera_tupla_random(el=9):
    '''genera una lista random di el elementi'''
    numeri = list(range(el))
    random.shuffle(numeri)
    return tuple(numeri)
