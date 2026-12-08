"""Embedded group artwork; Tk native PNG, no external image library."""
import tkinter as tk
from tkinter import ttk
from .club_art import PNG_BASE64

def photo(master):
    return tk.PhotoImage(master=master,data=PNG_BASE64)

def splash(app):
    app.withdraw()
    window=tk.Toplevel(app)
    window.overrideredirect(True)
    window.configure(bg='#171321')
    width,height=460,540
    x=max(0,(app.winfo_screenwidth()-width)//2)
    y=max(0,(app.winfo_screenheight()-height)//2)
    window.geometry(f'{width}x{height}+{x}+{y}')
    window.art=photo(window).zoom(3,3)
    tk.Label(window,image=window.art,bg='#171321').pack(pady=(12,0))
    tk.Label(window,text='Doencaplay',bg='#171321',fg='#d5b4ff',font=('TkDefaultFont',24,'bold')).pack()
    tk.Label(window,text='Clube da Doença',bg='#171321',fg='#c8a8f0').pack()
    progress=ttk.Progressbar(window,mode='indeterminate',length=280)
    progress.pack(pady=8)
    progress.start(18)
    def finish():
        progress.stop()
        window.destroy()
        app.deiconify()
    window.after(1600,finish)
