"""Doencaplay desktop launcher and optional self-hosted text chat."""
import sys
import time
import secrets
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import webbrowser
import threading
import queue
from . import __version__, streaming, invite, network, doctor, components, hosting, pairing, nat, readiness, chat
from .chat_ui import ChatPanel
from . import branding, portmap, routes


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f'Doencaplay {__version__}')
        self.geometry(f'{min(1180,self.winfo_screenwidth()-40)}x{min(820,self.winfo_screenheight()-110)}')
        self.minsize(720, 460)
        self.configure(bg='#130f1e')
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('.',background='#130f1e',foreground='#e9e2f4',fieldbackground='#241b35',font=('TkDefaultFont',11),bordercolor='#413051',lightcolor='#413051',darkcolor='#413051',focuscolor='#a875e6')
        style.configure('Card.TFrame',background='#20172e')
        style.configure('Card.TLabel',background='#20172e',foreground='#e9e2f4')
        style.configure('Muted.TLabel',foreground='#b3a4c8')
        style.configure('TEntry',padding=8,insertcolor='#ffffff',bordercolor='#4d3965')
        style.configure('TProgressbar',background='#a875e6',troughcolor='#241b35',bordercolor='#241b35')
        style.configure('Status.TLabel',foreground='#d5b4ff',font=('TkDefaultFont',10,'bold'))
        style.configure('TButton',background='#2c2040',padding=(12,9),borderwidth=1,bordercolor='#513a6d',lightcolor='#513a6d',darkcolor='#513a6d')
        style.map('TButton',background=[('disabled','#211a2d'),('active','#493365')],foreground=[('disabled','#877a96')])
        style.configure('Title.TLabel',font=('TkDefaultFont',24,'bold'),foreground='#d5b4ff')
        style.configure('Accent.TButton',background='#7846b7',foreground='#ffffff',padding=(14,13),bordercolor='#7846b7',lightcolor='#7846b7',darkcolor='#7846b7')
        style.map('Accent.TButton',background=[('disabled','#332744'),('active','#9259ca')],foreground=[('disabled','#9c8bae')])
        style.configure('Nav.TButton',padding=(14,11))
        style.configure('TLabelframe',background='#130f1e',bordercolor='#413051',lightcolor='#413051',darkcolor='#413051',borderwidth=1)
        style.configure('TLabelframe.Label',foreground='#c8a8f0')
        style.configure('Side.TFrame',background='#1d132e')
        style.configure('Side.TLabel',background='#1d132e',foreground='#c9b8e5')
        style.configure('Section.TLabel',font=('TkDefaultFont',15,'bold'),foreground='#e9d6ff')
        style.configure('Nav.TButton',anchor='w',padding=(12,10))
        self.mapping=None
        self.room_v6=()
        self.host_dual_stack=False
        self.mapping_cleanup=None
        self.session_started=None
        self.session_elapsed=tk.StringVar(value='—')
        self.status = tk.StringVar(value='Pronto para hospedar ou conectar • preparação integrada')
        self.host_ip = tk.StringVar()
        self.direct = tk.BooleanVar(value=False)
        self.remote_mouse = tk.BooleanVar(value=False)
        self.remote_keyboard = tk.BooleanVar(value=False)
        self.video_mode = tk.StringVar(value=hosting.VIDEO_LABELS[hosting.recommended_video_mode()])
        self.app_name = tk.StringVar(value='Desktop')
        self.invite_code = tk.StringVar()
        self.processes = {}
        self.network_results = queue.Queue()
        self.network_busy = False
        self.stopping_host = None
        self.setup_continuation = None
        self.host_ready_pending = False
        self.mode = None
        self.chat_server = None
        self.chat_windows = []
        self.server_status = tk.StringVar(value='Servidor fechado')
        shell=ttk.Frame(self)
        shell.pack(fill='both',expand=True)
        sidebar=ttk.Frame(shell,style='Side.TFrame',padding=12,width=184)
        sidebar.pack(side='left',fill='y')
        sidebar.pack_propagate(False)
        self.sidebar=sidebar
        self.club_photo=branding.photo(self)
        ttk.Label(sidebar,image=self.club_photo,style='Side.TLabel').pack(pady=(8,6))
        ttk.Label(sidebar,text='Clube da Doença',style='Side.TLabel',font=('TkDefaultFont',12,'bold')).pack(pady=(0,4))
        ttk.Label(sidebar,text=__version__,style='Side.TLabel').pack(pady=(0,14))
        self.iconphoto(True,self.club_photo)
        self.side_buttons={}
        for label,action in (
            ('Início',self.go_home),
            ('Hospedar',lambda:self.go_mode('host')),
            ('Jogar com amigo',lambda:self.go_mode('client')),
            ('Chat',self.go_chat),
            ('Controles',self.go_controls),
            ('Configurações',self.go_settings),
            ('Sobre',lambda:messagebox.showinfo('Doencaplay','Clube da Doença • '+__version__+'\nHost e cliente Linux/Windows. Rede autônoma em laboratório.',parent=self))):
            button=ttk.Button(sidebar,text=label,style='Nav.TButton',command=action)
            button.pack(fill='x',pady=3)
            self.side_buttons[label]=button
        ttk.Label(sidebar,text='Uma partida.\nQuatro amigos.',style='Side.TLabel',justify='left').pack(side='bottom',anchor='w',pady=8)
        main=ttk.Frame(shell)
        main.pack(side='left',fill='both',expand=True)
        statusbar=ttk.Frame(main,padding=(14,10),style='Card.TFrame')
        statusbar.pack(side='bottom',fill='x',padx=12,pady=(0,10))
        stats=ttk.Frame(statusbar,style='Card.TFrame')
        stats.pack(fill='x')
        ttk.Label(stats,textvariable=self.server_status,style='Card.TLabel',font=('TkDefaultFont',10,'bold')).pack(side='left')
        ttk.Label(stats,textvariable=self.session_elapsed,style='Card.TLabel').pack(side='right')
        ttk.Label(statusbar,textvariable=self.status,style='Card.TLabel',wraplength=540).pack(anchor='w',pady=(5,0))
        self.busy_bar=ttk.Progressbar(statusbar,mode='indeterminate')
        body=ttk.Frame(main)
        body.pack(fill='both',expand=True)
        canvas=tk.Canvas(body,bg='#130f1e',highlightthickness=0)
        scrollbar=ttk.Scrollbar(body,orient='vertical',command=canvas.yview)
        scrollbar.pack(side='right',fill='y')
        canvas.pack(side='left',fill='both',expand=True)
        canvas.configure(yscrollcommand=scrollbar.set)
        frame=ttk.Frame(canvas,padding=16)
        item=canvas.create_window((0,0),window=frame,anchor='nw')
        frame.bind('<Configure>',lambda event:canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>',lambda event:canvas.itemconfigure(item,width=event.width))
        def wheel(event):
            if getattr(event,'num',0) in (4,5):
                delta=-1 if event.num==4 else 1
            else:
                delta=-int(event.delta/120)
            canvas.yview_scroll(delta,'units')
        canvas.bind('<MouseWheel>',wheel)
        canvas.bind('<Button-4>',wheel)
        canvas.bind('<Button-5>',wheel)
        self.scroll_canvas=canvas
        header=ttk.Frame(frame,padding=(2,4,2,10))
        header.pack(fill='x',pady=(0,4))
        ttk.Label(header,text='Doencaplay  ▷',style='Title.TLabel').pack(anchor='w')
        ttk.Label(header,text='Seu clube. Sua partida. Seus amigos.',style='Muted.TLabel').pack(anchor='w',pady=(4,0))
        modes=ttk.Frame(frame)
        modes.pack(fill='x',pady=(0,12))
        self.host_nav=ttk.Button(modes,text='Hospedar\nCrie uma partida no seu PC',style='Nav.TButton',command=lambda:self.go_mode('host'))
        self.host_nav.pack(side='left',fill='both',expand=True,padx=(0,4))
        self.client_nav=ttk.Button(modes,text='Jogar com amigo\nEntre usando um convite',style='Nav.TButton',command=lambda:self.go_mode('client'))
        self.client_nav.pack(side='left',fill='both',expand=True,padx=(4,0))
        self.dashboard=ttk.Frame(frame)
        self.dashboard.pack(fill='x')
        self.dashboard.columnconfigure(0,weight=3)
        self.dashboard.columnconfigure(1,weight=2)
        self.game_column=ttk.Frame(self.dashboard)
        self.game_column.grid(row=0,column=0,sticky='nsew',padx=(0,8))
        self.chat_column=ttk.Frame(self.dashboard,style='Card.TFrame',padding=12)
        self.chat_column.grid(row=0,column=1,sticky='nsew')
        ttk.Label(self.chat_column,text='Chat da sessão',style='Card.TLabel',font=('TkDefaultFont',13,'bold')).pack(anchor='w',pady=(0,8))
        self.chat_slot=ttk.Frame(self.chat_column,style='Card.TFrame')
        self.chat_slot.pack(fill='both',expand=True)
        self.chat_hint=ttk.Label(self.chat_slot,text='Nenhuma sala de chat aberta.\nAs mensagens aparecem aqui durante a partida.',style='Card.TLabel',wraplength=240,justify='left')
        self.chat_hint.pack(anchor='w',pady=12)
        self.home_chat_button=ttk.Button(self.chat_column,text='Abrir chat',command=self.home_chat_action)
        self.home_chat_button.pack(fill='x',pady=(8,0))
        self.home_chat_close=ttk.Button(self.chat_column,text='Encerrar chat',command=self.close_chat)
        self.home_chat_close.pack(fill='x',pady=(5,0))
        self.dashboard.bind('<Configure>',self.reflow_dashboard)
        self.simple_host=ttk.LabelFrame(self.game_column,text='Sua partida',padding=14)
        ttk.Label(self.simple_host,text='Onde seus amigos estão?').pack(anchor='w')
        self.connection_kind=tk.StringVar(value='internet')
        ttk.Radiobutton(self.simple_host,text='Em outra casa (internet)',variable=self.connection_kind,value='internet').pack(anchor='w')
        ttk.Radiobutton(self.simple_host,text='Mesma rede / VPN já conectada',variable=self.connection_kind,value='private').pack(anchor='w')
        self.create_button=ttk.Button(self.simple_host,text='Criar partida',style='Accent.TButton',command=self.create_room)
        self.create_button.pack(fill='x',pady=(12,6))
        self.room_info=tk.StringVar(value='Abra a partida para gerar seu convite.')
        ttk.Label(self.simple_host,textvariable=self.room_info,wraplength=520).pack(anchor='w',pady=6)
        self.simple_copy_button=ttk.Button(self.simple_host,text='Copiar convite',command=self.simple_copy,state='disabled')
        self.simple_copy_button.pack(fill='x',pady=3)
        actions=ttk.Frame(self.simple_host)
        actions.pack(fill='x',pady=(6,0))
        self.approve_button=ttk.Button(actions,text='Autorizar amigo',command=self.open_pairing)
        self.approve_button.pack(side='left',fill='x',expand=True)
        ttk.Button(actions,text='Encerrar partida',command=self.stop_host).pack(side='left',fill='x',expand=True,padx=(6,0))
        self.simple_client=ttk.LabelFrame(self.game_column,text='Entrar na partida',padding=14)
        ttk.Label(self.simple_client,text='Cole o convite recebido do seu amigo.').pack(anchor='w')
        ttk.Entry(self.simple_client,textvariable=self.invite_code).pack(fill='x',pady=8)
        self.already_paired=tk.BooleanVar(value=False)
        self.invite_code.trace_add('write',lambda *_:self.already_paired.set(False))
        ttk.Checkbutton(self.simple_client,text='Já autorizei este computador anteriormente',variable=self.already_paired).pack(anchor='w')
        self.simple_join_button=ttk.Button(self.simple_client,text='Entrar',style='Accent.TButton',command=self.simple_join)
        self.simple_join_button.pack(fill='x',pady=8)
        ttk.Label(self.simple_client,text='Na primeira vez, peça ao host para clicar em Autorizar amigo. Confirme o pareamento no motor, marque a opção acima e clique em Entrar. Não precisa trocar códigos numéricos.',wraplength=510).pack(anchor='w')
        self.control_card=ttk.LabelFrame(self.game_column,text='Controles',padding=10)
        self.control_card.pack(fill='x',pady=(9,0))
        self.home_mouse=ttk.Checkbutton(self.control_card,text='Mouse remoto',variable=self.remote_mouse)
        self.home_mouse.pack(anchor='w')
        self.home_keyboard=ttk.Checkbutton(self.control_card,text='Teclado remoto',variable=self.remote_keyboard)
        self.home_keyboard.pack(anchor='w')
        ttk.Label(self.control_card,text='Gamepads habilitados. Permissões antes de hospedar.',style='Muted.TLabel',wraplength=250).pack(anchor='w',pady=(6,0))
        self.advanced_button=ttk.Button(frame,text='Configurações avançadas',command=self.toggle_advanced)
        self.advanced_button.pack(fill='x',pady=10)
        self.advanced=ttk.Frame(frame)
        self.admin_session=None
        self.room_code=None
        self.room_descriptor=None
        self.room_pin=None
        self.room_pin_until=0
        self.pairing_process=None
        self.setup = setup = ttk.Frame(self.advanced)
        setup.pack(fill='x', pady=(0, 10))
        ttk.Button(setup, text='Preparar componentes (opcional)', command=self.prepare_engine).pack(side='left')
        ttk.Label(setup, text='Preparação automática na primeira partida').pack(side='left', padx=8)
        self.host_box = host_box = ttk.LabelFrame(self.advanced, text='Hospedagem • '+('Windows' if sys.platform=='win32' else 'Linux'), padding=12)
        host_box.pack(fill='x', pady=(0, 12))
        host_actions = ttk.Frame(host_box)
        host_actions.pack(fill='x')
        self.host_button = ttk.Button(host_actions, text='Abrir servidor',
                       command=self.open_server)
        self.host_button.pack(side='left')
        if not (sys.platform.startswith('linux') or sys.platform=='win32'):
            self.host_button.state(['disabled'])
        ttk.Button(host_actions, text='Configurar motor', command=self.configure_host).pack(side='left', padx=8)
        ttk.Button(host_actions, text='Parar host', command=self.stop_host).pack(side='left')
        ttk.Button(host_actions, text='Autorizar amigo', command=self.open_pairing).pack(side='left',padx=6)
        host_tools = ttk.Frame(host_box)
        host_tools.pack(fill='x',pady=(7,0))
        ttk.Button(host_tools,text='Criar acesso local',command=self.create_admin).pack(side='left')
        ttk.Button(host_tools,text='Convidados',command=self.open_guests).pack(side='left',padx=6)
        ttk.Button(host_tools,text='Verificar PC',command=lambda:self.network_task('host-check',readiness.host_checks)).pack(side='left')
        self.input_controls=ttk.Frame(host_box)
        self.input_controls.pack(fill='x',pady=(7,0))
        self.mouse_toggle=ttk.Checkbutton(self.input_controls,text='Mouse remoto',variable=self.remote_mouse)
        self.mouse_toggle.pack(side='left',padx=(0,12))
        self.keyboard_toggle=ttk.Checkbutton(self.input_controls,text='Teclado remoto',variable=self.remote_keyboard)
        self.keyboard_toggle.pack(side='left')
        ttk.Label(self.input_controls,text='Controles de jogo sempre habilitados').pack(side='left',padx=10)
        video_row=ttk.Frame(host_box)
        video_row.pack(fill='x',pady=(7,0))
        ttk.Label(video_row,text='Modo de vídeo').pack(side='left',padx=(0,8))
        self.video_selector=ttk.Combobox(video_row,textvariable=self.video_mode,values=list(hosting.available_video_modes().values()),state='readonly',width=39)
        self.video_selector.pack(side='left',fill='x',expand=True)
        self.client = client = ttk.LabelFrame(self.advanced, text='Conectar • Windows / Linux', padding=12)
        client.pack(fill='x')
        client.columnconfigure(1, weight=1)
        ttk.Label(client, text='IP do host').grid(row=0, column=0, sticky='w')
        ttk.Entry(client, textvariable=self.host_ip).grid(row=0, column=1, sticky='ew', padx=8)
        ttk.Label(client, text='Aplicativo').grid(row=1, column=0, sticky='w', pady=7)
        ttk.Entry(client, textvariable=self.app_name).grid(row=1, column=1, sticky='ew', padx=8)
        self.join_button = ttk.Button(client, text='Entrar', command=self.join)
        self.join_button.grid(row=2, column=0, sticky='ew')
        self.pair_button = ttk.Button(client, text='Parear pela primeira vez',
                   command=lambda: self.ensure_engine('moonlight', lambda: self.launch('Moonlight', streaming.open_client)))
        self.pair_button.grid(row=2,column=1,sticky='ew',padx=8)
        ttk.Checkbutton(client,text='Internet direta (IPv4 ou IPv6 público)',variable=self.direct).grid(row=3,column=0,columnspan=2,sticky='w',pady=(8,0))
        self.net = net = ttk.Frame(self.advanced)
        net.pack(fill='x', pady=(9,0))
        self.ip_button=ttk.Button(net, text='Meus IPs', command=lambda: self.network_task('addresses', network.local_addresses))
        self.ip_button.pack(side='left')
        ttk.Button(net, text='Verificar host', command=self.check_host).pack(side='left', padx=8)
        ttk.Button(net, text='Diagnóstico', command=lambda: self.network_task('doctor', doctor.report)).pack(side='left')
        self.nat_button=ttk.Button(net,text='Diagnóstico NAT',command=self.open_nat)
        self.nat_button.pack(side='left',padx=6)
        room = ttk.LabelFrame(self.advanced, text='Convite da partida • privado', padding=12)
        room.pack(fill='x', pady=(12, 0))
        room.columnconfigure(0, weight=1)
        ttk.Entry(room, textvariable=self.invite_code).grid(row=0, column=0, columnspan=2, sticky='ew')
        self.copy_button=ttk.Button(room,text='Gerar e copiar',command=self.copy_invite)
        self.copy_button.grid(row=1,column=0,sticky='ew',pady=(7,0))
        self.load_button=ttk.Button(room,text='Carregar convite',command=self.load_invite)
        self.load_button.grid(row=1,column=1,sticky='ew',pady=(7,0),padx=(6,0))
        self.quick_button=ttk.Button(room,text='Colar e conectar',command=self.paste_and_join)
        self.quick_button.grid(row=2,column=0,columnspan=2,sticky='ew',pady=(7,0))
        chatbar=ttk.LabelFrame(self.advanced,text='Chat da partida',padding=10)
        chatbar.pack(fill='x',pady=(10,0))
        self.chat_host_button=ttk.Button(chatbar,text='Abrir chat / copiar convite',style='Accent.TButton',command=self.open_host_chat)
        self.chat_host_button.pack(side='left',padx=(0,6))
        ttk.Button(chatbar,text='Entrar no chat',command=self.join_chat).pack(side='left')
        ttk.Button(chatbar,text='Encerrar chat',command=self.close_chat).pack(side='left',padx=6)
        ttk.Label(self.advanced, text='LAN ou conexão direta autorizada. Pareamento obrigatório.').pack(anchor='w')
        self.after(500, self.poll_processes)
        self.after(150, self.poll_network)
        self.protocol('WM_DELETE_WINDOW', self.close)
        menu = tk.Menu(self)
        help_menu = tk.Menu(menu, tearoff=0)
        help_menu.add_command(label='Instalar Sunshine', command=lambda: webbrowser.open('https://github.com/LizardByte/Sunshine/releases'))
        help_menu.add_command(label='Instalar Moonlight', command=lambda: webbrowser.open('https://github.com/moonlight-stream/moonlight-qt/releases'))
        help_menu.add_command(label='Instalar Tailscale', command=lambda: webbrowser.open('https://tailscale.com/download'))
        help_menu.add_command(label='Guia de teste', command=lambda: webbrowser.open('https://github.com/Lson0rigami/DoencaPlay/blob/main/docs/first-play.md'))
        menu.add_cascade(label='Ajuda', menu=help_menu)
        self.config(menu=menu)
        self.show_mode('host' if sys.platform.startswith('linux') else 'client')

    def open_host_chat(self):
        if not self.managed_host_active() or not streaming.local_host_running():
            messagebox.showinfo('Chat','Abra o servidor de jogo e aguarde a inicialização.')
            return
        try:
            address=hosting.public_ip(self.host_ip.get()) if self.direct.get() else streaming.private_ip(self.host_ip.get())
            if address.startswith('127.'):
                raise ValueError('Escolha o IP acessível ao amigo em Meus IPs.')
            if self.chat_server is None:
                if not messagebox.askyesno('Chat da partida','Abrir chat protegido na porta TCP 48020? O convite do chat é uma credencial: envie somente aos amigos. Na internet, a porta também precisa ser alcançável; nenhuma regra será criada automaticamente.'):
                    return
                self.chat_server=chat.ChatServer()
            code=self.chat_server.invitation(address)
            self.clipboard_clear()
            self.clipboard_append(code)
            self.status.set('Convite de chat copiado. Envie em privado, separado do convite de jogo.')
            if not any(w.winfo_exists() for w in self.chat_windows):
                client=chat.Client('127.0.0.1',self.chat_server.room.host_token,self.chat_server.fingerprint)
                self.chat_hint.pack_forget()
                panel=ChatPanel(self.chat_slot,client,'Host')
                panel.pack(fill='both',expand=True)
                self.chat_windows.append(panel)
        except (OSError,ValueError,RuntimeError) as exc:
            messagebox.showerror('Chat',str(exc))

    def join_chat(self):
        code=simpledialog.askstring('Chat','Cole o convite DPCHAT1 enviado pelo host:',parent=self)
        if not code:
            return
        try:
            host,token,fp=chat.decode(code)
            name=simpledialog.askstring('Chat','Seu apelido (até 24 caracteres):',parent=self)
            if not name:
                return
            name=chat.clean(name,24)
            if not messagebox.askyesno('Chat',f'Entrar no chat do amigo em {host}?'):
                return
            self.chat_windows=[w for w in self.chat_windows if w.winfo_exists()]
            if self.chat_windows:
                messagebox.showinfo('Chat','Feche o chat atual antes de entrar em outro.')
                return
            self.chat_hint.pack_forget()
            panel=ChatPanel(self.chat_slot,chat.Client(host,token,fp),name)
            panel.pack(fill='both',expand=True)
            self.chat_windows.append(panel)
        except (ValueError,OSError) as exc:
            messagebox.showerror('Chat',str(exc))

    def close_chat(self):
        for win in self.chat_windows:
            if win.winfo_exists():
                win.close()
        self.chat_windows=[]
        self.chat_hint.pack(anchor='w',pady=12)
        server,self.chat_server=self.chat_server,None
        if server:
            threading.Thread(target=server.close,daemon=True).start()
        self.status.set('Chat encerrado. O histórico e o convite da sessão expiram.')

    def configure_host(self):
        webbrowser.open(streaming.SUNSHINE_UI)

    def launch(self, name, action):
        existing = self.processes.get(name)
        if existing is not None and existing.poll() is None:
            self.status.set(f'{name} já está aberto.')
            return
        try:
            self.processes[name] = action()
            self.status.set(f'{name} iniciado. Confira o pareamento no motor.')
        except (OSError, ValueError, RuntimeError) as exc:
            self.status.set(f'Falha ao iniciar {name}')
            messagebox.showerror('Doencaplay', str(exc))

    def join(self):
        try:
            direct = self.direct.get()
            address = streaming.quick_address(self.host_ip.get().strip(), direct)
            app = invite.validate_app(self.app_name.get())
        except ValueError as exc:
            messagebox.showerror('Doencaplay', str(exc))
            return
        process = self.processes.get('Moonlight')
        if process is not None and process.poll() is None:
            self.status.set('Moonlight já aberto. Conecte por ele ou feche-o e tente Entrar novamente.')
            return
        if direct and not messagebox.askyesno('Conexão direta', f'Conectar ao IP público {address}? Confirme que é o endereço do seu amigo e que ele iniciou o servidor protegido.'):
            return
        self.ensure_engine('moonlight', lambda: self.launch('Moonlight', lambda: hosting.join(address,app) if direct else streaming.open_client(address,app)))

    def release_mapping(self):
        lease,self.mapping=self.mapping,None
        if lease:
            self.mapping_cleanup=threading.Thread(target=lease.release,daemon=False)
            self.mapping_cleanup.start()

    def stop_host(self):
        process = self.processes.get('Sunshine')
        if process is None or process.poll() is not None:
            self.status.set('Nenhum Sunshine iniciado por este launcher. Use o serviço ou aplicativo original.')
            return
        if self.stopping_host is process:
            return
        if not messagebox.askyesno('Doencaplay', 'Encerrar o Sunshine iniciado aqui? As transmissões serão interrompidas.'):
            return
        try:
            self.close_chat()
            self.release_mapping()
            process.terminate()
            self.stopping_host = process
            self.status.set('Solicitando encerramento do Sunshine...')
            self.after(5000, lambda: self.check_stop(process))
        except OSError as exc:
            self.status.set('Não foi possível encerrar: ' + str(exc))

    def check_stop(self, process):
        if self.stopping_host is process:
            self.stopping_host = None
            if process.poll() is None:
                self.status.set('Sunshine ainda ativo. Encerre pelo aplicativo ou serviço; não foi forçado.')

    def copy_invite(self):
        if self.network_busy or self.host_ready_pending:
            self.status.set('Aguarde o fim da preparação para gerar o convite.')
            return
        try:
            if self.direct.get():
                process = self.processes.get('Sunshine')
                if process is None or process.poll() is not None or not streaming.local_host_running():
                    raise ValueError('Abra o servidor Doencaplay antes de gerar convite direto.')
                address = routes.public_address(self.host_ip.get().strip())
                if ':' in address and not self.host_dual_stack:
                    raise ValueError('Encerre o servidor e use Criar partida em outra casa para habilitar IPv6.')
                if not messagebox.askyesno('Convite direto',f'Gerar convite para {address}? Use um endereço que já receba conexões de jogo. Mantenha a administração 47990 local.'):
                    return
                code = invite.encode_routes([address], self.app_name.get())
            else:
                code = invite.encode(self.host_ip.get(),self.app_name.get())
            if self.managed_host_active():
                self.issue_quick_invite(code)
                self.simple_copy_button.state(['!disabled'])
                self.room_info.set('Convite pronto. O amigo verificará o endereço informado.')
                self.simple_copy()
                return
            self.invite_code.set(code)
            self.clipboard_clear()
            self.clipboard_append(code)
            self.status.set('Convite copiado. Compartilhe somente com amigos.')
        except ValueError as exc:
            messagebox.showerror('Doencaplay', str(exc))

    def load_invite(self):
        try:
            candidates,app,_=invite.decode_join(self.invite_code.get())
            host,direct=candidates[0]
            self.direct.set(direct)
            self.host_ip.set(host)
            self.app_name.set(app)
            self.status.set('Convite carregado. Use Entrar na tela principal para escolher a melhor rota.')
        except ValueError as exc:
            messagebox.showerror('Doencaplay', str(exc))

    def paste_and_join(self):
        try:
            code=self.clipboard_get()
            candidates,app,_=invite.decode_join(code)
            host,direct=candidates[0]
        except (tk.TclError,ValueError):
            messagebox.showerror('Doencaplay','Copie um convite válido do seu amigo.')
            return
        self.invite_code.set(code)
        self.host_ip.set(host)
        self.app_name.set(app)
        self.direct.set(direct)
        if messagebox.askyesno('Conectar',f'Entrar na partida {app}?'):
            self.simple_join()

    def reflow_dashboard(self,event):
        wide=event.width>=760
        if wide:
            self.game_column.grid(row=0,column=0,sticky='nsew',padx=(0,8))
            self.chat_column.grid(row=0,column=1,sticky='nsew',pady=0)
        else:
            self.game_column.grid(row=0,column=0,columnspan=2,sticky='ew',padx=0)
            self.chat_column.grid(row=1,column=0,columnspan=2,sticky='ew',pady=(10,0))
            return
        self.game_column.grid_configure(columnspan=1)
        self.chat_column.grid_configure(columnspan=1)

    def go_home(self):
        if self.advanced.winfo_manager():
            self.toggle_advanced()
        self.scroll_canvas.yview_moveto(0)

    def go_mode(self,mode):
        self.show_mode(mode)
        self.go_home()

    def go_settings(self):
        if not self.advanced.winfo_manager():
            self.toggle_advanced()
        self.update_idletasks()
        self.scroll_canvas.yview_moveto(1)

    def go_controls(self):
        self.show_mode('host')
        self.go_home()

    def go_chat(self):
        self.go_home()
        if self.dashboard.winfo_width()<760:
            self.update_idletasks()
            self.scroll_canvas.yview_moveto(1)

    def home_chat_action(self):
        if self.mode=='host':
            self.open_host_chat()
        else:
            self.join_chat()

    def toggle_advanced(self):
        if self.advanced.winfo_manager():
            self.advanced.pack_forget()
            self.advanced_button.configure(text='Configurações avançadas / chat')
        else:
            self.advanced.pack(fill='x')
            self.advanced_button.configure(text='Ocultar configurações')

    def create_room(self):
        if self.network_busy or self.host_ready_pending:
            return
        kind=self.connection_kind.get()
        if kind=='internet' and not messagebox.askyesno('Criar partida','Permitir que o Doencaplay tente abrir temporariamente apenas as portas de jogo no seu roteador? A administração fica local. As regras serão removidas ao encerrar; se a rede bloquear, será informado.',parent=self):
            return
        if sys.platform=='win32' and not self.managed_host_active() and not messagebox.askyesno('Host Windows experimental','A captura, áudio e driver de controle virtual ainda precisam de teste no Windows físico. Continuar sem instalar drivers automaticamente?',parent=self):
            return
        self.room_code=None
        self.room_descriptor=None
        self.room_pin=None
        self.invite_code.set('')
        self.simple_copy_button.state(['disabled'])
        self.room_info.set('Preparando partida...')
        self.open_server(on_ready=lambda:self.discover_room(kind),dual_stack=kind=='internet')

    def discover_room(self,kind):
        if not self.managed_host_active():
            return
        if kind=='internet' and not self.host_dual_stack:
            self.room_info.set('Encerre o servidor atual e crie uma partida Internet para habilitar IPv4/IPv6.')
            return
        if kind=='internet' and self.mapping is not None and not self.mapping.error:
            self.set_direct_room(self.mapping.public,self.mapping,self.room_v6)
            return
        self.release_mapping()
        cleanup=self.mapping_cleanup
        def discover():
            if cleanup:
                cleanup.join()
            return kind,routes.prepare_direct() if kind=='internet' else network.local_addresses()
        self.network_task('room-address',discover)

    def room_address(self,result):
        kind,data=result
        if not self.managed_host_active():
            if kind=='internet' and data[1]:
                threading.Thread(target=data[1].release,daemon=False).start()
            return
        if kind=='internet':
            address,self.mapping,v6,warning=data
            self.set_direct_room(address,self.mapping,v6,warning)
            return
        if not data:
            self.room_info.set('Nenhum IPv4 privado encontrado. Confira sua rede.')
            return
        if len(data)==1:
            self.set_room_address(data[0][0],False)
            return
        win=tk.Toplevel(self)
        win.title('Qual rede vocês estão usando?')
        for address,label in data:
            def choose(ip=address):
                win.destroy()
                self.set_room_address(ip,False)
            ttk.Button(win,text=f'{label} • {address}',command=choose).pack(fill='x',padx=12,pady=4)

    def set_direct_room(self,address,lease,v6,warning=''):
        if not self.managed_host_active():
            return
        self.room_v6=tuple(v6)
        candidates=([address] if address else [])+list(v6)
        if not candidates:
            self.host_ip.set('')
            self.direct.set(False)
            self.room_info.set(f'{warning} Nenhum IPv6 global detectado para o convite. '
                               'Em casas diferentes, tente hospedar no outro PC ou peça um IPv4 público à operadora do host.')
            self.status.set('Servidor em execução. Sem rota automática pela internet para gerar o convite.')
            return
        self.host_ip.set(address or v6[0])
        self.direct.set(True)
        self.app_name.set('Desktop')
        self.issue_quick_invite(invite.encode_routes(candidates))
        method=getattr(lease,'method','IPv4 público' if address else '')
        detail=' / '.join(x for x in (method,'IPv6' if v6 else '') if x)
        self.room_info.set('Convite pronto • '+detail+'. '+('O amigo precisa de IPv6 com acesso ao host.' if warning else 'O amigo verificará a rota disponível.'))
        self.simple_copy_button.state(['!disabled'])
        self.simple_copy()

    def set_room_address(self,address,direct):
        if not self.managed_host_active():
            return
        self.host_ip.set(address)
        self.direct.set(direct)
        self.app_name.set('Desktop')
        self.issue_quick_invite(invite.encode_direct(address) if direct else invite.encode(address))
        method=getattr(self.mapping,'method','direto')
        self.room_info.set(f'Convite pronto • {method}. Acesso externo será verificado pelo amigo.' if direct else 'Convite pronto. Envie para o amigo conectado à mesma rede.')
        self.simple_copy_button.state(['!disabled'])
        self.simple_copy()

    def issue_quick_invite(self,descriptor):
        # A fresh engine PIN per invitation; never authorize arbitrary pending
        # requests. The host must explicitly select and confirm the friend.
        self.room_descriptor=descriptor
        self.room_pin=f'{secrets.randbelow(10000):04d}'
        self.room_pin_until=time.monotonic()+invite.QUICK_TTL
        self.room_code=invite.encode_quick(descriptor,self.room_pin)
        self.invite_code.set(self.room_code)

    def simple_copy(self):
        if not self.room_code or not self.managed_host_active():
            return
        if not self.room_pin or time.monotonic()>=self.room_pin_until:
            if not self.room_descriptor:
                return
            self.issue_quick_invite(self.room_descriptor)
        self.clipboard_clear()
        self.clipboard_append(self.room_code)
        self.status.set('Convite privado copiado. Envie a um amigo por vez.')

    def simple_join(self):
        if self.network_busy:
            return
        try:
            candidates,app,pin=invite.decode_join(self.invite_code.get())
        except ValueError as exc:
            messagebox.showerror('Entrar',str(exc),parent=self)
            return
        if self.managed_host_active():
            messagebox.showinfo('Entrar','Encerre sua hospedagem antes de entrar em outra partida.',parent=self)
            return
        existing=self.processes.get('Moonlight')
        if existing is not None and existing.poll() is None:
            self.status.set('Feche a janela de pareamento/transmissão antes de tentar novamente.')
            return
        paired=self.already_paired.get()
        if not paired and pin is None:
            messagebox.showinfo('Novo convite','Peça um convite DP4 ao host para entrar sem digitar PIN.',parent=self)
            return
        self.app_name.set(app)
        self.network_task('join-check',lambda:(routes.select(candidates,app,paired),pin))

    def join_checked(self,result):
        route,pin=result
        host,app,direct,paired,ports=route
        if not host or not all(ports.values()):
            self.status.set('Não foi possível alcançar o host. Verifique NAT/firewall antes de parear.')
            if any(ports.values()):
                reached = ', '.join(str(port) for port, ok in ports.items() if ok)
                missing = ', '.join(str(port) for port, ok in ports.items() if not ok)
                detail = f'Uma tentativa alcançou TCP {reached}. TCP {missing} não respondeu nessa tentativa.'
            else:
                detail = 'Nenhuma rota do convite respondeu em TCP 47989 ou 47984.'
            advice = ('Use um convite novo do host. Se ele estiver usando IPv6, os dois PCs precisam de IPv6 e o firewall do host e do roteador deve permitir o jogo.'
                      if direct else 'Confirme que os dois PCs estão na mesma rede privada e que o firewall do host permite o jogo.')
            messagebox.showerror('Conexão indisponível', f'{detail}\n\n{advice}', parent=self)
            return
        self.host_ip.set(host)
        self.direct.set(direct)
        def start_client():
            if paired:
                self.launch('Moonlight',lambda:streaming.quick_stream(host,app,direct))
            else:
                self.launch('Moonlight',lambda:streaming.quick_pair(host,direct,pin=pin))
                self.pairing_process=self.processes.get('Moonlight')
                self.status.set('Solicite ao host Autorizar amigo. Não envie PIN. Após sucesso, confirme no motor e entre.')
        self.ensure_engine('moonlight',start_client)

    def show_mode(self,mode):
        if mode=='host' and not (sys.platform.startswith('linux') or sys.platform=='win32'):
            self.status.set('Hospedagem disponível no Linux e Windows.')
            return
        if self.mode is not None and self.mode!=mode and (self.network_busy or self.host_ready_pending):
            return
        if self.mode is not None and self.mode!=mode:
            self.already_paired.set(False)
            self.host_ip.set('')
            self.invite_code.set('')
            self.app_name.set('Desktop')
            self.direct.set(False)
        self.mode=mode
        self.host_nav.configure(style='Accent.TButton' if mode=='host' else 'Nav.TButton')
        self.client_nav.configure(style='Accent.TButton' if mode=='client' else 'Nav.TButton')
        self.simple_host.pack_forget()
        self.simple_client.pack_forget()
        (self.simple_host if mode=='host' else self.simple_client).pack(fill='x',pady=(0,4))
        self.home_chat_button.configure(text='Abrir chat / copiar convite' if mode=='host' else 'Entrar no chat')
        self.control_card.pack_forget()
        if mode=='host':
            self.control_card.pack(fill='x',pady=(9,0))
        else:
            self.control_card.pack_forget()
        self.chat_host_button.state(['!disabled'] if mode=='host' else ['disabled'])
        self.host_box.pack_forget()
        for widget in (self.join_button,self.pair_button,self.load_button,self.quick_button):
            widget.grid_remove() if mode=='host' else widget.grid()
        self.copy_button.grid() if mode=='host' else self.copy_button.grid_remove()
        if mode=='host':
            self.host_box.pack(fill='x',pady=(0,12),before=self.client)
            self.client.configure(text='Endereço e aplicativo da partida')
        else:
            self.client.configure(text='Conectar ao amigo')
        self.status.set('Crie uma partida e envie o convite.' if mode=='host' else 'Cole o convite do amigo e clique em Entrar.')

    def managed_host_active(self):
        process=self.processes.get('Sunshine')
        return process is not None and process.poll() is None

    def ask_admin(self):
        if not self.managed_host_active():
            messagebox.showinfo('Doencaplay','Abra o servidor gerenciado primeiro.')
            return None
        user=simpledialog.askstring('Acesso local','Usuário administrativo:',parent=self)
        if not user:
            return None
        password=simpledialog.askstring('Acesso local','Senha administrativa:',show='*',parent=self)
        return (user,password) if password else None

    def create_admin(self):
        if self.network_busy or not self.managed_host_active():
            self.status.set('Abra o servidor e aguarde a inicialização.')
            return
        user=simpledialog.askstring('Primeira configuração','Crie seu usuário local:',initialvalue='admin',parent=self)
        if not user:
            return
        password=simpledialog.askstring('Primeira configuração','Crie uma senha forte (mínimo 12 caracteres):',show='*',parent=self)
        if not password:
            return
        confirm=simpledialog.askstring('Primeira configuração','Confirme a senha:',show='*',parent=self)
        if confirm!=password:
            messagebox.showerror('Doencaplay','Senhas diferentes.')
            return
        self.network_task('admin-created',lambda:pairing.setup_admin(user,password))

    def open_guests(self):
        if self.network_busy:
            return
        credentials=self.ask_admin()
        if credentials:
            user,password=credentials
            self.network_task('guests',lambda:(user,password,pairing.clients(user,password)))

    def show_guests(self,result):
        user,password,rows=result
        win=tk.Toplevel(self)
        win.title('Convidados autorizados')
        ttk.Label(win,text='Dispositivos pareados (não indica presença online).').pack(padx=12,pady=8)
        def revoke(row):
            if self.network_busy:
                return
            if messagebox.askyesno('Revogar acesso',f'Remover o pareamento de {row["name"]}? Será necessário parear novamente.',parent=win):
                win.destroy()
                self.network_task('guest-revoked',lambda:pairing.revoke(user,password,row['uuid']))
        if not rows:
            ttk.Label(win,text='Nenhum convidado autorizado.').pack(padx=12,pady=8)
        for row in rows:
            ttk.Button(win,text=f'Revogar: {row["name"]}',command=lambda r=row:revoke(r)).pack(fill='x',padx=12,pady=3)

    def open_pairing(self):
        if self.network_busy:
            return
        process = self.processes.get('Sunshine')
        if process is None or process.poll() is not None:
            messagebox.showinfo('Doencaplay','Abra o servidor gerenciado antes de autorizar o amigo.')
            return
        if not self.room_code or not self.room_pin or time.monotonic()>=self.room_pin_until:
            messagebox.showinfo('Convite','Copie um novo convite privado e envie ao amigo antes de autorizar.',parent=self)
            return
        credentials=self.admin_session or self.ask_admin()
        if not credentials:
            return
        user,password=credentials
        code=self.room_code
        self.network_task('pair-list',lambda: (user,password,pairing.pending(user,password),code))

    def select_pairing(self,result):
        user,password,rows,code=result
        if not self.managed_host_active() or code!=self.room_code:
            return
        self.admin_session=(user,password)
        if not rows:
            self.status.set('Nenhuma solicitação pendente. Peça ao amigo para clicar em Entrar.')
            return
        def authorize(row,parent,close=None):
            if self.network_busy or not self.managed_host_active() or code!=self.room_code or time.monotonic()>=self.room_pin_until:
                self.status.set('Convite expirado ou alterado. Gere outro.')
                return
            if not messagebox.askyesno('Autorizar amigo',
                f'Permitir acesso à sua tela para {row["name"] or "Amigo"} ({row["address"]})? Confirme somente o amigo que recebeu o convite.',parent=parent):
                return
            if code!=self.room_code or time.monotonic()>=self.room_pin_until or not self.managed_host_active():
                return
            if close:
                close()
            pin=self.room_pin
            self.network_task('pair-result',lambda:pairing.approve(user,password,row['id'],pin,'Amigo'))
        if len(rows)==1:
            authorize(rows[0],self)
            return
        win=tk.Toplevel(self)
        win.title('Qual amigo deseja autorizar?')
        ttk.Label(win,text='Selecione somente o amigo esperado.').pack(padx=12,pady=8)
        for row in rows:
            ttk.Button(win,text=f'{row["name"]} — {row["address"]}',command=lambda r=row:authorize(r,win,win.destroy)).pack(fill='x',padx=12,pady=3)

    def open_nat(self):
        if self.network_busy:
            return
        if not messagebox.askyesno('Diagnóstico NAT','Consultar stun.l.google.com por UDP? O serviço receberá seu IP público e responderá com o mapeamento. Nenhuma porta será aberta.'):
            return
        self.network_task('nat',nat.probe)

    def show_nat(self,result):
        wan=simpledialog.askstring('Diagnóstico NAT','IPv4 WAN mostrado no painel do roteador (opcional; deixe vazio se não souber):',parent=self)
        try:
            summary=nat.classify(result['public'],wan or '')
        except ValueError:
            summary='IP WAN inválido; diagnóstico inconclusivo.'
        if messagebox.askyesno('Diagnóstico NAT',f'IPv4 local: {result["local"]}\nIPv4 observado: {result["public"]}\n{summary}\n\nPreencher o IP observado para convite direto? Isso não garante acesso de entrada.'):
            self.host_ip.set(result['public'])
            self.direct.set(True)
        self.status.set(summary)

    def open_server(self,on_ready=None,dual_stack=False):
        if self.managed_host_active():
            if on_ready and streaming.local_host_running():
                on_ready()
                return
            self.status.set('Servidor já ativo. Pare-o para mudar permissões.')
            return
        mouse,keyboard=self.remote_mouse.get(),self.remote_keyboard.get()
        video_mode=next((key for key,label in hosting.VIDEO_LABELS.items() if label==self.video_mode.get()),'preserve')
        if video_mode=='x11-software' and __import__('os').environ.get('WAYLAND_DISPLAY'):
            messagebox.showinfo('Modo X11','Encerre a sessão Wayland e entre em uma sessão X11 real antes de usar este modo.')
            return
        if (mouse or keyboard) and not messagebox.askyesno('Permissões da partida','Mouse/teclado remotos permitem aos convidados pareados interagir com seu desktop, inclusive fora do jogo. Ativar nesta hospedagem?'):
            return
        def launch_host():
            self.launch('Sunshine',lambda:hosting.start(mouse=mouse,keyboard=keyboard,video_mode=video_mode,dual_stack=dual_stack))
            process = self.processes.get('Sunshine')
            if process is not None and process.poll() is None and not self.host_ready_pending:
                self.host_dual_stack=dual_stack
                self.host_ready_pending = True
                self.after(500,lambda: self.wait_for_host(process,80,on_ready))
        self.ensure_engine('sunshine', launch_host)

    def wait_for_host(self, process, retries,on_ready=None):
        if process.poll() is not None:
            self.host_ready_pending = False
            self.status.set(hosting.startup_problem(process.returncode))
            self.room_info.set('O servidor não iniciou. Confira a mensagem no topo.')
        elif streaming.local_host_running():
            self.host_ready_pending = False
            self.status.set('Servidor pronto para receber conexão. Vídeo ainda não confirmado.')
            if on_ready:
                on_ready()
        elif retries:
            self.after(500,lambda: self.wait_for_host(process,retries-1,on_ready))
        else:
            self.host_ready_pending = False
            self.status.set('Servidor iniciado, mas a porta local não respondeu. Confira os logs.')

    def ensure_engine(self, name, continuation):
        if self.network_busy:
            self.status.set('Já existe uma preparação ou diagnóstico em andamento.')
            return
        # Reuse an installed compatible engine when present; otherwise fetch the official portable component.
        try:
            streaming.engine_command(name)
        except FileNotFoundError:
            try:
                repository, tag, asset = components.spec(name)
            except ValueError as exc:
                messagebox.showerror('Doencaplay',str(exc))
                return
            if not messagebox.askyesno('Primeira utilização',f'Preparar {name} {tag} do projeto oficial {repository}? O componente ficará na pasta local do Doencaplay.'):
                return
            self.setup_continuation = continuation
            self.network_task('setup',lambda: components.install(name))
        except OSError as exc:
            messagebox.showerror('Doencaplay',str(exc))
        else:
            continuation()

    def prepare_engine(self):
        name = 'sunshine' if self.mode=='host' else 'moonlight'
        try:
            repository, tag, asset = components.spec(name)
        except ValueError as exc:
            messagebox.showerror('Doencaplay', str(exc))
            return
        if self.network_busy:
            return
        if messagebox.askyesno('Doencaplay', f'Baixar {name} {tag} do projeto oficial {repository} para a pasta local do Doencaplay? Não será instalado como serviço nem executado automaticamente.'):
            self.network_task('setup', lambda: components.install(name))

    def network_task(self, kind, action):
        if self.network_busy:
            return
        self.network_busy = True
        if kind=='setup':
            self.busy_bar.pack(fill='x',pady=(4,0))
            self.busy_bar.start(15)
        self.status.set('Preparando motor, aguarde o download...' if kind == 'setup' else 'Verificando rede...')
        def worker():
            try:
                self.network_results.put((kind, action(), None))
            except Exception as exc:
                self.network_results.put((kind, None, str(exc)))
        threading.Thread(target=worker, daemon=True).start()

    def check_host(self):
        direct = self.direct.get()
        try:
            address = streaming.quick_address(self.host_ip.get().strip(), direct)
        except ValueError as exc:
            messagebox.showerror('Doencaplay', str(exc))
            return
        if direct and not messagebox.askyesno('Verificar conexão',f'Testar somente duas portas de streaming de {address}? Faça isso apenas no computador do amigo que autorizou o teste.'):
            return
        self.network_task('check', lambda: network.check_host(address,direct))

    def poll_network(self):
        try:
            kind, result, error = self.network_results.get_nowait()
        except queue.Empty:
            pass
        else:
            self.network_busy = False
            if kind=='setup':
                self.busy_bar.stop()
                self.busy_bar.pack_forget()
            if error:
                if kind == 'setup':
                    self.setup_continuation = None
                self.status.set('Falha: ' + error)
                if kind in ('pair-list','pair-result'):
                    self.admin_session=None
                if kind=='room-address':
                    self.room_info.set('Conexão automática indisponível: '+error+' Use LAN ou o modo direto manual se já tiver portas configuradas.')
                if kind=='setup':
                    messagebox.showerror('Preparação do motor',error,parent=self)
            elif kind == 'setup':
                self.status.set(result)
                continuation, self.setup_continuation = self.setup_continuation, None
                if continuation:
                    continuation()
            elif kind == 'room-address':
                self.room_address(result)
            elif kind == 'join-check':
                self.join_checked(result)
            elif kind == 'host-check':
                messagebox.showinfo('Preparação do host', '\n'.join(result['issues']) or 'Nenhum problema básico encontrado. Streaming ainda não verificado.')
                self.status.set('Diagnóstico concluído; confira as recomendações.')
            elif kind == 'admin-created':
                self.status.set('Acesso local criado. Agora autorize o amigo.' if result else 'Não foi possível criar o acesso. Confira a configuração local.')
            elif kind == 'guests':
                self.show_guests(result)
            elif kind == 'guest-revoked':
                self.status.set('Pareamento removido. Para interromper uma transmissão ativa, encerre o servidor.' if result else 'Servidor não confirmou a revogação.')
            elif kind == 'pair-list':
                self.select_pairing(result)
            elif kind == 'pair-result':
                if result:
                    # Consume the invitation for future approvals. Reconnecting
                    # paired clients still works with the original descriptor.
                    self.room_pin=None
                    self.room_pin_until=0
                    self.status.set('Amigo autorizado. Clique Copiar convite para o próximo amigo.')
                else:
                    self.status.set('Autorização não confirmada. Confira a solicitação e tente novamente.')
            elif kind == 'nat':
                self.show_nat(result)
            elif kind == 'doctor':
                import json
                win = tk.Toplevel(self)
                win.title('Diagnóstico local — Doencaplay')
                text = tk.Text(win, width=66, height=18, wrap='word')
                text.pack(fill='both', expand=True, padx=10, pady=10)
                text.insert('1.0', json.dumps(result, indent=2, ensure_ascii=False))
                text.configure(state='disabled')
                self.status.set('Diagnóstico disponível; não certifica streaming.')
            elif kind == 'check':
                self.status.set('TCP: ' + ' | '.join(f'{port}: {"aberta" if ok else "sem resposta"}' for port, ok in result.items()) + '. Não confirma pareamento ou vídeo.')
            elif result:
                win = tk.Toplevel(self)
                win.title('Escolha seu IPv4 privado')
                ttk.Label(win, text='Use a mesma rede privada do seu amigo.').pack(padx=14,pady=10)
                for address, label in result:
                    def select(ip=address):
                        self.host_ip.set(ip)
                        self.direct.set(False)
                        win.destroy()
                        self.status.set('IP preenchido. Gere o convite.')
                    ttk.Button(win,text=f'{address} — {label}',command=select).pack(fill='x',padx=12,pady=3)
                self.status.set('Selecione um endereço privado.')
            else:
                self.status.set('Nenhum endereço privado detectado. Informe o IP manualmente.')
        self.after(150, self.poll_network)

    def poll_processes(self):
        active=self.managed_host_active()
        if self.mapping and self.mapping.error:
            self.room_info.set('Mapeamento perdido: '+self.mapping.error)
            self.room_code=None
            self.simple_copy_button.state(['disabled'])
            self.release_mapping()
        self.create_button.state(['disabled'] if self.network_busy or self.host_ready_pending else ['!disabled'])
        self.simple_join_button.state(['disabled'] if self.network_busy else ['!disabled'])
        self.approve_button.state(['!disabled'] if active and self.room_code and self.room_pin and time.monotonic()<self.room_pin_until and not self.network_busy else ['disabled'])
        if not active:
            self.simple_copy_button.state(['disabled'])
            self.admin_session=None
        self.video_selector.configure(state='disabled' if active or self.host_ready_pending or self.network_busy else 'readonly')
        for toggle in (self.mouse_toggle,self.keyboard_toggle,self.home_mouse,self.home_keyboard):
            toggle.state(['disabled'] if active or self.host_ready_pending else ['!disabled'])
        if active:
            if self.session_started is None:
                self.session_started=time.monotonic()
            seconds=int(time.monotonic()-self.session_started)
            self.session_elapsed.set(f'{seconds//3600:02}:{seconds//60%60:02}:{seconds%60:02}')
        else:
            self.session_started=None
            self.session_elapsed.set('—')
        self.server_status.set('Servidor em execução' if active else 'Servidor fechado')
        for name, process in list(self.processes.items()):
            result = process.poll()
            if result is not None:
                if process is self.pairing_process:
                    self.pairing_process=None
                    self.status.set('Se a autorização foi confirmada, marque Já autorizei e clique em Entrar. Se falhou, peça outro convite.')
                    del self.processes[name]
                    continue
                if name == 'Sunshine':
                    self.release_mapping()
                    self.host_dual_stack=False
                    self.room_v6=()
                    self.room_code=None
                    self.room_descriptor=None
                    self.room_pin=None
                    self.room_pin_until=0
                    self.room_info.set('Partida encerrada. Crie uma nova partida.')
                    self.simple_copy_button.state(['disabled'])
                    self.admin_session=None
                if name == 'Sunshine' and self.chat_server is not None:
                    self.close_chat()
                self.status.set(hosting.startup_problem(result) if name == 'Sunshine' and result != 0 else f'{name} encerrado (código {result}).')
                del self.processes[name]
        self.after(500, self.poll_processes)

    def close(self):
        if self.network_busy:
            self.status.set('Aguarde a operação de rede terminar para fechar com segurança.')
            return
        host = self.processes.get('Sunshine')
        if host is not None and host.poll() is None:
            if not messagebox.askyesno('Doencaplay','Encerrar a hospedagem e fechar o Doencaplay?'):
                return
            try:
                self.close_chat()
                self.release_mapping()
                host.terminate()
                self.status.set('Encerrando servidor...')
                self.after(200,lambda: self.finish_close(host,25))
            except OSError as exc:
                messagebox.showerror('Doencaplay',str(exc))
            return
        self.close_chat()
        self.release_mapping()
        self.destroy()

    def finish_close(self, host, retries):
        if host.poll() is not None:
            self.destroy()
        elif retries:
            self.after(200,lambda: self.finish_close(host,retries-1))
        else:
            self.status.set('Servidor ainda ativo. Encerre-o pelo aplicativo; a janela permanece aberta.')


def main():
    app=App()
    branding.splash(app)
    app.mainloop()

if __name__ == '__main__':
    main()
