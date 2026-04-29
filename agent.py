import numpy as np
import random
import pickle

class QLearningAgent:
    def __init__(self):
        self.q_table = {}       # словарь: state -> [q0, q1, q2, q3]
        self.lr = 0.1           # learning rate
        self.gamma = 0.9        # discount factor
        self.epsilon = 1.0      # жадность (сначала исследуем)
        self.epsilon_min = 0.01
        self.epsilon_decay = 0.995
        self.n_actions = 4

    def get_q(self, state):
        if state not in self.q_table:
            self.q_table[state] = [0.0] * self.n_actions
        return self.q_table[state]

    def choose_action(self, state):
        if random.random() < self.epsilon:
            return random.randint(0, 3)  #случайно
        return np.argmax(self.get_q(state))  #лучшее

    def learn(self, state, action, reward, next_state, done):
        q = self.get_q(state)
        q_next = self.get_q(next_state)

        if done:
            target = reward
        else:
            target = reward + self.gamma * max(q_next)

        q[action] += self.lr * (target - q[action])

        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

    def save(self, path='q_table.pkl'):
        with open(path, 'wb') as f:
            pickle.dump(self.q_table, f)
        print(f"Q-таблица сохранена ({len(self.q_table)} состояний)")

    def load(self, path='q_table.pkl'):
        try:
            with open(path, 'rb') as f:
                self.q_table = pickle.load(f)
            print(f"Q-таблица загружена ({len(self.q_table)} состояний)")
            self.epsilon = 0.01  # уже обучен — не исследуем
        except FileNotFoundError:
            print("Сохранения нет — начинаем с нуля")