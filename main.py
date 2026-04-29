from env import DungeonEnv
from agent import QLearningAgent
from renderer import Renderer
import pygame
import matplotlib.pyplot as plt

env = DungeonEnv()
agent = QLearningAgent()

agent.load()
rewards_log = []
total_rew_graph = []

# --- Обучение (без графики, быстро) ---
EPISODES = 1000

for episode in range(EPISODES):
    state = env.reset()
    total_reward = 0
    steps = 0

    while not env.done:
        rewards_log.append(total_reward)
        action = agent.choose_action(state)
        next_state, reward, done = env.step(action)
        agent.learn(state, action, reward, next_state, done)
        state = next_state
        total_reward += reward
        steps += 1

        if steps > 200:
            break

    total_rew_graph.append(total_reward)
    if episode % 500 == 0:
        print(f"Эпизод {episode} | Награда: {total_reward:.1f} | Epsilon: {agent.epsilon:.3f}")

agent.save()


# сглаживание
window = 100
smoothed = [sum(total_rew_graph[max(0,i-window):i+1]) / min(i+1, window)
            for i in range(0, len(total_rew_graph), 20)]
episodes_x = list(range(0, len(total_rew_graph), 20))

plt.figure(figsize=(12, 5))
plt.plot(episodes_x, smoothed, color='red', linewidth=2)
plt.title('Обучение агента')
plt.xlabel('Эпизод')
plt.ylabel('Средняя награда')
plt.grid(True)
plt.tight_layout()
plt.savefig('training_plot.png', dpi=150)
plt.show()
print("\nОбучение завершено. Запуск визуализации...\n")

# --- pygame ---
renderer = Renderer(env.grid_size)
renderer.recording = True
agent.epsilon = 0.0
episode = 0

running = True
while running:
    state = env.reset()
    renderer.init_positions(env)  # ← инициализируем пиксельные позиции
    total_reward = 0
    steps = 0
    skip = False
    death_cause = 'stuck'

    while not env.done and steps < 60:
        result = renderer.handle_events()
        if result == 'quit':
            running = False
            break
        if result == 'skip':
            skip = True
            break

        action = agent.choose_action(state)
        next_state, reward, done = env.step(action)

        if done:
            if env.cowboy_pos in env.traps:
                death_cause = 'trap'
            elif env.cowboy_pos == env.bandit_pos:
                death_cause = 'bandit'
            else:
                death_cause = 'win'

        state = next_state
        total_reward += reward
        steps += 1

        if not skip:
            renderer.animate_step(env, episode, total_reward)

    if running and not skip:
        renderer.show_death(death_cause)

    episode += 1

renderer.close()