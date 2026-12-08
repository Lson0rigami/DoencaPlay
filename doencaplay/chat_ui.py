"""Non-modal chat window; all network I/O stays off the Tk thread."""
import queue
import threading
import tkinter as tk
from tkinter import ttk
from .chat import clean

class ChatPanel(ttk.Frame):
    def __init__(self,parent,client,name):
        super().__init__(parent)
        self.configure(style='Card.TFrame')
        self.client=client
        self.name=name
        self.jobs=queue.Queue(maxsize=12)
        self.results=queue.Queue(maxsize=24)
        self.stop=threading.Event()
        self.last=[]
        self.status=tk.StringVar(value='Conectando ao chat...')
        ttk.Label(self,textvariable=self.status,wraplength=230).pack(anchor='w',padx=4,pady=(0,8))
        panel=ttk.Frame(self)
        panel.pack(fill='both',expand=True,padx=4)
        scroll=ttk.Scrollbar(panel)
        scroll.pack(side='right',fill='y')
        self.history=tk.Text(panel,bg='#21182e',fg='#e9dff7',insertbackground='white',wrap='word',
                             relief='flat',width=24,height=9,padx=8,pady=8,state='disabled',yscrollcommand=scroll.set)
        self.history.pack(side='left',fill='both',expand=True)
        scroll.config(command=self.history.yview)
        self.history.tag_config('host',foreground='#d5b4ff')
        self.history.tag_config('guest',foreground='#b8a6da')
        bottom=ttk.Frame(self,padding=4)
        bottom.pack(fill='x')
        self.message=tk.StringVar()
        entry=ttk.Entry(bottom,textvariable=self.message)
        entry.pack(side='left',fill='x',expand=True)
        entry.bind('<Return>',lambda event:self.send())
        ttk.Button(bottom,text='Enviar',style='Accent.TButton',command=self.send).pack(side='right',padx=(8,0))
        threading.Thread(target=self.worker,daemon=True).start()
        self.poll_id=self.after(200,self.poll)
    def emit(self,event):
        try:
            self.results.put_nowait(event)
        except queue.Full:
            pass
    def worker(self):
        while not self.stop.is_set():
            try:
                text=self.jobs.get(timeout=1)
            except queue.Empty:
                text=None
            if self.stop.is_set():
                break
            if text is not None:
                try:
                    self.client.send(self.name,text)
                except Exception as exc:
                    self.emit(('error','Envio não confirmado: '+str(exc)))
                    continue
            try:
                self.emit(('rows',self.client.messages()))
            except Exception as exc:
                self.emit(('error','Chat indisponível: '+str(exc)))
                self.stop.wait(2)
    def send(self):
        try:
            text=clean(self.message.get(),400)
            self.jobs.put_nowait(text)
        except (ValueError,queue.Full):
            self.status.set('Digite até 400 caracteres ou aguarde o envio.')
            return
        self.message.set('')
    def poll(self):
        while True:
            try:
                kind,value=self.results.get_nowait()
            except queue.Empty:
                break
            if kind=='error':
                self.status.set(value)
            else:
                self.status.set('Conectado • histórico temporário')
                if value!=self.last:
                    self.last=value
                    self.history.configure(state='normal')
                    self.history.delete('1.0','end')
                    for row in value:
                        label='Host' if row['role']=='host' else 'Jogador '+row['name']
                        self.history.insert('end',row['time']+'  '+label+'\n',row['role'])
                        self.history.insert('end',row['message']+'\n\n')
                    self.history.configure(state='disabled')
                    self.history.see('end')
        if not self.stop.is_set():
            self.after(200,self.poll)
    def close(self):
        self.stop.set()
        self.after_cancel(self.poll_id)
        self.destroy()
