import numpy as np
import pandas as pd

# Payoff matrix for PD: rows player1 action (0=coop,1=def), cols player2
payoffs = np.array([[3, 0], [5, 1]])

def apply_noise(action, p):
    if np.random.rand() < p:
        return 1 - action  # flip 0<->1
    return action

def play_game(strat1, strat2, rounds=200, noise=0.0):
    history1 = []  # actions intended by 1
    history2 = []  # actions observed by 1 (noisy from 2)
    history_obs2 = []  # actions observed by 2 (noisy from 1)
    
    # Initial actions: assume start with coop for memory strategies
    action1 = 0
    action2 = 0
    
    for _ in range(rounds):
        # Apply noise to intended actions
        noisy1 = apply_noise(action1, noise)
        noisy2 = apply_noise(action2, noise)
        
        # Payoffs
        score1 = payoffs[noisy1, noisy2]
        score2 = payoffs[noisy2, noisy1]
        
        # Append to histories
        history1.append(action1)
        history2.append(noisy2)  # what 1 sees from 2
        history_obs2.append(noisy1)  # what 2 sees from 1
        
        # Next actions based on strategies
        if strat1 == 'AllC':
            action1 = 0
        elif strat1 == 'AllD':
            action1 = 1
        elif strat1 == 'Random':
            action1 = np.random.randint(2)
        elif strat1 == 'TFT':
            action1 = history2[-1] if history2 else 0
        elif strat1 == 'ForgTFT':
            if len(history2) >= 2 and history2[-1] == 1 and history2[-2] == 1:
                action1 = 0  # forgive
            else:
                action1 = history2[-1] if history2 else 0
        
        if strat2 == 'AllC':
            action2 = 0
        elif strat2 == 'AllD':
            action2 = 1
        elif strat2 == 'Random':
            action2 = np.random.randint(2)
        elif strat2 == 'TFT':
            action2 = history_obs2[-1] if history_obs2 else 0
        elif strat2 == 'ForgTFT':
            if len(history_obs2) >= 2 and history_obs2[-1] == 1 and history_obs2[-2] == 1:
                action2 = 0  # forgive
            else:
                action2 = history_obs2[-1] if history_obs2 else 0
    
    total1 = sum([payoffs[history1[i], history2[i]] for i in range(rounds)])
    total2 = sum([payoffs[history2[i], history1[i]] for i in range(rounds)])
    return total1 / rounds, total2 / rounds

def run_experiments(n_runs=50, rounds=200):
    strategies = ['AllC', 'AllD', 'TFT', 'Random', 'ForgTFT']
    noise_levels = [0.0, 0.05, 0.10, 0.15, 0.20]
    
    results = []
    
    for noise in noise_levels:
        np.random.seed(42)  # for reproducibility per noise
        for strat in strategies:
            # Self-play
            self_payoffs = []
            for _ in range(n_runs):
                p1, p2 = play_game(strat, strat, rounds, noise)
                self_payoffs.append((p1 + p2) / 2)  # average mutual payoff
            self_avg = np.mean(self_payoffs)
            
            # Tournament: avg vs others (exclude self)
            tour_payoffs = []
            for opp in [s for s in strategies if s != strat]:
                opp_payoffs = []
                for _ in range(n_runs):
                    p_focal, _ = play_game(strat, opp, rounds, noise)
                    opp_payoffs.append(p_focal)
                tour_payoffs.append(np.mean(opp_payoffs))
            tour_avg = np.mean(tour_payoffs)
            
            results.append({
                'noise': noise * 100,
                'strategy': strat,
                'self_play': self_avg,
                'tournament_avg': tour_avg
            })
    
    df = pd.DataFrame(results)
    df.to_csv('results.csv', index=False)
    
    # For TFT and ForgTFT gaps
    gaps = []
    for noise in noise_levels:
        n = noise * 100
        tft_self = df[(df['noise'] == n) & (df['strategy'] == 'TFT')]['self_play'].iloc[0]
        forgtft_self = df[(df['noise'] == n) & (df['strategy'] == 'ForgTFT')]['self_play'].iloc[0]
        tft_tour = df[(df['noise'] == n) & (df['strategy'] == 'TFT')]['tournament_avg'].iloc[0]
        forgtft_tour = df[(df['noise'] == n) & (df['strategy'] == 'ForgTFT')]['tournament_avg'].iloc[0]
        
        gaps.append({
            'noise': n,
            'self_gap': forgtft_self - tft_self,
            'tour_gap': forgtft_tour - tft_tour
        })
    
    gap_df = pd.DataFrame(gaps)
    gap_df.to_csv('gaps.csv', index=False)
    print("Experiments complete. Check results.csv and gaps.csv.")

if __name__ == "__main__":
    run_experiments()
