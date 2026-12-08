"""Start the pinned real Sunshine on a disposable CI runner, no remote streaming."""
import os
import secrets
import tempfile
import time
import subprocess
from pathlib import Path
from unittest.mock import patch
from doencaplay import components, hosting, pairing, streaming

def main():
    with tempfile.TemporaryDirectory(prefix='doencaplay-engine-') as tmp:
        with patch.dict(os.environ,{'XDG_DATA_HOME':tmp,'XDG_CONFIG_HOME':str(Path(tmp)/'config'),'APPIMAGE_EXTRACT_AND_RUN':'1'}):
            components.install('sunshine')
            path=hosting.profile()
            # Virtual display only; the physical host uses its configured encoder.
            with path.open('a',encoding='utf-8') as out:
                out.write('capture = x11\nencoder = software\n')
            # Diagnose the actual executable before testing API behavior.
            from doencaplay import external
            command=components.command('sunshine')
            version=external.run(command+['--version'],timeout=60)
            if version.returncode!=0:
                print(version.stderr.decode(errors='replace')[-4000:],flush=True)
                raise RuntimeError(f'Engine version probe failed: {version.returncode}')
            print('PASS: real executable loads its runtime libraries.',flush=True)
            process=hosting.start()
            try:
                deadline=time.monotonic()+75
                cert=path.parent/'credentials'/'cacert.pem'
                while time.monotonic()<deadline:
                    if process.poll() is not None:
                        raise RuntimeError(hosting.startup_problem(process.returncode))
                    if cert.is_file() and streaming.local_host_running():
                        break
                    time.sleep(.5)
                else:
                    raise RuntimeError('Sunshine local API never became ready')
                password=secrets.token_urlsafe(24)
                assert pairing.setup_admin('ci-admin',password), 'Initial administrator creation failed'
                assert pairing.clients('ci-admin',password)==[], 'Fresh profile not empty'
                assert pairing.pending('ci-admin',password)==[], 'Unexpected pending requests'
                try:
                    pairing.clients('ci-admin','invalid-password')
                except ValueError:
                    pass
                else:
                    raise AssertionError('Wrong password accepted')
                try:
                    if pairing.setup_admin('other-admin',secrets.token_urlsafe(24)):
                        raise AssertionError('Initial admin setup unexpectedly accepted twice')
                    raise ValueError('Second bootstrap rejected')
                except ValueError:
                    pass
                else:
                    raise AssertionError('Initial admin setup unexpectedly accepted twice')
                assert pairing.clients('ci-admin',password)==[], 'Original credentials no longer work'
                from doencaplay import chat
                room=chat.ChatServer(bind='127.0.0.1',port=0)
                try:
                    host=chat.Client('127.0.0.1',room.room.host_token,room.fingerprint,room.port)
                    guest=chat.Client('127.0.0.1',room.room.guest_token,room.fingerprint,room.port)
                    host.send('Host','Ready')
                    guest.send('Player 2','Oi!')
                    guest3=chat.Client('127.0.0.1',room.room.guest_token,room.fingerprint,room.port)
                    guest4=chat.Client('127.0.0.1',room.room.guest_token,room.fingerprint,room.port)
                    guest3.send('Player 3','Ready 3')
                    guest4.send('Player 4','Ready 4')
                    assert [m['message'] for m in host.messages()]==['Ready','Oi!','Ready 3','Ready 4']
                    assert all(client.messages()==host.messages() for client in (guest,guest3,guest4))
                    bad=chat.Client('127.0.0.1',secrets.token_urlsafe(32),room.fingerprint,room.port)
                    try:
                        bad.messages()
                    except ValueError:
                        pass
                    else:
                        raise AssertionError('Chat accepted wrong token')
                    print('PASS: real TLS chat, four clients, delivery and authentication.',flush=True)
                finally:
                    room.close()
                print('PASS: real engine startup, pinned TLS certificate, administrator setup, authenticated list, rejected invalid password and second bootstrap.',flush=True)
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=10)
                    except Exception:
                        process.kill()
                        process.wait(timeout=10)

if __name__=='__main__':
    main()
