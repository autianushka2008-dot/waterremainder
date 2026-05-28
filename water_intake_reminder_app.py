import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import winsound
from plyer import notification
from datetime import datetime

conn = sqlite3.connect('water_reminder.db')
cursor = conn.cursor()
cursor.execute('CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY,password TEXT,goal INTEGER,interval INTEGER)')
conn.commit()

class SmartWaterApp:
    def __init__(self, root):
        self.root = root
        self.root.title('💧 Smart Water Intake Reminder')
        self.root.geometry('700x600')
        self.root.configure(bg='#dff6ff')
        self.username=None
        self.goal=2000
        self.interval=60
        self.intake=0
        self.setup_login()

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def setup_login(self):
        self.clear()
        tk.Label(self.root,text='💧 SMART WATER TRACKER',font=('Arial',24,'bold'),bg='#dff6ff').pack(pady=20)
        self.user=tk.Entry(self.root,font=('Arial',14))
        self.user.pack(pady=10)
        self.user.insert(0,'Username')
        self.pwd=tk.Entry(self.root,show='*',font=('Arial',14))
        self.pwd.pack(pady=10)
        tk.Button(self.root,text='Login',bg='#4facfe',fg='white',font=('Arial',14),command=self.login).pack(pady=10)
        tk.Button(self.root,text='Register',bg='#00c853',fg='white',font=('Arial',14),command=self.register).pack()

    def register(self):
        cursor.execute('INSERT OR REPLACE INTO users VALUES(?,?,?,?)',(self.user.get(),self.pwd.get(),2000,60))
        conn.commit()
        messagebox.showinfo('Success','Registered')

    def login(self):
        cursor.execute('SELECT * FROM users WHERE username=? AND password=?',(self.user.get(),self.pwd.get()))
        data=cursor.fetchone()
        if data:
            self.username=data[0]
            self.goal=data[2]
            self.interval=data[3]
            self.setup_preferences()
        else:
            messagebox.showerror('Error','Invalid login')

    def setup_preferences(self):
        self.clear()
        tk.Label(self.root,text='Set Daily Goal (Litres)',font=('Arial',16),bg='#dff6ff').pack(pady=10)
        self.goal_entry=tk.Entry(self.root,font=('Arial',14))
        self.goal_entry.pack()
        self.goal_entry.insert(0,'3')
        tk.Label(self.root,text='Reminder Interval (minutes)',font=('Arial',16),bg='#dff6ff').pack(pady=10)
        self.interval_entry=tk.Entry(self.root,font=('Arial',14))
        self.interval_entry.pack()
        self.interval_entry.insert(0,'60')
        tk.Button(self.root,text='Start Tracker',bg='#2196f3',fg='white',font=('Arial',14),command=self.dashboard).pack(pady=20)

    def dashboard(self):
        self.goal=int(float(self.goal_entry.get())*1000)
        self.interval=int(self.interval_entry.get())
        self.per_drink=max(250,self.goal//8)
        self.clear()
        tk.Label(self.root,text=f'Welcome {self.username}',font=('Arial',20,'bold'),bg='#dff6ff').pack()
        self.progress=ttk.Progressbar(self.root,length=500,maximum=self.goal)
        self.progress.pack(pady=20)
        self.status=tk.Label(self.root,text='0 ml consumed',font=('Arial',16),bg='#dff6ff')
        self.status.pack()
        self.tip=tk.Label(self.root,text='Stay hydrated for better health!',font=('Arial',12),bg='#dff6ff')
        self.tip.pack(pady=10)
        tk.Button(self.root,text='Done Drinking',bg='#00c853',fg='white',font=('Arial',14),command=self.done).pack(pady=10)
        self.schedule_notification()

    def done(self):
        self.intake+=self.per_drink
        self.progress['value']=self.intake
        self.status.config(text=f'{self.intake}/{self.goal} ml consumed')
        if self.intake>=self.goal:
            messagebox.showinfo('Completed','Daily Goal Achieved 🎉')

    def remind(self):
        winsound.Beep(1000,700)
        response=messagebox.askyesno('Water Reminder',f'Drink {self.per_drink} ml now. Done?')
        notification.notify(title='Drink Water 💧',message=f'Drink {self.per_drink} ml now',timeout=10)
        if response:
            self.done()

        if datetime.now().hour>=21 and self.intake<self.goal:
            messagebox.showwarning('Low Intake','Less water intake today. Drink more before sleep!')

    def schedule_notification(self):
        self.remind()
        self.root.after(self.interval*60000,self.schedule_notification)

root=tk.Tk()
app=SmartWaterApp(root)
root.mainloop()
