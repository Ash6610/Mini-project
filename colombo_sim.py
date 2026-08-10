"""
Colombo Fashion Store - Peak Hour Queue Simulation
Simple discrete-event simulation using SimPy, based on real arrival/service
records collected during the 5-6 PM peak hour over 4 days.
"""

import pandas as pd
import simpy
import matplotlib.pyplot as plt
import statistics

# ------------------------------
# 1. Load and prepare the data
# ------------------------------
df = pd.read_csv("Colombo_Fashion_Store_dataset.csv")

df['Date'] = pd.to_datetime(df['Date'], format='%m/%d/%Y')
df['DateTime'] = pd.to_datetime(
    df['Date'].dt.strftime('%Y-%m-%d') + ' ' + df['ArrivalTime'],
    format='%Y-%m-%d %H:%M'
)
df = df.sort_values(['Date', 'DateTime']).reset_index(drop=True)

NUM_COUNTERS = 3

# ------------------------------
# 2. Simulation model
# ------------------------------
class ShopSimulation:
    def __init__(self, env, counters):
        self.env = env
        self.counters = simpy.Resource(env, capacity=counters)
        self.waiting_times = []
        self.queue_lengths = []
        self.arrival_clock = []
        self.busy_time = 0.0
        self.served = 0

    def customer(self, arrival_min, service_min):
        yield self.env.timeout(arrival_min)
        arrive_at = self.env.now
        self.queue_lengths.append(len(self.counters.queue))
        self.arrival_clock.append(self.env.now)

        with self.counters.request() as req:
            yield req
            wait = self.env.now - arrive_at
            self.waiting_times.append(wait)
            yield self.env.timeout(service_min)
            self.busy_time += service_min
            self.served += 1

# ------------------------------
# 3. Run one simulation per day
# ------------------------------
all_waits, all_queues, all_times = [], [], []
summary = []

for date, day in df.groupby('Date'):
    day = day.sort_values('DateTime').reset_index(drop=True)
    start = day['DateTime'].min()
    day['arrival_min'] = (day['DateTime'] - start).dt.total_seconds() / 60

    env = simpy.Environment()
    sim = ShopSimulation(env, NUM_COUNTERS)

    for _, row in day.iterrows():
        env.process(sim.customer(row['arrival_min'], row['ServiceMin']))

    run_time = day['arrival_min'].max() + day['ServiceMin'].max() + 20
    env.run(until=run_time)

    utilization = (sim.busy_time / (run_time * NUM_COUNTERS)) * 100
    summary.append({
        'Date': date.strftime('%m/%d/%Y'),
        'Customers': sim.served,
        'Avg Wait (min)': round(statistics.mean(sim.waiting_times), 2),
        'Max Wait (min)': round(max(sim.waiting_times), 2),
        'Peak Queue': max(sim.queue_lengths),
        'Utilization (%)': round(utilization, 2)
    })

    all_waits.extend(sim.waiting_times)
    all_queues.extend(sim.queue_lengths)
    all_times.extend(sim.arrival_clock)

# ------------------------------
# 4. Print summary
# ------------------------------
summary_df = pd.DataFrame(summary)
print(summary_df.to_string(index=False))
print("\nOverall average wait:", round(statistics.mean(all_waits), 2), "min")
print("Overall max wait:", max(all_waits), "min")
print("Overall peak queue length:", max(all_queues))
print("Average utilization:", round(summary_df['Utilization (%)'].mean(), 2), "%")

# ------------------------------
# 5. Graphs
# ------------------------------
plt.figure(figsize=(9, 5))
plt.plot(all_times, all_queues, alpha=0.7, color='teal')
plt.xlabel("Minutes since start of peak hour")
plt.ylabel("Queue length (customers waiting)")
plt.title("Queue Length Over Time - All Days")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig1_queue_length.png", dpi=120)

plt.figure(figsize=(8, 5))
plt.hist(all_waits, bins=15, color='steelblue', edgecolor='black')
plt.xlabel("Waiting time (minutes)")
plt.ylabel("Number of customers")
plt.title("Waiting Time Distribution")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig2_wait_distribution.png", dpi=120)

plt.figure(figsize=(9, 5))
plt.scatter(all_times, all_waits, alpha=0.6, color='darkorange')
plt.xlabel("Arrival time (minutes since start of peak hour)")
plt.ylabel("Waiting time (minutes)")
plt.title("Waiting Time vs Arrival Time")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig3_wait_vs_arrival.png", dpi=120)

print("\nSaved: fig1_queue_length.png, fig2_wait_distribution.png, fig3_wait_vs_arrival.png")
