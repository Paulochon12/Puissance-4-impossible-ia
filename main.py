from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.clock import Clock
from copy import deepcopy
import time


class IA:
    def __init__(self, difficulty="impossible"):
        self.difficulty = difficulty
        self.time_limits = {"facile": 1, "moyen": 2, "difficile": 5, "impossible": 8}
        self.time_limit = self.time_limits.get(difficulty, 5)
        self.start_time = 0

    def jouer(self, grille):
        self.start_time = time.time()
        valid = [j for j in range(7) if grille[0][j] == "O"]
        # instant win/block
        for col in valid:
            t = deepcopy(grille)
            self._place_pion(t, "R", col)
            if self._check_win(t, "R"):
                return col
        for col in valid:
            t = deepcopy(grille)
            self._place_pion(t, "J", col)
            if self._check_win(t, "J"):
                return col

        best_col = valid[0]
        best_score = float('-inf')
        max_depth = 6 if self.difficulty == 'impossible' else 4

        for col in valid:
            if time.time() - self.start_time > self.time_limit:
                break
            t = deepcopy(grille)
            self._place_pion(t, "R", col)
            score = self._minimax(t, max_depth - 1, False, float('-inf'), float('inf'))
            if score > best_score:
                best_score = score
                best_col = col

        return best_col

    def _minimax(self, grille, depth, maximizing, alpha, beta):
        # timeout
        if time.time() - self.start_time > self.time_limit:
            return self._evaluate(grille)
        if depth == 0:
            return self._evaluate(grille)
        if self._check_win(grille, "R"):
            return 10000 + depth
        if self._check_win(grille, "J"):
            return -10000 - depth

        valid = [j for j in range(7) if grille[0][j] == "O"]
        if not valid:
            return 0

        if maximizing:
            value = float('-inf')
            for col in valid:
                t = deepcopy(grille)
                self._place_pion(t, "R", col)
                value = max(value, self._minimax(t, depth-1, False, alpha, beta))
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return value
        else:
            value = float('inf')
            for col in valid:
                t = deepcopy(grille)
                self._place_pion(t, "J", col)
                value = min(value, self._minimax(t, depth-1, True, alpha, beta))
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return value

    def _place_pion(self, grille, joueur, j):
        i = 5
        while grille[i][j] != "O":
            i -= 1
        grille[i][j] = joueur

    def _check_win(self, grille, joueur):
        # horizontal
        for i in range(6):
            for j in range(4):
                if all(grille[i][j+k] == joueur for k in range(4)):
                    return True
        # vertical
        for j in range(7):
            for i in range(3):
                if all(grille[i+k][j] == joueur for k in range(4)):
                    return True
        # diag TL-BR
        for i in range(3):
            for j in range(4):
                if all(grille[i+k][j+k] == joueur for k in range(4)):
                    return True
        # diag TR-BL
        for i in range(3):
            for j in range(3,7):
                if all(grille[i+k][j-k] == joueur for k in range(4)):
                    return True
        return False

    def _evaluate(self, grille):
        # simple heuristic: center preference + two/three in a row
        score = 0
        center_col = 3
        for i in range(6):
            if grille[i][center_col] == 'R':
                score += 3
            elif grille[i][center_col] == 'J':
                score -= 3
        # count 2/3 in lines
        for i in range(6):
            for j in range(7):
                if grille[i][j] != 'O':
                    # horizontal
                    if j <= 3:
                        line = [grille[i][j+k] for k in range(4)]
                        score += self._score_line(line)
                    # vertical
                    if i <= 2:
                        line = [grille[i+k][j] for k in range(4)]
                        score += self._score_line(line)
                    # diag
                    if i <= 2 and j <= 3:
                        line = [grille[i+k][j+k] for k in range(4)]
                        score += self._score_line(line)
                    if i <= 2 and j >= 3:
                        line = [grille[i+k][j-k] for k in range(4)]
                        score += self._score_line(line)
        return score

    def _score_line(self, line):
        r = line.count('R')
        j = line.count('J')
        empty = line.count('O')
        s = 0
        if r == 3 and empty == 1:
            s += 100
        elif r == 2 and empty == 2:
            s += 10
        if j == 3 and empty == 1:
            s -= 90
        elif j == 2 and empty == 2:
            s -= 8
        return s


