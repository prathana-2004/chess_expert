import torch
import torch.nn as nn
import torch.optim as optim
import chess
import random
from collections import deque
import numpy as np

from rl.reward_functions import RewardFunction

class RLTrainer:
    def __init__(self, agents, arbiter, learning_rate=0.001):
        self.agents = agents
        self.arbiter = arbiter
        self.optimizers = {
            agent.name: optim.Adam(agent.network.parameters(), lr=learning_rate)
            for agent in agents
        }
        self.criterion = nn.MSELoss()
        self.memory = {agent.name: deque(maxlen=10000) for agent in agents}
        self.episode_rewards = []
        
    def self_play_episode(self, board=None):
        """Run a self-play episode for training."""
        if board is None:
            board = chess.Board()
        
        episode_data = []
        total_reward = 0
        move_count = 0
        
        while not board.is_game_over() and move_count < 200:
            board_before = board.copy()
            
            move = self.arbiter.coordinate_move(board)
            if move is None:
                break
            
            piece = board.piece_at(move.from_square)
            if piece is None:
                break
            agent_name = self._get_agent_for_piece(piece.piece_type)
            
            board.push(move)
            
            reward = RewardFunction.agent_specific_reward(
                agent_name, board_before, board, move
            )
            
            episode_data.append({
                'agent': agent_name,
                'board_before': board_before,
                'move': move,
                'reward': reward
            })
            
            total_reward += reward
            move_count += 1
        
        self.episode_rewards.append(total_reward)
        
        for data in episode_data:
            self.memory[data['agent']].append(data)
        
        return total_reward, board.result()
    
    def train_batch(self, batch_size=32):
        """Train agents on a batch of experiences."""
        losses = {}
        
        for agent in self.agents:
            if len(self.memory[agent.name]) < batch_size:
                continue
            
            batch = random.sample(self.memory[agent.name], batch_size)
            
            states = []
            targets = []
            
            for experience in batch:
                state = agent.board_to_tensor(experience['board_before'])
                reward = experience['reward']
                
                states.append(state)
                target = torch.zeros(64)
                target[experience['move'].to_square] = reward
                targets.append(target)
            
            states = torch.stack(states)
            targets = torch.stack(targets)
            
            self.optimizers[agent.name].zero_grad()
            
            outputs = agent.network(states)
            loss = self.criterion(outputs, targets)
            
            loss.backward()
            self.optimizers[agent.name].step()
            
            losses[agent.name] = loss.item()
        
        return losses
    
    def train(self, num_episodes=100, batch_size=32):
        """Main training loop."""
        print(f"\nStarting RL Training for {num_episodes} episodes...")
        print("=" * 60)
        
        for episode in range(num_episodes):
            total_reward, result = self.self_play_episode()
            
            if episode % 10 == 0 and episode > 0:
                losses = self.train_batch(batch_size)
                
                print(f"Episode {episode}/{num_episodes}")
                print(f"  Total Reward: {total_reward:.2f}")
                print(f"  Result: {result}")
                if losses:
                    print(f"  Losses: {losses}")
                print("-" * 60)
        
        print("\nTraining Complete!")
        self._print_statistics()
    
    def _get_agent_for_piece(self, piece_type):
        """Map piece type to agent name."""
        if piece_type == chess.PAWN:
            return "Pawn Agent"
        elif piece_type in [chess.KING, chess.QUEEN]:
            return "King & Queen Agent"
        else:
            return "Rook/Knight/Bishop Agent"
    
    def _print_statistics(self):
        """Print training statistics."""
        if self.episode_rewards:
            avg_reward = np.mean(self.episode_rewards)
            print(f"\nAverage Episode Reward: {avg_reward:.2f}")
        
        stats = self.arbiter.get_statistics()
        print("\nAgent Statistics:")
        for agent_name, data in stats.items():
            if data['proposals'] > 0:
                selection_rate = (data['selected'] / data['proposals']) * 100
                print(f"  {agent_name}:")
                print(f"    Proposals: {data['proposals']}")
                print(f"    Selected: {data['selected']} ({selection_rate:.1f}%)")
    
    def save_agents(self, directory="models"):
        """Save all agent models."""
        import os
        os.makedirs(directory, exist_ok=True)
        
        for agent in self.agents:
            filename = f"{directory}/{agent.name.lower().replace(' ', '_')}.pt"
            agent.save_model(filename)
            print(f"Saved {agent.name} to {filename}")
    
    def load_agents(self, directory="models"):
        """Load all agent models."""
        for agent in self.agents:
            filename = f"{directory}/{agent.name.lower().replace(' ', '_')}.pt"
            try:
                agent.load_model(filename)
                print(f"Loaded {agent.name} from {filename}")
            except:
                print(f"Could not load {agent.name} from {filename}")
