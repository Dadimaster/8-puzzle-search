def print_state(state, size=3):
    '''printa uno stato in forma matriciale'''
    for i in range(0, len(state), size):
        print(state[i:i+size])
    print()

def print_result(name, result):
    '''prints result che contiene più campi'''
    if result is not None:
        print(f"Soluzione {name} trovata")
        #print("Azioni:", result.get("actions"))
        print("Costo:", result.get("cost"))
        print("n_expand:", result.get("n_expand"))
        print("n_me:", result.get("n_memory"))
        print()
    else:
        print(f"Nessuna soluzione {name} trovata")