class Puissance4App(App):
    def build(self):
        self.title = 'Puissance 4'
        self.root = BoxLayout(orientation='vertical', padding=6, spacing=6)
        top = BoxLayout(size_hint=(1, 0.12), spacing=6)
        self.mode_spinner = Spinner(text='1 Joueur', values=('1 Joueur', '2 Joueurs'), size_hint=(0.3, 1))
        self.diff_spinner = Spinner(text='impossible', values=('facile','moyen','difficile','impossible'), size_hint=(0.3,1))
        self.info_label = Label(text='Joueur 1 (jaune) commence', size_hint=(0.4,1))
        top.add_widget(self.mode_spinner)
        top.add_widget(self.diff_spinner)
        top.add_widget(self.info_label)
        self.root.add_widget(top)

        # board
        self.grid_layout = GridLayout(cols=7, rows=6, spacing=2, padding=2)
        self.buttons = [[None for _ in range(7)] for _ in range(6)]
        for i in range(6):
            for j in range(7):
                b = Button(background_normal='', background_color=(1,1,1,1))
                b.bind(on_release=self.on_cell_press)
                b.row = i
                b.col = j
                self.buttons[i][j] = b
                self.grid_layout.add_widget(b)
        self.root.add_widget(self.grid_layout)

        # init game state
        self.reset_game()
        return self.root

    def reset_game(self):
        self.grille = [['O'] * 7 for _ in range(6)]
        for i in range(6):
            for j in range(7):
                self.buttons[i][j].background_color = (1,1,1,1)
                self.buttons[i][j].disabled = False
        self.current_player = 'J'
        self.info_label.text = 'Joueur 1 (jaune) commence'
        self.ia = IA(difficulty=self.diff_spinner.text)

    def on_cell_press(self, btn):
        # ignore presses if it's IA's turn in 1-player mode
        if self.mode_spinner.text == '1 Joueur' and self.current_player == 'R':
            return
        col = btn.col
        if self.grille[0][col] != 'O':
            return
        self.place_pion(self.current_player, col)
        res = self.check_result()
        if res in ('J','R','E'):
            self.end_game(res)
            return
        # next
        if self.mode_spinner.text == '1 Joueur':
            if self.current_player == 'J':
                # IA plays after tiny delay
                self.current_player = 'R'
                self.info_label.text = 'Ordinateur réfléchit...'
                Clock.schedule_once(lambda dt: self.ia_turn(), 0.15)
            else:
                self.current_player = 'J'
                self.info_label.text = 'À vous de jouer'
        else:
            self.current_player = 'R' if self.current_player == 'J' else 'J'
            self.info_label.text = f"Joueur {'1' if self.current_player=='J' else '2'} à toi"

    def ia_turn(self):
        col = self.ia.jouer(self.grille)
        self.place_pion('R', col)
        res = self.check_result()
        if res in ('J','R','E'):
            self.end_game(res)
            return
        self.current_player = 'J'
        self.info_label.text = 'À vous de jouer'

    def place_pion(self, joueur, col):
        i = 5
        while self.grille[i][col] != 'O':
            i -= 1
        self.grille[i][col] = joueur
        if joueur == 'J':
            self.buttons[i][col].background_color = (1,0.95,0.15,1)
        else:
            self.buttons[i][col].background_color = (1,0,0,1)

    def check_result(self):
        # reuse checking from IA
        for i in range(6):
            for j in range(4):
                if self.grille[i][j] != 'O' and all(self.grille[i][j+k]==self.grille[i][j] for k in range(4)):
                    return self.grille[i][j]
        for j in range(7):
            for i in range(3):
                if self.grille[i][j] != 'O' and all(self.grille[i+k][j]==self.grille[i][j] for k in range(4)):
                    return self.grille[i][j]
        for i in range(3):
            for j in range(4):
                if self.grille[i][j] != 'O' and all(self.grille[i+k][j+k]==self.grille[i][j] for k in range(4)):
                    return self.grille[i][j]
        for i in range(3):
            for j in range(3,7):
                if self.grille[i][j] != 'O' and all(self.grille[i+k][j-k]==self.grille[i][j] for k in range(4)):
                    return self.grille[i][j]
        # draw?
        if all(self.grille[0][j] != 'O' for j in range(7)):
            return 'E'
        return 'C'

    def end_game(self, result):
        if result == 'E':
            self.info_label.text = "Égalité"
        elif result == 'J':
            self.info_label.text = "Joueur 1 (jaune) a gagné"
        else:
            self.info_label.text = "Rouge (IA / joueur 2) a gagné"
        # disable board
        for i in range(6):
            for j in range(7):
                self.buttons[i][j].disabled = True


if __name__ == '__main__':
    Puissance4App().run()
