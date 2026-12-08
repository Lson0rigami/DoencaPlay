import sys
from pathlib import Path
from doencaplay import __version__

def main():
    if len(sys.argv)==3 and sys.argv[1]=='--version-file':
        Path(sys.argv[2]).write_text(__version__,encoding='utf-8')
        return
    # File-based self-test also works for Windows GUI executables without stdout.
    if len(sys.argv) == 3 and sys.argv[1] == '--self-test':
        import tkinter
        from doencaplay import streaming, invite, branding
        root = tkinter.Tk()
        root.withdraw()
        image=branding.photo(root)
        assert image.width()==120 and image.height()==141
        root.update_idletasks()
        root.destroy()
        assert invite.decode(invite.encode('100.64.1.2')) == ('100.64.1.2', 'Desktop')
        Path(sys.argv[2]).write_text(__version__, encoding='utf-8')
        return
    if len(sys.argv) == 3 and sys.argv[1] == '--download-self-test':
        import os
        import tempfile
        from doencaplay import components
        result=Path(sys.argv[2]).resolve()
        variable='LOCALAPPDATA' if sys.platform=='win32' else 'XDG_DATA_HOME'
        names=('sunshine','moonlight')
        with tempfile.TemporaryDirectory() as tmp:
            os.environ[variable]=tmp
            try:
                for name in names:
                    components.install(name)
                    assert components.command(name)
            except Exception as exc:
                result.write_text(type(exc).__name__+': '+str(exc),encoding='utf-8')
                raise SystemExit(1)
        result.write_text(__version__,encoding='utf-8')
        return
    from doencaplay.app import main as launch
    launch()

if __name__ == '__main__':
    main()
