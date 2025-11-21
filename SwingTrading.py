import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

class SwingTrading():
    def __init__(self,symbol,start,end,interval):
        self.symbol=symbol
        self.start=start
        self.end=end
        self.interval=interval
    def Breakout(self):
        data=yf.download(self.symbol, start=self.start, end=self.end, interval=self.interval)
        data=data.T.droplevel(1).T
        data.reset_index(inplace=True)
        data.rename(columns={"Date": "Datetime"}, inplace=True)
        # print(data)
        # exit()
        tolerance = 0.01
        breakout_threshold = 0.01
        resistance_points = []
        support_points = []
        for i in range(len(data)-2):
            high = data['High'][i]
            low = data['Low'][i]
            if high>data["High"][i+1] and high>data["High"][i+2]:
                resistance_points.append((i, high))
            if low<data["Low"][i+1] and low<data["Low"][i+2]:
                support_points.append((i, low))
        resistance_lines = []
        support_lines = []
        for i, high in resistance_points:
            for j in range(i + 3, len(data)):
                if abs(data['High'][j] - high) / high <= tolerance:
                    resistance_lines.append((i, j, high))
                    break
        for i, low in support_points:
            for j in range(i + 3, len(data)):
                if abs(data['Low'][j] - low) / low <= tolerance:
                    support_lines.append((i, j, low)) 
                    break
        signals = []
        for k in range(len(data)):
            close = data['Close'][k]
            date = date = data['Datetime'][k] if 'Datetime' in data.columns else data['Date'][k]
            for i, j, level in resistance_lines:
                if j < k and close > level * (1 + breakout_threshold):
                    signals.append({"Date": date, "Signal": "1", "Close": close, "Resistance": level})
            for i, j, level in support_lines:
                if j < k and close < level * (1 - breakout_threshold):
                    signals.append({"Date": date, "Signal": "-1", "Close": close, "Support": level})
        
        filtered_signals = []
        last_signal_index = {"1": -100, "-1": -100}
        min_gap = 10 

        for signal in signals:
            current_idx = data[data["Datetime"] == signal["Date"]].index[0]
            signal_type = signal["Signal"]

            if current_idx - last_signal_index[signal_type] >= min_gap:
                filtered_signals.append(signal)
                last_signal_index[signal_type] = current_idx

        self.data = data
        return filtered_signals
    def Results(self,signals):
        trade_results = []
        entry_long,sl_long,tp_long=[],[],[]
        entry_short,sl_short,tp_short=[],[],[]
        date_try_long,date_sl_long,date_tp_long=[],[],[]
        date_entry_short,date_sl_short,date_tp_short=[],[],[]
        for a in signals:
            idx = self.data[self.data["Datetime"] == a["Date"]].index[0]
            if idx < 9:
                continue
            if a["Signal"]=="1":
                entry=a["Close"]
                sl = self.data.Low.rolling(10).min().iloc[idx]
                tp = entry + (entry - sl)*3
                entry_long.append(entry)
                sl_long.append(sl)
                tp_long.append(tp)
                date_try_long.append(a["Date"])
                date_sl_long.append(a["Date"])
                date_tp_long.append(a["Date"])
                for i in range(idx + 1, len(self.data)):
                    low = self.data["Low"].iloc[i]
                    high = self.data["High"].iloc[i]
                    exit_date = self.data["Datetime"].iloc[i] if 'Datetime' in self.data.columns else self.data["Date"].iloc[i]
                    if low <= sl:
                        profit=sl-entry
                        trade_results.append({"date": exit_date, "profit": profit})
                        break
                    elif high >= tp:
                        profit = tp - entry
                        trade_results.append({"date": exit_date, "profit": profit})
                        break
            elif a["Signal"]=="-1":
                entry=a["Close"]
                sl = self.data.High.rolling(10).max().iloc[idx]
                tp = entry - (sl-entry)*3
                entry_short.append(entry)
                sl_short.append(sl)
                tp_short.append(tp)
                date_entry_short.append(a["Date"])
                date_sl_short.append(a["Date"])
                date_tp_short.append(a["Date"])
                # print(self.data)
                for i in range(idx + 1, len(self.data)):
                    low = self.data["Low"].iloc[i]
                    high = self.data["High"].iloc[i]
                    exit_date = self.data["Datetime"].iloc[i] if 'Datetime' in self.data.columns else self.data["Date"].iloc[i]
                    if high >= sl:
                        profit=entry-sl
                        trade_results.append({"date": exit_date, "profit": profit})
                        break
                    elif low <= tp:
                        profit = entry-tp
                        trade_results.append({"date": exit_date, "profit": profit})
                        break
        df_result = pd.DataFrame(trade_results)
        # print(df_result.columns)s
        df_result = df_result.sort_values(by="date").reset_index(drop=True)
        df_result["cumulative_profit"] = df_result["profit"].cumsum()

        plt.scatter(date_try_long, entry_long, label="Entry_long", marker="^", color="grey")   
        plt.scatter(date_sl_long, sl_long, label="SL_long", marker="v", color="purple")
        plt.scatter(date_tp_long, tp_long, label="TP_long", marker="o", color="yellow")
        plt.title("Entry_Long, SL_Long, TP_Long")
        plt.xlabel("Index")
        plt.ylabel("Point")
        plt.legend()
        plt.grid(True)
        plt.show()

        plt.scatter(date_entry_short, entry_short, label="Entry_short", marker="^", color="blue")
        plt.scatter(date_sl_short, sl_short, label="SL_short", marker="v", color="red")
        plt.scatter(date_tp_short, tp_short, label="TP_short", marker="o", color="green")
        plt.title("Entry_Short, SL_Short, TP_Short")
        plt.xlabel("Index")
        plt.ylabel("Point")
        plt.legend()
        plt.grid(True)
        plt.show()


        plt.plot(df_result["date"], df_result["cumulative_profit"],label="Lợi Nhuận", marker='o',color="blue")
        plt.title("Biểu đồ lợi nhuận chiến lược phá vỡ")
        plt.xlabel("Ngày")
        plt.ylabel("Tổng lợi nhuận")
        plt.legend()
        plt.grid(True)
        plt.show()
    
            


from SwingTrading import SwingTrading
bt = SwingTrading("BTC-USD", "2024-01-01", "2024-05-30", "1h")  
a = bt.Breakout()
print("Tín hiệu:", a)
bt.Results(a)
# bt.plot_results()