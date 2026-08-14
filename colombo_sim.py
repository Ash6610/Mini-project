import pandas as pd
import simpy
import matplotlib.pyplot as plt
import statistics

df = pd.read_csv("Colombo_Fashion_Store_dataset.csv")

df['Date'] = pd.to_datetime(df['Date'], format='%m/%d/%Y')
df['DateTime'] = pd.to_datetime(
    df['Date'].dt.strftime('%Y-%m-%d') + ' ' + df['ArrivalTime'],
    format='%Y-%m-%d %H:%M'
)
df = df.sort_values(['Date', 'DateTime']).reset_index(drop=True)

NUM_COUNTERS = 3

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
