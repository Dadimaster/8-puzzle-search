from math import sqrt
from config import COSTO

class Puzzle:
    def __init__(self, initial_state,el=9):
        p=[] #creo stato goal
        for x in range(1,el):
            p.append(int(x))
        p.append(int(0))
        p=tuple(p)
        self.initial_state = tuple(initial_state)
        self.goal_state = p
        self.size =int(sqrt(el))
        self.el = el

    def find_zero(self, state):
        return state.index(0)

    def is_solvable(self, state=None):
        '''regola generale risolvibilità:
        	•	N dispari → risolvibile se il numero di inversioni è pari
        	•	N pari → dipende da:
        	•	parità delle inversioni
        	•	riga del blank contata dal basso'''
        if state is None:
            state = self.initial_state

        values = [x for x in state if x != 0] #crea lista contenente gli elementi di sate tranne lo zero
        inversions = 0

        for i in range(len(values)):
            for j in range(i + 1, len(values)):
                if values[i] > values[j]:
                    inversions += 1

        # Caso N dispari: conta solo la parità delle inversioni
        if self.size % 2 == 1:
            return inversions % 2 == 0

        # Caso N pari: conta anche la riga del blank dal basso
        zero_index = state.index(0)
        zero_row_from_top = zero_index // self.size
        zero_row_from_bottom = self.size - zero_row_from_top

        if zero_row_from_bottom % 2 == 1: #se in riga dispari
            return inversions % 2 == 0 #deve avere inversioni pari
        else:
            return inversions % 2 == 1 #se in riga pari deve avere inversioni dispari

    def goal_test(self, state):
        return state == self.goal_state

    def successors(self, state):
        successors = [] #genera gli stati successori

        zero_index = self.find_zero(state)
        row = zero_index // self.size
        col = zero_index % self.size

        moves = []

        if row > 0:
            moves.append(("UP", zero_index - self.size))
        if row < self.size - 1:
            moves.append(("DOWN", zero_index + self.size))
        if col > 0:
            moves.append(("LEFT", zero_index - 1))
        if col < self.size - 1:
            moves.append(("RIGHT", zero_index + 1))

        for action, new_zero_index in moves:
            new_state = list(state)
            new_state[zero_index], new_state[new_zero_index] = new_state[new_zero_index], new_state[zero_index] #viene attuata la mossa
            successors.append((action, tuple(new_state),COSTO)) #costo, si mette il successore nella lista

        return successors

    def h_manhattan(self, state):
        '''somma le disanze di ogni tessera dallo stato goal'''
        distanza = 0

        for value in range(1, self.el):
            current_row, current_col = self.get_position(state, value)
            goal_row, goal_col = self.get_position(self.goal_state, value)

            distanza += abs(current_row - goal_row) + abs(current_col - goal_col)

        return distanza

    def get_position(self, state, value):
        index = state.index(value)
        return index // self.size, index % self.size

    def linear_conflict(self, state):
        '''somma le inversioni presenti in ogni riga e in ogni colonna'''
        conflicts = 0

        # Controllo righe
        for row in range(self.size):
            goal_cols = []

            for col in range(self.size):
                value = state[row * self.size + col] #trasforma cordinate 2D in lineare

                if value == 0:
                    continue

                goal_row, goal_col = self.get_position(self.goal_state, value) #si trova la cordinanta di dove dovrebbe stare

                # considero solo le tessere che nel goal devono stare in questa riga
                if goal_row == row:
                    goal_cols.append(goal_col)

            # conto le inversioni nelle colonne goal
            for i in range(len(goal_cols)):
                for j in range(i + 1, len(goal_cols)):
                    if goal_cols[i] > goal_cols[j]:
                        conflicts += 1

        # Controllo colonne
        for col in range(self.size):
            goal_rows = []

            for row in range(self.size):
                value = state[row * self.size + col] #trasforma cordinate 2D in lineare

                if value == 0:
                    continue

                goal_row, goal_col = self.get_position(self.goal_state, value)

                # considero solo le tessere che nel goal devono stare in questa colonna
                if goal_col == col:
                    goal_rows.append(goal_row)

            # conto le inversioni nelle righe goal
            for i in range(len(goal_rows)):
                for j in range(i + 1, len(goal_rows)):
                    if goal_rows[i] > goal_rows[j]:
                        conflicts += 1

        return conflicts

