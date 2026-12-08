"""Open and exercise the actual Tk widgets on a virtual X display."""
from doencaplay.app import App
from doencaplay.invite import encode

app = App()
try:
    app.update()
    assert app.sidebar.winfo_manager()=='pack'
    assert app.chat_column.winfo_manager()=='grid'
    app.geometry('760x500')
    app.update()
    assert int(app.chat_column.grid_info()['row'])==1
    app.geometry('1180x780')
    app.update()
    assert int(app.chat_column.grid_info()['row'])==0
    assert not app.advanced.winfo_manager()
    assert app.simple_host.winfo_manager() == 'pack'
    app.toggle_advanced()
    assert app.advanced.winfo_manager() == 'pack'
    app.toggle_advanced()
    app.show_mode('client')
    assert app.mode == 'client'
    assert app.simple_client.winfo_manager() == 'pack'
    app.already_paired.set(True)
    app.invite_code.set(encode('192.168.1.2','Desktop'))
    assert not app.already_paired.get()
    assert not app.simple_host.winfo_manager()
    assert not app.host_box.winfo_manager()
    app.show_mode('host')
    assert app.host_box.winfo_manager() == 'pack'
    app.invite_code.set(encode('100.64.42.1', 'Desktop'))
    app.load_invite()
    assert app.host_ip.get() == '100.64.42.1'
    assert app.app_name.get() == 'Desktop'
    app.copy_invite()
    assert app.invite_code.get().startswith('DP1-')
    app.issue_quick_invite(encode('100.64.42.1'))
    assert app.room_code.startswith('DP4-')
    assert len(app.room_pin)==4
    assert app.approve_button.cget('text')=='Autorizar amigo'
    app.update()
    print('PASS: Tk launcher and invitation controls.')
finally:
    app.destroy()
